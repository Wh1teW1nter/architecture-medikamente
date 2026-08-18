# Отчёт: диаграмма Исикавы — узкие места при миграции

## 1. Цель анализа

Выявить потенциальные причины **снижения производительности, простоев и потери данных** при миграции «Медикаменте» с монолитной архитектуры (Excel + 1С файловый режим + общий диск) на микросервисную платформу (Kubernetes + PostgreSQL + API Gateway).

**Диаграмма:** [ishikawa-diagram.drawio](ishikawa-diagram.drawio)

---

## 2. Категория: Инфраструктура

| # | Проблема (причина) | Влияние на производительность | Решение |
|---|---|---|---|
| I1 | Один физический сервер — единая точка отказа | Полный простой при миграции или сбое | Развернуть K8s-кластер (min 3 nodes); HA для PostgreSQL |
| I2 | 1С в файловом режиме — блокировки при росте | Деградация при параллельной работе 20+ admin | Миграция 1С в client-server; sync adapter вместо прямого доступа |
| I3 | Нет K8s-кластера (IT = 3 человека) | Невозможность деплоя To-Be | Managed K8s или поэтапный deploy; найм DevOps |
| I4 | Дисковая подсистема общего файлового сервера | I/O bottleneck при ETL 50 GB сканов | Object Storage (SSD); async migration pipeline |
| I5 | Нет резервного ЦОД / филиалы без infra | Latency, SPOF при открытии филиалов | Edge nodes / cloud RF; CDN для static |

---

## 3. Категория: Программное обеспечение

| # | Проблема | Влияние | Решение |
|---|---|---|---|
| S1 | Excel как БД (нет ACID, блокировки) | Потеря данных при concurrent write; corrupt files | ETL в PostgreSQL; read-only Excel на Phase 1 |
| S2 | Дублирование Excel + 1С | Расхождение → wrong data in To-Be | Single source of truth; Excel → read-only → decommission |
| S3 | Монолит AD + Exchange + файлы + 1С на одном хосте | Resource contention при добавлении K8s | Выделить отдельные nodes для K8s и legacy |
| S4 | Нет API-слоя (логика в файлах) | Big Bang rewrite risk | Strangler Fig: API wrapper → extract services |
| S5 | Legacy OLE/TCP (ККМ → 1С) | Несовместимость с K8s | Payment Gateway; async fiscalization |

---

## 4. Категория: Данные

| # | Проблема | Влияние | Решение |
|---|---|---|---|
| D1 | PHI/PII без классификации (50+ GB разрозненно) | Неполная миграция; compliance violation | Data inventory (Task 1); tagged ETL pipeline |
| D2 | Нет единого формата (Excel/PDF/JPG) | ETL complexity; parsing errors | Schema mapping; OCR для сканов; validation |
| D3 | 5× рост объёма при филиалах | PostgreSQL/K8s sizing insufficient | Capacity planning; HPA; read replicas |
| D4 | Нет Data Lineage (неизвестен scope) | Пропущенные datasets при миграции | OpenMetadata; migration checklist per domain |
| D5 | Расхождение данных между системами | Duplicate patients; wrong billing | Master Data Management; dedup by ФИО+DOB |

---

## 5. Категория: Интеграция

| # | Проблема | Влияние | Решение |
|---|---|---|---|
| N1 | OLE 1С ↔ ККМ (нельзя мигрировать as-is) | Payment downtime during cutover | Payment Gateway parallel run; gradual cutover |
| N2 | Лаборатория без API (ручной перенос) | Delayed lab results in To-Be | Lab API (Phase 2); interim batch import |
| N3 | 1С ↔ новая система (нет sync adapter) | Financial data gap | TLS Sync Adapter; event-driven sync |
| N4 | Параллельная работа старой и новой системы | Dual-write inconsistency | Outbox pattern; reconciliation job; clear ownership |
| N5 | Exchange / AD зависимости | Auth outage blocks migration | Keycloak + AD federation; gradual switch |

---

## 6. Категория: Персонал

| # | Проблема | Влияние | Решение |
|---|---|---|---|
| P1 | IT-отдел: 3 человека (нет DevOps/SRE) | Slow deployment; no 24/7 support | Hire DevOps + 1 backend; managed services |
| P2 | Сопротивление изменениям (35 staff) | Low adoption; parallel Excel usage | Training; champions; mandate from management |
| P3 | Нет опыта K8s/PostgreSQL | Misconfiguration; security gaps | Training; external consultant (Phase 1) |
| P4 | Двойной учёт кассирами (привычка) | Data inconsistency persists | Disable Excel write; audit + SoD in To-Be |
| P5 | Найм новых сотрудников 3–6 мес. | Timeline slip | Start hiring now; outsource Phase 1 MVP |

---

## 7. Категория: Процессы

| # | Проблема | Влияние | Решение |
|---|---|---|---|
| R1 | 100% ручные процессы | Cannot migrate incrementally | Automate one process at a time (scheduling first) |
| R2 | Нет rollback-плана | Irreversible data loss on failure | Backup before each cutover; blue-green deploy |
| R3 | Big Bang vs поэтапная (риск выбора) | Full outage if Big Bang fails | Strangler Fig; per-process cutover |
| R4 | Нет SLA / мониторинга | Invisible degradation | Victoria Metrics + Grafana from Day 1 |
| R5 | Compliance (152-ФЗ) при переносе PHI | Legal stop; fines | Encrypt during migration; PIA before each phase |

---

## 8. Системность рисков: взаимосвязи

```
                    ┌─────────────────┐
                    │  Parallel Run   │ ← N4 + S2 + P4 (критический кластер)
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
   Data (D5)          Integration (N3)     Process (R3)
   dedup failure       1C sync lag          wrong strategy
        │                    │                    │
        └────────────────────┼────────────────────┘
                             ▼
                    Performance degradation
                    + potential data loss
```

**Три критических кластера:**

1. **Parallel Run** (N4, S2, P4) — рассинхронизация при одновременной работе Excel и Portal
2. **Data Migration** (D1, D2, D5) — некачественный ETL → duplicates, missing PHI
3. **Infrastructure** (I1, I3, I5) — нет HA → простой при первом сбое K8s

---

## 9. Влияние на производительность (количественная оценка)

| Сценарий | Без митигации | С митигацией |
|---|---|---|
| ETL 50 GB сканов на SMB | 8–24 часа, блокировка диска | 2–4 часа (Object Storage, async) |
| Parallel run (2 systems) | +40% ops time per transaction | +10% (reconciliation automated) |
| 1C sync lag | 30–60 sec (OLE) → minutes if blocked | < 5 sec (async adapter) |
| API p95 under encryption | +50 ms (cold) | +15 ms (AES-NI, pool) |
| K8s pod restart | 30–60 sec downtime per service | < 5 sec (readiness probe, HPA) |
| Concurrent users (5× growth) | Excel: crash/lock | PG: 500+ with PgBouncer |

---

## 10. Выводы

1. **Главное узкое место** — параллельная работа As-Is и To-Be (Strangler Fig Phase 1–2) с риском рассинхронизации финансовых и медицинских данных.
2. **Главный performance risk** — миграция 50 GB неструктурированных сканов через дисковую подсystem SMB.
3. **Главный organizational risk** — IT-команда из 3 человек без DevOps при необходимости K8s + PostgreSQL + encryption.
4. **Рекомендуемая стратегия** — поэтапная миграция (Strangler Fig), начиная с Scheduling (MVP), с automated reconciliation и monitoring с первого дня.

Подробные приоритизированные меры — в [recommendations.md](recommendations.md).
