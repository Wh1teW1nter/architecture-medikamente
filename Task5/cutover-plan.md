# Cutover-план миграции «Медикаменте»

**Стратегия:** Branch by Abstraction (Strangler Fig) + точечный Parallel Run на окнах cutover.

---

## 1. Сводная таблица cutover-плана

| Этап | Описание действия | Ключевые задачи | Ответственные | Время/Сроки | Риски и меры по снижению |
|---|---|---|---|---|---|
| **0.1 Подготовка** | Инициализация программы миграции | Утвердить стратегию Branch by Abstraction; назначить Migration Lead; сформировать steering committee | CTO (Migration Lead), CEO | Нед. 1 | **Риск:** нет sponsor → **Мера:** mandate от руководства, weekly status |
| **0.2 Data Inventory** | Полная инвентаризация As-Is данных | Реестр Excel, папок, 1С; классификация PHI/PII (Task 1); оценка объёмов | BA, CTO | Нед. 1–2 | **Риск:** пропуск datasets → **Мера:** checklist по 7 доменам; OpenMetadata |
| **0.3 Dedup & MDM** | Очистка master data пациентов | Merge дубликатов (ФИО+DOB); assign patient_id; validation report | BA, Reception lead | Нед. 2–3 | **Риск:** wrong merge → **Мера:** manual review top-100; rollback snapshot |
| **0.4 Infra Setup** | Развёртывание целевой инфраструктуры | K8s cluster (3 nodes); PostgreSQL HA; Vault; Kong API Gateway; Grafana | Network Admin, DevOps (hire) | Нед. 2–4 | **Риск:** misconfiguration → **Мера:** external review; staging env first |
| **0.5 Abstraction Layer** | Внедрение фасада (Branch) | API Gateway routing; Legacy Adapter skeleton; feature flags; Keycloak + AD federation | CTO, Backend Dev | Нед. 3–4 | **Риск:** routing errors → **Мера:** integration tests; canary 5% traffic |
| **0.6 Backup & Rollback** | Подготовка отката | Full backup As-Is; documented rollback playbook; restore test | Network Admin, CTO | Нед. 4 | **Риск:** backup corrupt → **Мера:** restore test mandatory before Phase 1 |
| **1.1 ETL Patients** | Миграция домена Patients (CRM) | ETL Excel → patients_db; encrypt PII; tag fields; count validation | Backend Dev, BA | Нед. 5–6 | **Риск:** data loss → **Мера:** checksum; before=after count; encrypt in transit |
| **1.2 ETL Scheduling** | Миграция домена Scheduling | ETL Journals → scheduling_db; link patient_id; migrate future bookings | Backend Dev, BA | Нед. 6–7 | **Риск:** lost appointments → **Мера:** migrate future only first; manual verify tomorrow's list |
| **1.3 MVP Deploy** | Деплой Portal + Scheduling Service | Deploy CRM, Scheduling, Patient Portal; route via Gateway to new services | CTO, DevOps | Нед. 7–8 | **Риск:** downtime → **Мера:** blue-green deploy; readiness probes |
| **1.4 Parallel Run (Scheduling)** | Точечный parallel run 2 нед. | Portal (primary) + Excel (shadow); daily reconciliation job; fix discrepancies | Reception, BA, Backend Dev | Нед. 8–10 | **Риск:** dual-write inconsistency → **Мера:** outbox pattern; Excel read-only week 2 |
| **1.5 Cutover Scheduling** | Переключение Scheduling на To-Be | Excel Journal → read-only; all new bookings via Portal; decommission Excel routing | Migration Lead, Reception | Нед. 10 | **Риск:** staff bypass Portal → **Мера:** disable Excel write; training; audit |
| **1.6 MVP Validation** | Приёмка MVP | UAT: запись через Portal; напоминание за 1 день; RBAC check; performance p95 < 500ms | BA, Reception, Doctors | Нед. 10–11 | **Риск:** RBAC leak → **Мера:** security test; OPA policy review |
| **2.1 Billing Abstraction** | Подключение Billing за фасад | Payment Gateway integration; billing_db; Legacy Adapter для 1С | Backend Dev, CTO | Мес. 4–5 | **Риск:** payment downtime → **Мера:** Gateway parallel with KKM-OLE 2 weeks |
| **2.2 Parallel Run (Billing)** | Parallel run Billing 2 нед. | New Gateway (primary) + 1C-OLE (shadow); daily financial reconciliation | Cashier, Bookkeeper, BA | Мес. 5 | **Риск:** financial discrepancy → **Мера:** SoD; bookkeeper sign-off daily |
| **2.3 Cutover Billing** | Cutover Billing | Disable Excel payment log; KKM → Gateway; 1C Sync Adapter (TLS) | Migration Lead, Cashier | Мес. 5–6 | **Риск:** fiscal compliance → **Мера:** test receipts; 1C sync verify |
| **2.4 Medical Records ETL** | Миграция PHI (Medical Records) | Async ETL 50GB scans → Object Storage; medical_records_db; ABAC | Backend Dev, DevOps | Мес. 5–7 | **Риск:** PHI leak during ETL → **Мера:** encrypt; PIA; off-hours migration |
| **2.5 Cutover Medical Records** | Cutover Medical Records | Medical Records Service primary; folder access read-only; doctor training | Migration Lead, Doctors | Мес. 7–8 | **Риск:** doctor resistance → **Мера:** champion doctor; parallel view 2 weeks |
| **2.6 Lab Integration** | Lab API cutover | Lab Integration API (mTLS); batch import historical; live API | Backend Dev, CTO | Мес. 6–8 | **Риск:** delayed results → **Мера:** interim batch import; SLA with lab |
| **3.1 Analytics Layer** | Analytics cutover | Anonymization pipeline; Data Lake; ClickHouse; decommission Excel BI | BA, Data Engineer (hire) | Мес. 9–10 | **Риск:** PII in analytics → **Мера:** k-anonymity gate; no join to operational |
| **3.2 Branch Expansion** | Филиалы | Deploy edge/K8s; replicate domain services; branch data isolation | CTO, DevOps | Мес. 10–11 | **Риск:** latency → **Мера:** RF cloud; capacity plan |
| **3.3 Legacy Decommission** | Отключение legacy | Excel archive → delete; SMB shares read-only → off; 1C client-server only | Migration Lead, Network Admin | Мес. 11–12 | **Риск:** need rollback late → **Мера:** archive (not delete) 90 days |
| **3.4 Final Validation** | Финальная приёмка | Full regression; compliance audit (152-ФЗ); performance 5× load test; sign-off | CTO, DPO, CEO | Мес. 12 | **Риск:** compliance gap → **Мера:** external audit; PIA complete |

