# Слои хранилища данных и меры для конфиденциальных данных

## 1. Многослойная архитектура Data Lake

Task 2 предложил 3 зоны (Raw → Trusted → Analytics). Task 6 **расширяет** до 5 зон + Quarantine с учётом частичного хранения конфиденциальных данных.

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA LAKE                                 │
│                                                                  │
│  ┌──────────┐   ┌──────────────┐   ┌───────────┐               │
│  │ Landing  │ → │Classification│ → │ Quarantine│ (on failure)  │
│  │ Zone     │   │   Engine     │   │   Zone    │               │
│  └──────────┘   └──────┬───────┘   └───────────┘               │
│                        │                                         │
│         ┌──────────────┼──────────────┬──────────────┐          │
│         ▼              ▼              ▼              ▼          │
│  ┌───────────┐  ┌────────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Trusted   │  │ Restricted │  │ Analytics│  │ Audit    │   │
│  │ Zone      │  │ Vault      │  │ Zone     │  │ Log Zone │   │
│  │ C0–C2     │  │ C2–C3 enc  │  │ C0–C1    │  │ metadata │   │
│  └───────────┘  └────────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Описание зон

| Zone | Классы данных | Шифрование | Доступ | Retention | Назначение |
|---|---|---|---|---|---|
| **Landing** | Unknown (raw) | SSE-AES-256 | Data Engineer only | 7 days | Staging входящих batch; immutable |
| **Quarantine** | Unclassified / low confidence | SSE-AES-256 | DPO + Data Engineer | 30 days | Manual review queue |
| **Trusted** | C0–C2 (tagged, validated) | SSE-AES-256 + column encryption for C2 | Data Engineer, DPO | Per tag.retention.* | Классифицированные данные; source of truth для ETL |
| **Restricted Vault** | C2–C3 (confidential subset) | AES-256 column-level (Vault keys) | ABAC: DPO, authorized analyst | Per tag.retention.* | Конфиденциальные данные для authorized analytics |
| **Analytics** | C0–C1 (anonymized) | SSE-AES-256 | BA, ML engineers | 3 years | BI, ML, AI — no raw PII/PHI |
| **Audit Log** | Classification metadata | SSE-AES-256, immutable | Security, DPO | 7 years | Lineage, classification decisions |

## 3. Почему Restricted Vault — отдельный слой

Analytics Zone **не содержит** raw C2/C3, но бизнесу иногда нужна **authorized analytics на конфиденциальных данных** (например, DPO audit, cohort analysis с pseudonymized ID).

| Требование | Решение |
|---|---|
| C3 PHI нельзя в Analytics | Restricted Vault — isolated, ABAC, audit every query |
| C2 PII нужен для некоторых отчётов | Pseudonymized C2 в Restricted Vault; not in Analytics |
| Разделение доступа | Network policy: ClickHouse cannot read Restricted Vault directly |
| Compliance | PIA required for each Restricted Vault dataset |

**Правило:** данные попадают в Restricted Vault **только** через Classification Engine с tag `tag.sensitivity.confidential` or `restricted` + explicit policy allow.

## 4. Дополнительные меры (помимо слоёв)

| # | Мера | Описание |
|---|---|---|
| M1 | **Column-level encryption** | C2/C3 columns encrypted in Trusted and Restricted Vault (Vault DEK) |
| M2 | **Metadata sidecar** | К каждому Parquet-файлу — JSON sidecar с tags, confidence, schema version |
| M3 | **Row-level security** | tenant_id (филиал) + patient scope in Restricted Vault |
| M4 | **Immutable audit trail** | Каждое решение classifier logged in Audit Log Zone |
| M5 | **Data masking views** | ClickHouse views with masked C2 for BA (phone → `***`) |
| M6 | **Network segmentation** | K8s NetworkPolicy: Analytics services ↔ Analytics Zone only |
| M7 | **Tokenization bridge** | patient_id → token mapping in Vault; Analytics uses token only |
| M8 | **Retention jobs** | Automated deletion per tag.retention.* per zone |
| M9 | **DLP on export** | Block export from Restricted Vault without DPO approval |
| M10 | **Synthetic data sandbox** | Dev/test uses generated data, never production Restricted Vault |

## 5. Маршрутизация данных по зонам

```
                    Classification Engine
                            │
              ┌─────────────┼─────────────┐
              │             │             │
         confidence      sensitivity    policy
          ≥ 0.90         C0–C1         pass
              │             │             │
              ▼             ▼             ▼
         Trusted Zone   Analytics    (direct C0)
              │
              ├── C2 ──→ Trusted + Restricted Vault (encrypted)
              │              └──→ Anonymizer ──→ Analytics (if allowed)
              │
              ├── C3 ──→ Trusted + Restricted Vault (encrypted)
              │              └──→ Anonymizer ──→ Analytics (k-anonymity gate)
              │
              └── unclassified ──→ Quarantine Zone
```

## 6. Privacy by Design в слоях

| Принцип | Реализация в слоях |
|---|---|
| Privacy as the Default | Analytics Zone = anonymized only; deny by OPA |
| Data Minimization | Landing Zone 7d retention; Analytics = aggregates |
| Proactive | Auto-Classifier before any downstream access |
| Visibility | Audit Log Zone + OpenMetadata lineage |
| End-to-End Security | Encryption per zone; TLS in transit |
| Respect for Privacy | Quarantine + manual review; erasure jobs |

## 7. Пример: batch из CRM (Patients)

| Column | Auto-classified | Zone | Transform |
|---|---|---|---|
| patient_id | C1 internal | Trusted | — |
| full_name | C2 PII | Trusted + Restricted Vault | encrypted |
| phone | C2 PII | Trusted + Restricted Vault | encrypted |
| diagnosis | C3 PHI | Trusted + Restricted Vault | encrypted |
| registration_date | C1 internal | Trusted | — |
| full_name (analytics copy) | — | Analytics | **suppressed** |
| patient_id (analytics copy) | — | Analytics | **pseudonymized hash** |
| age_group (derived) | C0 public | Analytics | generalized from DOB |

## 8. Schema evolution example

```
Schema v2 (new column "workplace" added):
  1. Landing Zone receives batch with new column
  2. Schema Discovery: NEW_COLUMN detected
  3. Auto-Classifier: R06? No → ML: PII (C2), confidence 0.82
  4. Tag Assigner: tag.type.pii, tag.sensitivity.confidential
  5. OPA: allow Trusted + Restricted Vault
  6. DPO async review flagged (confidence < 0.90)
  7. Load to Trusted; Restricted Vault
  8. Analytics: column suppressed until anonymization rule added
```
