# Аналитический слой (Analytics Layer) с Privacy by Design

## 1. Проблема As-Is

- Данные в Excel — ручная обработка, PII/PHI не обезличены
- BA строит отчёты (P&L, ABC) напрямую на сырых файлах
- Нет контроля: кто, когда и какие данные выгрузил для аналитики
- ML/AI на горизонте — без privacy layer это прямой путь к нарушению 152-ФЗ

## 2. Целевая архитектура Analytics Layer

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Operational Systems (Data Domain)                │
│  patients_db │ medical_records_db │ billing_db │ scheduling_db      │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ CDC / Event Stream (Kafka)
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Privacy Gateway (Anonymization Pipeline)           │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐  ┌───────────┐ │
│  │ Tag Check   │→ │ Pseudonymize │→ │ k-anonymity │→ │ Aggregate │ │
│  │ (required)  │  │ (PII→hash)   │  │ (≥5 groups) │  │ (optional)│ │
│  └─────────────┘  └──────────────┘  └─────────────┘  └───────────┘ │
│         ▲                                                            │
│         │ block if tag.anonymize.for_analytics missing               │
└─────────┼───────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Data Lake (3 zones)                          │
│  ┌──────────────┐   ┌───────────────┐   ┌───────────────────────┐  │
│  │  Raw Zone    │ → │ Trusted Zone  │ → │   Analytics Zone      │  │
│  │  (encrypted, │   │ (validated,   │   │   (anonymized ONLY)   │  │
│  │   restricted)│   │  tagged)      │   │                       │  │
│  └──────────────┘   └───────────────┘   └───────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
       ┌────────────┐  ┌────────────┐  ┌──────────────┐
       │ ClickHouse │  │ BI /       │  │ ML / AI      │
       │ (OLAP)     │  │ Superset   │  │ Platform     │
       └────────────┘  └────────────┘  └──────────────┘
              │                │                │
              └────────────────┼────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │   OpenMetadata      │
                    │   (lineage + tags)  │
                    └─────────────────────┘
```

## 3. Три зоны Data Lake

| Зона | Содержимое | Доступ | PbD |
|---|---|---|---|
| **Raw Zone** | CDC-события из operational DB (encrypted) | Data Engineering only | Encrypt at-rest, audit |
| **Trusted Zone** | Валидированные, tagged, deduplicated | Data Engineering + DPO | Lineage, tag enforcement |
| **Analytics Zone** | Только anonymized/pseudonymized | BA, ML engineers, dashboards | **Privacy as the Default** — PII/PHI physically absent |

**Критическое правило:** Analytics Zone **физически не содержит** идентификаторов (ФИО, телефон, e-mail, patient_id в cleartext). Связь с operational data — только через irreversible pseudonym hash в Vault.

## 4. Anonymization Pipeline — техники

| Техника | Применение | Пример |
|---|---|---|
| **Pseudonymization** | Замена patient_id на hash | `sha256(salt + patient_id)` |
| **k-anonymity** | Группы ≥ k записей | Возраст + регион (не точный адрес) |
| **Aggregation** | Суммы, средние | Выручка по филиалу без ФИО |
| **Generalization** | Укрупнение | Дата рождения → возрастная группа |
| **Suppression** | Удаление полей | ФИО, телефон, e-mail удалены |
| **Masking** | Частичное скрытие | Диагноз → категория МКБ без деталей |

### Pipeline stages

```
Stage 1: Extract (CDC from PostgreSQL via Debezium)
Stage 2: Tag Validation (reject untagged fields)
Stage 3: Pseudonymize (replace direct identifiers)
Stage 4: k-anonymity check (block if k < 5)
Stage 5: Load to Analytics Zone (Parquet, encrypted)
Stage 6: Register lineage in OpenMetadata
```

## 5. ClickHouse — privacy rules

| Правило | Реализация |
|---|---|
| Источник — только Analytics Zone | Network policy: ClickHouse cannot reach operational DB |
| Нет PII columns | Schema validator in CI/CD |
| Query audit | All queries logged to Audit Service |
| Role-based views | BA sees aggregates; ML sees feature sets |

## 6. BI / ML / AI use cases

| Use Case | Данные | Техника | Потребитель |
|---|---|---|---|
| P&L по филиалам | billing (aggregated) | Aggregation | BA / Management |
| ABC-анализ услуг | billing + scheduling | Aggregation | BA |
| Загрузка врачей | scheduling (anonymized) | Pseudonymization | Operations |
| Прогноз no-show | scheduling + historical | ML on pseudonymized | ML Platform |
| LLM assistant (internal) | medical guidelines (no PHI) | Data Minimization | Staff |
| Patient recommendations | own patient data only (RLS) | No anonymization needed | Patient App |

## 7. Privacy by Design в Analytics Layer

| Принцип | Реализация |
|---|---|
| Privacy as the Default | Analytics Zone = anonymized by default; raw data unreachable from BI |
| Data Minimization | BA запрашивает отчёт → только агрегаты, не row-level PII |
| Proactive | k-anonymity gate blocks non-compliant datasets before load |
| Visibility | OpenMetadata lineage: operational → pipeline → analytics → dashboard |
| End-to-End | Encrypt Raw Zone; TLS for pipeline; audit all queries |
| Respect for Privacy | Patient opt-out → exclusion from analytics pipeline |

## 8. Инструменты (стек техдиректора)

| Компонент | Инструмент | Назначение |
|---|---|---|
| Event streaming | Kafka / Debezium | CDC из PostgreSQL |
| Pipeline orchestration | Airflow / Kubernetes Jobs | Anonymization stages |
| Data Lake storage | S3-compatible (MinIO) | 3 zones |
| OLAP | ClickHouse | Быстрые аналитические запросы |
| BI | Apache Superset / Grafana | Дашборды для BA |
| ML | Python + Jupyter (on anonymized) | Модели |
| Metadata | OpenMetadata | Tags, lineage, catalog |
| Monitoring | Victoria Metrics | Pipeline health, SLA |

## 9. Контроль доступа к аналитике

| Роль | Raw Zone | Trusted Zone | Analytics Zone | ClickHouse |
|---|---|---|---|---|
| Data Engineer | RW | RW | RW | Admin |
| DPO | Read (audit) | Read | Read | Read |
| BA | — | — | Read (views) | Query (aggregates) |
| ML Engineer | — | — | Read (features) | Query (features) |
| Dev | — | — | — | — |

## 10. Метрики privacy compliance для Analytics

| Метрика | Target |
|---|---|
| % полей с tag.anonymize.for_analytics | 100% before analytics load |
| k-anonymity violations blocked | 0 loads with k < 5 |
| PII columns in Analytics Zone | 0 |
| Pipeline lineage coverage | 100% datasets registered |
| Unauthorized analytics queries | 0 (alert on violation) |