---

## 2. Пояснительный текст по фазам

### Phase 0: Подготовка (нед. 1–4)

Цель — создать **абстракционный слой** (API Gateway + Legacy Adapters) и подготовить инфраструктуру, не затрагивая текущие операции. Критично: Data Inventory и Dedup до любого ETL. Backup с проверкой restore — gate для Phase 1.

### Phase 1: MVP — Scheduling + Patients (нед. 5–11, ~2 мес.)

Первые домены за фасадом: **Patients** и **Scheduling** — минимальный PHI, максимальная бизнес-ценность (MVP из Task 2). Parallel Run 2 недели только для Scheduling. Cutover: Excel Journal → read-only.

**Критический момент:** нед. 10 — cutover Scheduling. Rollback: re-enable Excel write, redirect Gateway to Legacy Adapter.

### Phase 2: Billing + Medical Records + Lab (мес. 4–8)

Домены с highest risk: **Billing** (финансы, PCI) и **Medical Records** (PHI). Каждый — свой cutover window с Parallel Run. Medical Records ETL — async, off-hours, encrypted.

**Критический момент:** мес. 5 — Billing cutover (ККМ-OLE → Gateway). Rollback: revert Gateway route to 1C-OLE adapter.

### Phase 3: Analytics + филиалы + decommission (мес. 9–12)

Analytics только после Anonymization Pipeline. Legacy decommission — archive 90 days, not delete. Final compliance audit.

---

## 3. Блок-схема (overview)

```
Phase 0          Phase 1 (MVP)         Phase 2              Phase 3
────────         ─────────────         ───────              ───────
Inventory   →    Patients ETL     →    Billing         →    Analytics
K8s/PG      →    Scheduling ETL   →    Medical Recs    →    Branches
Gateway     →    Portal Deploy    →    Lab API         →    Decommission
Backup      →    Parallel Run     →    Parallel Run    →    Final Audit
                 Cutover Sched.   →    Cutover each
```

Детальная блок-схема: [cutover-flowchart.drawio](cutover-flowchart.drawio)

---

## 4. Критические моменты (Go/No-Go gates)

| Gate | Когда | Критерий Go | Rollback trigger |
|---|---|---|---|
| G0 | Конец Phase 0 | Restore test passed; Gateway staging OK | Delay Phase 1 |
| G1 | Нед. 10 | Reconciliation diff = 0 critical; p95 < 500ms | Re-enable Excel |
| G2 | Мес. 5 | Financial reconciliation signed off | Revert to KKM-OLE |
| G3 | Мес. 7 | PHI ETL count match; ABAC test passed | Read-only new service |
| G4 | Мес. 12 | Compliance audit passed | Extend parallel run |

---

## 5. Мониторинг на всех этапах

| Метрика | Tool | Alert threshold |
|---|---|---|
| API p95 latency | Victoria Metrics | > 500 ms |
| Reconciliation diff | Custom job | > 0 critical |
| Error rate | Grafana | > 1% |
| PHI access anomalies | SIEM | Any bulk export |
| Backup success | pgBackRest | Any failure |
| Pod health | K8s | < 2 replicas ready |

---

## 6. План отката (общий)

```
Incident detected
       │
       ▼
 Severity assessment (Migration Lead)
       │
   ┌───┴───┐
   ▼       ▼
 Minor    Critical
 fix      │
          ▼
   Rollback decision (CTO + Migration Lead)
          │
          ▼
   1. Redirect Gateway → Legacy Adapter
   2. Re-enable legacy write (if disabled)
   3. Notify steering committee
   4. Post-mortem within 48h
   5. Fix → re-schedule cutover
```

Per-domain rollback playbooks — в [risk-management.md](risk-management.md).

---

## 7. Распределение ответственности (сводка)

| Роль | ФИО/Позиция | Зона ответственности |
|---|---|---|
| **Migration Lead** | CTO | Общий cutover, Go/No-Go, rollback decision |
| **Infrastructure Lead** | Network Admin | K8s, PG, backup, network |
| **Data Lead** | BA | ETL validation, reconciliation, UAT |
| **Development Lead** | Backend Dev (hire) | Services, adapters, Gateway routing |
| **Security Lead** | CTO (+ DPO external) | PHI encryption, RBAC, compliance |
| **Business Lead** | Reception/Cashier lead | UAT, training, change adoption |
| **Steering Committee** | CEO + CTO + leads | Weekly status, budget, escalation |

Полная RACI-матрица — в [risk-management.md](risk-management.md).
