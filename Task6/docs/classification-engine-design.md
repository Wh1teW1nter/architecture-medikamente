# Архитектура движка классификации данных

## 1. Проблема

| Вызов | Описание |
|---|---|
| **Неразмеченные данные** | Источники (Excel ETL, CDC, API export) не содержат меток конфиденциальности |
| **Schema drift** | Структуры меняются: новые колонки, переименования, типы |
| **Смешанная чувствительность** | В одном batch — и C1 operational, и C3 PHI |
| **Частичная конфиденциальность** | Даже в Analytics Zone возможны C2 данные (aggregated PII) |
| **5× рост объёма** | Engine должен масштабироваться горизонтально |

## 2. Общая архитектура

```
Operational Systems (CRM, Billing, Medical Records, Lab)
                    │ CDC / Batch Export
                    ▼
         ┌──────────────────────┐
         │   Landing Zone       │  encrypted, immutable, 7d retention
         └──────────┬───────────┘
                    │
                    ▼
┌───────────────────────────────────────────────────────────┐
│              CLASSIFICATION ENGINE                         │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Schema      │→ │ Auto-        │→ │ Policy           │  │
│  │ Discovery   │  │ Classifier   │  │ Validator (OPA)  │  │
│  └─────────────┘  └──────────────┘  └────────┬─────────┘  │
│         │                │                    │             │
│  ┌──────▼──────┐  ┌──────▼───────┐  ┌───────▼─────────┐  │
│  │ Schema      │  │ Tag          │  │ Routing         │  │
│  │ Registry    │  │ Assigner     │  │ Engine          │  │
│  └─────────────┘  └──────────────┘  └────────┬────────┘  │
│                                               │             │
│  ┌─────────────┐  ┌──────────────┐  ┌───────▼─────────┐  │
│  │ Anonymizer  │  │ Quarantine   │  │ Lineage         │  │
│  │ Transform   │  │ Manager      │  │ Registrar       │  │
│  └─────────────┘  └──────────────┘  └─────────────────┘  │
└───────────────────────────┬───────────────────────────────┘
                            │
         ┌──────────────────┼──────────────────┐
         ▼                  ▼                  ▼
   Trusted Zone     Restricted Vault    Analytics Zone
   (tagged C0–C2)   (encrypted C2–C3)   (anonymized C0–C1)
```

## 3. Компоненты движка (C2)

### 3.1. Schema Discovery Service

| Параметр | Значение |
|---|---|
| **Назначение** | Обнаружение структурных изменений во входных данных |
| **Вход** | Parquet/CSV/JSON batch из Landing Zone |
| **Выход** | Schema diff report → Schema Registry |

**Обработка schema drift:**

```
1. Infer schema from incoming batch (Spark/DuckDB)
2. Compare with Schema Registry (last known version)
3. Detect: NEW_COLUMN, REMOVED_COLUMN, TYPE_CHANGE, RENAME (fuzzy)
4. If breaking change → alert + quarantine batch
5. If new column → trigger Auto-Classifier for new column only
6. Register new schema version (Avro/Protobuf in Schema Registry)
```

| Тип изменения | Действие |
|---|---|
| New column | Auto-classify → assign tags → proceed |
| Removed column | Log lineage; update registry |
| Type change | Quarantine; manual review |
| Rename (similarity > 0.8) | Map to existing classification; lineage alias |
| Breaking (nested struct change) | Quarantine; DPO review |

**Инструменты:** Apache Spark Schema Inference, Confluent Schema Registry (or OpenMetadata schema), Great Expectations.

### 3.2. Auto-Classifier Service

| Параметр | Значение |
|---|---|
| **Назначение** | Автоматическая классификация неразмеченных полей |
| **Методы** | Rule-based + ML (ensemble) |

**Rule-based (Priority 1 — fast, explainable):**

| Rule ID | Pattern | Tag assigned | Confidence |
|---|---|---|---|
| R01 | Column name: `fio`, `name`, `surname`, `фам` | tag.type.pii, C2 | 0.95 |
| R02 | Column name: `phone`, `tel`, `телефон` | tag.type.pii, C2 | 0.95 |
| R03 | Column name: `email`, `mail` | tag.type.pii, C2 | 0.95 |
| R04 | Column name: `diagnosis`, `diagn`, `mkб` | tag.type.phi, C3 | 0.90 |
| R05 | Column name: `analysis`, `lab_result` | tag.type.phi, C3 | 0.90 |
| R06 | Column name: `amount`, `payment`, `sum` | tag.type.financial, C3 | 0.85 |
| R07 | Regex: `\d{4}-\d{2}-\d{2}` in sample | likely date/DOB → C2 | 0.70 |
| R08 | Regex: `\+7\d{10}` in sample values | phone → C2 | 0.90 |
| R09 | Regex: `\d{3}-\d{3}-\d{3}\s\d{2}` | SNILS/INN pattern → C2 | 0.85 |

