# Рекомендации по устранению узких мест

Приоритеты: **P0** (критично, до начала миграции) → **P1** (MVP) → **P2** (Phase 2) → **P3** (Phase 3).

## Сводная таблица

| P | ID | Категория | Мера | Effort | Impact |
|---|---|---|---|---|---|
| **P0** | M01 | Процессы | Выбрать Strangler Fig (не Big Bang); утвердить roadmap | Low | Critical |
| **P0** | M02 | Данные | Провести Data Inventory: все Excel, папки, 1С | Medium | Critical |
| **P0** | M03 | Данные | MDM: dedup пациентов (ФИО + DOB) перед ETL | Medium | Critical |
| **P0** | M04 | Процессы | Rollback-план + backup перед каждым cutover | Low | Critical |
| **P0** | M05 | Инфраструктура | Backup verification (restore test) до миграции PHI | Low | Critical |
| **P1** | M06 | Инфраструктура | K8s cluster (3 nodes min) + PostgreSQL HA | High | High |
| **P1** | M07 | Персонал | Нанять DevOps/SRE (или outsource Phase 1) | High | High |
| **P1** | M08 | Процессы | Monitoring (Victoria Metrics + Grafana) с Day 1 | Medium | High |
| **P1** | M09 | Интеграция | Outbox pattern + reconciliation job для parallel run | High | Critical |
| **P1** | M10 | ПО | ETL pipeline: Excel → PostgreSQL (validated, tagged) | High | Critical |
| **P1** | M11 | Персонал | Обучение ресепшена Portal (3 сотрудника) | Low | High |
| **P1** | M12 | Безопасность | Encrypt PHI during migration (TLS + at-rest) | Medium | High |
| **P2** | M13 | Интеграция | Payment Gateway (замена ККМ-OLE) | High | High |
| **P2** | M14 | Интеграция | 1C Sync Adapter (TLS, async, idempotent) | High | High |
| **P2** | M15 | Интеграция | Lab API (mTLS) | Medium | Medium |
| **P2** | M16 | ПО | 1С → client-server mode | Medium | Medium |
| **P2** | M17 | Инфраструктура | Object Storage для 50 GB сканов (async ETL) | Medium | High |
| **P2** | M18 | Персонал | Обучение K8s/PostgreSQL для IT (3 чел.) | Medium | Medium |
| **P2** | M19 | Процессы | Keycloak + AD federation (gradual auth switch) | Medium | Medium |
| **P3** | M20 | Инфраструктура | HA / второй ЦОД для филиалов | High | Medium |
| **P3** | M21 | Данные | OpenMetadata lineage (full coverage) | Medium | Medium |
| **P3** | M22 | Процессы | Decommission Excel (read-only → archive → delete) | Low | Medium |
| **P3** | M23 | Персонал | Hire backend + QA для Phase 3 | High | Medium |

---

## Детализация по категориям Ishikawa

### Инфраструктура

| Мера | Описание | Приоритет |
|---|---|---|
| K8s cluster 3+ nodes | Master + workers; dedicated для app, отдельно legacy | P1 |
| PostgreSQL HA (Patroni/replica) | Failover < 30 sec; PgBouncer для pooling | P1 |
| Object Storage (MinIO/S3) | Async migration 50 GB scans; не через SMB | P2 |
| Network segmentation | K8s network policies; legacy VLAN отдельно | P1 |
| Capacity plan для 5× | Sizing calculator; HPA rules | P2 |

### Программное обеспечение

| Мера | Описание | Приоритет |
|---|---|---|
| ETL с validation | Schema mapping + row count check + checksum | P1 |
| Excel read-only | Phase 1: запрет write в Excel после cutover process | P1 |
| API-first | Каждый новый процесс — только через API | P1 |
| Idempotent services | Retry-safe operations (scheduling, billing) | P1 |
| Feature flags | Toggle old/new path per process | P1 |

### Данные

| Мера | Описание | Приоритет |
|---|---|---|
| Data Inventory | Полный реестр datasets (Task 1 extended) | P0 |
| Dedup (MDM) | Merge duplicate patients before ETL | P0 |
| Tagged migration | PHI fields encrypted during ETL | P1 |
| Migration checklist | Per-domain: count before = count after | P1 |
| Reconciliation report | Daily diff Excel vs PostgreSQL during parallel run | P1 |

### Интеграция

| Мера | Описание | Приоритет |
|---|---|---|
| Outbox pattern | Atomic write to DB + event; no dual-write | P1 |
| 1C Sync Adapter | Async, TLS, idempotent; financial data only | P2 |
| Payment Gateway | Parallel run with KKM; cutover when stable | P2 |
| Lab API | Batch import interim → API when ready | P2 |
| Circuit breaker | Prevent cascade failure during migration | P1 |

### Персонал

| Мера | Описание | Приоритет |
|---|---|---|
| Hire DevOps | 1 FTE или outsource managed K8s | P1 |
| Training plan | Portal for reception (1 week); IT for K8s (2 weeks) | P1 |
| Change champions | 1 person per department (reception, cashier, doctor) | P1 |
| External architect review | Phase 1 design review before deploy | P0 |
| BA → Data Engineer path | Retrain BA for ClickHouse/analytics (Phase 3) | P3 |

### Процессы

| Мера | Описание | Приоритет |
|---|---|---|
| Strangler Fig roadmap | Process-by-process cutover schedule | P0 |
| Rollback playbook | Documented per phase; tested | P0 |
| SLA definition | API p95 < 500 ms; uptime 99.5% MVP | P1 |
| Incident response | On-call rotation (after DevOps hire) | P2 |
| PIA per phase | Privacy Impact Assessment before PHI migration | P1 |

---

## Roadmap мер

```
Week 1–2:   M01, M02, M04, M05 (P0 — planning)
Week 3–4:   M03, M06, M07, M08 (P0–P1 — infra + hire)
Month 2:    M09, M10, M11, M12 (P1 — MVP parallel run)
Month 3–6:  M13–M19 (P2 — integrations, 1C, Lab)
Month 7–12: M20–M23 (P3 — scale, decommission, analytics)
```

---

## Метрики успеха миграции

| Метрика | Target | Когда |
|---|---|---|
| Data completeness (ETL) | 100% records migrated | Per phase cutover |
| Reconciliation diff | 0 critical mismatches | Daily during parallel run |
| API p95 latency | < 500 ms | From MVP launch |
| Uptime during migration | > 99.5% | Continuous |
| Excel write attempts after cutover | 0 | After each process cutover |
| Staff adoption (Portal) | > 90% bookings via Portal | 1 month after MVP |
| Rollback test success | 100% restore within RTO | Before each phase |

---

## Quick wins (низкий effort, высокий impact)

1. **M01** — утвердить Strangler Fig (1 meeting)
2. **M04** — rollback playbook (1 day)
3. **M05** — backup restore test (2 hours)
4. **M08** — deploy Grafana dashboard (1 day)
5. **M11** — reception training (3 days)
