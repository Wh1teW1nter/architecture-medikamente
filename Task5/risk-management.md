# Управление рисками и распределение ролей

## 1. Ключевые риски стратегии Branch by Abstraction

| ID | Риск | Вероятность | Impact | Описание | Меры |
|---|---|---|---|---|---|
| RA1 | **Legacy Adapter complexity** | High | Medium | Временный код адаптеров Excel/1C → tech debt, bugs | Adapter per domain; decommission schedule; test coverage > 80% |
| RA2 | **Incomplete abstraction** | Medium | High | Клиент обходит Gateway → direct Excel access | Disable SMB write; network policy; audit |
| RA3 | **Routing misconfiguration** | Medium | High | Gateway routes to wrong backend | Feature flags; canary; integration tests |
| RA4 | **Domain dependency order** | Medium | Medium | Billing before Patients → broken refs | Strict migration sequence (§strategy) |
| RA5 | **Adapter/New service drift** | High | High | Legacy and new data diverge | Parallel Run 2 weeks + reconciliation |
| RA6 | **Long migration timeline** | Medium | Low | 12 months — business pressure | MVP at month 2; visible wins |
| RA7 | **Team burnout (3 IT)** | High | High | Sustained migration + ops | Hire DevOps; outsource Phase 1 |
| RA8 | **PHI exposure in adapter** | Medium | Critical | Adapter reads PHI from Excel unencrypted | Encrypt adapter comms; TLS; tag validation |

## 2. Риски точечного Parallel Run (per domain)

| ID | Риск | Домен | Меры |
|---|---|---|---|
| PR1 | Dual-write inconsistency | Scheduling | Outbox pattern; Excel read-only week 2 |
| PR2 | Financial discrepancy | Billing | Daily reconciliation; bookkeeper sign-off |
| PR3 | Duplicate patients | Patients | MDM dedup before ETL |
| PR4 | Missed appointments | Scheduling | Migrate future bookings first; manual verify |
| PR5 | Staff uses old system | All | Training; disable write; management mandate |

## 3. План действий при проблемах

### 3.1 Severity levels

| Level | Описание | Response time | Decision maker |
|---|---|---|---|
| **SEV-1** | PHI leak, payment failure, full outage | < 15 min | CTO + CEO |
| **SEV-2** | Data discrepancy, partial outage, perf degradation | < 1 hour | Migration Lead |
| **SEV-3** | Minor bug, UI issue, non-critical | < 4 hours | Development Lead |
| **SEV-4** | Cosmetic, enhancement | Next sprint | Development Lead |

### 3.2 Playbook: SEV-1 during cutover

```
1. [0–5 min]   Migration Lead declares incident; freeze cutover
2. [5–10 min]  Redirect API Gateway → Legacy Adapter (rollback)
3. [10–15 min] Re-enable legacy write access if disabled
4. [15–30 min] Notify steering committee + affected staff
5. [30–60 min] Root cause analysis begins
6. [48 hours]  Post-mortem document; re-plan cutover date
```

### 3.3 Playbook: Data discrepancy (SEV-2)

```
1. Pause cutover progression (hold Go/No-Go)
2. Run reconciliation report
3. BA + Backend Dev identify root cause
4. Fix data (ETL re-run or manual correction)
5. Re-run parallel run period (extend 1 week)
6. Bookkeeper/Reception sign-off
7. Proceed to cutover
```

### 3.4 Domain-specific rollback

| Домен | Rollback action | RTO | Data recovery |
|---|---|---|---|
| Scheduling | Gateway → Legacy Excel Adapter; enable Excel write | < 15 min | Excel unchanged (was read-only) |
| Patients | Gateway → Legacy; patients_db snapshot restore | < 1 hour | pgBackRest restore |
| Billing | Gateway → KKM-OLE path; disable Payment Gateway | < 15 min | 1C unchanged |
| Medical Records | Disable new service; restore folder access | < 30 min | Object Storage version restore |
| Lab | Revert to batch import from Excel Registry | < 1 hour | Excel archive |

---

## 4. RACI-матрица

| Activity | CEO | CTO (Migration Lead) | Network Admin | BA (Data Lead) | Backend Dev | Reception Lead | Cashier Lead | DPO |
|---|---|---|---|---|---|---|---|---|
| Strategy approval | A | R | C | C | I | I | I | C |
| Go/No-Go gate | A | R | C | C | C | I | I | C |
| Infra setup | I | A | R | I | C | I | I | I |
| Data Inventory | I | A | I | R | C | C | C | C |
| ETL execution | I | A | I | R | R | I | I | C |
| Gateway routing | I | A | C | I | R | I | I | I |
| Parallel Run monitoring | I | A | I | R | C | R | R | I |
| Cutover execution | I | R | C | C | R | R | R | C |
| Rollback decision | A | R | R | C | R | I | I | C |
| UAT | I | A | I | R | C | R | R | I |
| Training | I | C | I | R | I | R | R | I |
| Compliance sign-off | A | C | I | C | I | I | I | R |
| Legacy decommission | A | R | R | C | C | I | I | C |

**R** = Responsible, **A** = Accountable, **C** = Consulted, **I** = Informed

---

## 5. Команда миграции

| Роль | Who | FTE | Phase |
|---|---|---|---|
| Migration Lead | CTO | 0.5 | All |
| Infrastructure Lead | Network Admin | 0.5 | 0–3 |
| Data Lead | BA | 0.7 | 0–3 |
| Development Lead | Backend Dev (hire) | 1.0 | 0–3 |
| DevOps Engineer (hire) | New hire | 1.0 | 0–2 |
| DPO (external/consult) | Consultant | 0.2 | 1–3 |
| Change Champions | 1 per dept (×4) | 0.1 each | 1–3 |
| Steering Committee | CEO + leads | — | Monthly → Weekly during cutover |

---

## 6. Communication plan

| Audience | Channel | Frequency | Content |
|---|---|---|---|
| Steering Committee | Meeting | Weekly (Phase 0–1); Bi-weekly (2–3) | Status, risks, Go/No-Go |
| All staff | Email + town hall | Bi-weekly during cutover | What's changing, training |
| IT team | Slack/Teams | Daily standup | Tasks, blockers |
| Reception/Cashier | Hands-on training | Before each domain cutover | New Portal/process |
| Patients | Portal notice | 1 week before Portal go-live | Self-booking available |

---

## 7. Risk heat map (Phase 1 MVP cutover)

```
Impact ↑
Critical │ RA8 PHI    │ RA3 Routing
High     │ PR1 Dual   │ RA7 Burnout
Medium   │ RA1 Adapter│ RA5 Drift
Low      │ RA6 Timeline│
         └────────────┴──────────→ Probability
           Low    Medium    High
```

**Top-3 risks for MVP cutover (week 10):**
1. **PR1** — dual-write inconsistency → Outbox + reconciliation
2. **RA3** — routing misconfiguration → canary + feature flags
3. **RA7** — team burnout → DevOps hire + scope control