**ML-based (Priority 2 — for unknown columns):**

| Model | Input | Output |
|---|---|---|
| Column name NER | Column name + table context | Entity type (PII/PHI/FIN/none) |
| Content classifier | Sample values (100 rows) | Sensitivity class C0–C3 |
| Ensemble | Rules + ML scores | Final tag + confidence score |

**Confidence thresholds:**

| Confidence | Action |
|---|---|
| ≥ 0.90 | Auto-tag; proceed to Trusted Zone |
| 0.70 – 0.89 | Auto-tag; flag for DPO review (async) |
| < 0.70 | Quarantine → Manual Review Queue |

### 3.3. Tag Assigner Service

| Параметр | Значение |
|---|---|
| **Назначение** | Применение таксономии Task 1 к классифицированным полям |
| **Output** | Enriched metadata (OpenMetadata format) |

```yaml
# Output example per column
column: patient_phone
classification:
  sensitivity: C2
  tags:
    - tag.type.pii
    - tag.sensitivity.confidential
    - tag.encryption.required
    - tag.masking.required
    - tag.anonymize.for_analytics
  confidence: 0.95
  classifier: rule_R02
  classified_at: 2026-08-19T12:00:00Z
  schema_version: patients_v3
```

### 3.4. Policy Validator (OPA)

| Параметр | Значение |
|---|---|
| **Назначение** | Проверка политик перед загрузкой в zone |
| **Policies** | Rego rules |

```rego
# Example: block C3 to Analytics Zone
deny_analytics_load {
    input.target_zone == "analytics"
    some col in input.columns
    col.tags[_] == "tag.sensitivity.restricted"
}

# Require anonymization tag for C2 in analytics
require_anonymize {
    input.target_zone == "analytics"
    some col in input.columns
    col.sensitivity == "C2"
    not col.tags[_] == "tag.anonymize.for_analytics"
}
```

### 3.5. Routing Engine

| Classification result | Destination zone |
|---|---|
| C0 Public | Analytics Zone (direct) |
| C1 Internal | Trusted → Analytics (after aggregation check) |
| C2 Confidential | Trusted Zone; Restricted Vault (if needed); Analytics after anonymization |
| C3 Restricted | Trusted Zone + Restricted Vault; **never** Analytics without anonymization |
| Unclassified (quarantine) | Quarantine Zone → Manual Review |

### 3.6. Anonymization Transform Service

| Техника | Применение | Target zone |
|---|---|---|
| Pseudonymization | patient_id → hash | Analytics |
| Suppression | Remove FIO, phone | Analytics |
| Generalization | DOB → age group | Analytics |
| k-anonymity check | Block if k < 5 | Analytics gate |
| Aggregation | Sum/count only | Analytics |

### 3.7. Quarantine Manager

| Параметр | Значение |
|---|---|
| **Назначение** | Изоляция batch с проблемами классификации |
| **Triggers** | Low confidence, schema breaking change, policy violation |
| **Workflow** | Quarantine → DPO review UI → re-classify or reject |

### 3.8. Lineage Registrar (OpenMetadata)

Регистрирует: source → classification decision → destination zone → transformations applied.

## 4. Batch processing flow

```
Step 1: Batch arrives in Landing Zone (trigger: Airflow/Kafka)
Step 2: Schema Discovery → diff → registry update
Step 3: Auto-Classifier → tags + confidence per column
Step 4: Tag Assigner → full tag set (Task 1 taxonomy)
Step 5: Policy Validator (OPA) → allow/deny/route
Step 6a: [pass] Anonymization Transform (if target = Analytics)
Step 6b: [fail] Quarantine Manager
Step 7: Load to target zone (Parquet + metadata sidecar)
Step 8: Lineage Registrar → OpenMetadata
Step 9: Metrics → Victoria Metrics (classification stats)
```

## 5. Обработка структурных изменений (summary)

| Scenario | Engine behavior |
|---|---|
| Новый источник (unknown schema) | Full classify all columns; register schema v1 |
| Новая колонка в known source | Classify new column only; schema v(N+1) |
| Удалена колонка | Update registry; no re-classification |
| Изменён тип | Quarantine entire batch |
| Переименование | Fuzzy match → inherit classification |
| Новый источник из филиала | Same pipeline; tenant_id tag added |

## 6. Technology stack

| Component | Technology |
|---|---|
| Orchestration | Apache Airflow on Kubernetes |
| Processing | Apache Spark (batch classification) |
| Schema Registry | Confluent Schema Registry / OpenMetadata |
| Policy | OPA |
| Metadata | OpenMetadata |
| Storage | MinIO (S3-compatible), Parquet |
| ML inference | Python microservice (scikit-learn/spaCy NER) |
| Secrets/Keys | Vault |
| Metrics | Victoria Metrics + Grafana |
