# Анализ ситуации миграции

## 1. Контекст

| Параметр | As-Is | To-Be |
|---|---|---|
| Архитектура | Монолит: файловый сервер + 1С (файловый режим) + Excel | Микросервисы на Kubernetes + PostgreSQL |
| Хранение данных | Excel, JPG/PDF на общем диске | PostgreSQL + Object Storage |
| Интеграции | OLE, TCP/IP, ручной перенос | API Gateway, mTLS, event-driven |
| Команда IT | 3 человека (CTO, сетевой админ, BA) | + DevOps, backend, QA (найм) |
| Масштаб | 1 офис, 35 сотрудников | Филиалы, 5× данные, мобильные клиенты |
| Безопасность | AD + ACL | Privacy by Design, encryption, RBAC/ABAC |

## 2. Цели миграции

1. **Автоматизация** — уйти от ручной работы с Excel и сканами
2. **Масштабирование** — выдержать 5× рост данных и филиалы
3. **Безопасность** — 152-ФЗ, 323-ФЗ, Privacy by Design
4. **Новые продукты** — портал пациента, CRM, Lab API, BI/ML
5. **Единая точка правды** — один источник данных вместо Excel + 1С

## 3. Стратегия миграции (рекомендуемая)

**Strangler Fig Pattern** — поэтапная замена, не Big Bang:

```
Phase 0: Discovery + Data Inventory (2–4 нед.)
Phase 1 (MVP, ~2 мес.): Scheduling + Patient Portal + CRM (PostgreSQL)
Phase 2 (~6 мес.): Medical Records, Billing, Lab API, 1C Sync Adapter
Phase 3 (~12 мес.): Analytics Layer, Mobile App, филиалы, decommission Excel
```

Параллельная работа As-Is и To-Be неизбежна на Phase 1–2 → ключевой риск рассинхронизации.

## 4. Ключевые процессы, затрагиваемые миграцией

| # | Процесс | As-Is компоненты | To-Be компоненты | Критичность |
|---|---|---|---|---|
| 1 | Регистрация пациента | Excel Patients, папки | CRM Service, patients_db | Critical |
| 2 | Запись на приём | Excel Journal | Scheduling Service | Critical (MVP) |
| 3 | Медицинская карта | JPG/PDF на диске | Medical Records Service, Object Storage | Critical |
| 4 | Приём оплаты | Excel + 1С + ККМ-OLE | Payment Gateway, billing_db | High |
| 5 | Результаты анализов | Excel Registry | Lab Integration API, lab_db | High |
| 6 | Бухгалтерия | 1С Бухгалтерия | 1C Sync Adapter + billing_db | High |
| 7 | Учёт ТМЦ | 1С Торговля и склад | Inventory Service | Medium |
| 8 | BI / отчёты | Excel + Jupyter | ClickHouse + Analytics Layer | Medium (Phase 3) |

## 5. Ключевые компоненты, затрагиваемые миграцией

### 5.1. Инфраструктура

| Компонент | As-Is | Риск при миграции |
|---|---|---|
| Физический сервер WS 2022 | AD, DNS, Exchange, файлы, 1С | Единая точка отказа; нет ресурсов для K8s |
| Локальная сеть | SMB, RDP | Latency при переносе в K8s |
| ККМ | TCP/IP-OLE → 1С | Несовместимо с новой архитектурой |
| Backup | Не подтверждён | Потеря данных при миграции PHI |

### 5.2. Данные

| Компонент | Объём (оценка) | Риск |
|---|---|---|
| Excel Patients | ~5 000 записей | Неконсistent формат, дубли |
| Папки Patient-FIO-BD | ~50 GB (сканы) | Разные форматы, нет индекса |
| Excel Journals | ~15 файлов (по врачам) | PII+PHI смешаны |
| Excel RegistryByDate | ~2 000 записей/год | Ручная привязка к пациенту |
| 1С Бухгалтерия | Financial | Файловый режим — блокировки |
| 1С Торговля | Inventory | Sync с бухгалтерией через OLE |

### 5.3. Коммуникационные каналы

| Канал | As-Is | To-Be | Bottleneck |
|---|---|---|---|
| ККМ → 1С | OLE/TCP | Payment Gateway → API | Полная замена канала |
| Lab → Company | Бумага/e-mail | mTLS API | Новая интеграция с нуля |
| Staff → Data | SMB (диск) | HTTPS → API Gateway | Переобучение + latency |
| 1С ↔ New System | — | TLS Sync Adapter | Двусторонний sync, конфликты |
| Patient → System | Телефон/ресепшен | Portal/Mobile | Новый канал нагрузки |

### 5.4. Бизнес-логика

| Логика | Где сейчас | Проблема миграции |
|---|---|---|
| Проверка пациента при записи | Ручной поиск в Excel | → API + idempotency |
| Двойной учёт оплат | Кассир: Excel + 1С | → Single source of truth |
| Привязка анализов к пациенту | Ручной ввод ФИО | → patient_id matching, dedup |
| Права доступа к мед. карте | ACL на папку | → ABAC, миграция прав |
| Напоминание о приёме | Звонок ресепшена | → Notification Service |

## 6. Оценка производительности: As-Is baseline

| Метрика | As-Is (оценка) | To-Be target | Gap |
|---|---|---|---|
| Регистрация пациента | 5–10 мин (ручная) | < 2 мин | UX improvement |
| Поиск пациента | 1–3 мин (Excel) | < 200 ms (API) | Index needed |
| Concurrent users | ~20 (SMB locks) | 500+ (5× + филиалы) | 25× scale |
| RTO при сбое сервера | Часы (manual) | < 15 min (K8s) | HA needed |
| Data sync lag (1С) | Real-time (OLE) | < 5 sec (async) | Acceptable |
| API response time (p95) | N/A | < 500 ms | New SLA |

## 7. Критический путь миграции

```
Data Inventory → Schema Design → ETL (Excel→PG)
       ↓
Parallel Run (Excel + Portal) ← highest risk zone
       ↓
Cutover per process → Decommission Excel
       ↓
1C Sync Adapter (keep 1C for accounting Phase 2+)
       ↓
Analytics Layer (Phase 3, anonymized)
```

**Highest risk:** параллельная работа (Phase 1–2) — рассинхронизация данных между Excel и PostgreSQL.

## 8. Факторы, влияющие на производительность To-Be

| Фактор | Влияние | Митигация |
|---|---|---|
| Encryption at-rest/in-transit | +5–15% latency | Hardware AES-NI, connection pooling |
| ABAC (OPA) per request | +2–10 ms | OPA cache, sidecar |
| Microservice network hops | +latency vs monolith | Service mesh, colocation |
| PostgreSQL vs Excel | Faster queries, but connection limits | PgBouncer, read replicas |
| K8s overhead | Resource limits | Proper sizing, HPA |
| Event-driven (Kafka) | Async, but eventual consistency | Idempotency, outbox pattern |
