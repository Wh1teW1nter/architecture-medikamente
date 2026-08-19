# Обоснование выбора стратегии миграции

## 1. Контекст решения

| Параметр | Значение |
|---|---|
| As-Is | Excel + общий диск + 1С (файловый режим) + OLE; не единый монолит |
| To-Be | Микросервисы (K8s), PostgreSQL, API Gateway, Privacy by Design |
| Команда IT | 3 человека (+ планируемый найм) |
| Timeline | MVP ~2 мес., полная миграция ~12 мес., 5× рост данных |
| Критичность | PHI/PII, 152-ФЗ, мед. тайна; zero downtime для приёма пациентов |

## 2. Сравнение трёх стратегий

| Критерий | High-level Design | Parallel Run | **Branch by Abstraction** |
|---|---|---|---|
| **Суть** | DDD, модульные границы, проектирование target state | Старая и новая системы работают параллельно | Фасад-абстракция; функции переносятся по одной за фасад |
| **Подходит для «Медикаменте»** | ⚠️ Частично — нужен как принцип проектирования, но не cutover-план | ⚠️ Частично — как тактика на окне cutover | ✅ **Оптимально** — основной подход |
| **IT 3 человека** | Нейтрально | ❌ Двойная нагрузка на всё | ✅ Одна функция за раз |
| **Разрозненный As-Is** | ✅ Помогает определить домены | ❌ Сложно синхронизировать Excel+1C+диск | ✅ Абстракция скрывает legacy |
| **PHI compliance** | ✅ Domain boundaries | ⚠️ Дубли PHI в двух системах | ✅ Миграция домена с encryption |
| **Rollback** | N/A (design only) | ✅ Можно вернуться | ✅ Откат одного модуля |
| **Time to MVP** | Долго (full design first) | Средне | ✅ **2 мес.** — scheduling first |
| **Риск (Task 4)** | — | 🔴 Критический кластер (sync) | 🟡 Контролируемый |

## 3. Выбранная стратегия: Branch by Abstraction

### 3.1. Определение

**Branch by Abstraction (Strangler Fig)** — вводится слой абстракции (фасад), через который клиенты обращаются к системе. Функциональность по доменам постепенно переносится за фасад в новую реализацию. Legacy (Excel, 1С, файлы) остаётся источником для ещё не мигрированных доменов, но скрыт за адаптерами.

```
Клиенты (Portal, Staff)
         │
         ▼
┌─────────────────────┐
│   API Gateway       │  ← Абстракция (Branch)
│   (единая точка     │
│    входа)           │
└─────────┬───────────┘
          │
    ┌─────┴─────┐
    ▼           ▼
┌────────┐  ┌──────────────┐
│ New    │  │ Legacy       │
│ Service│  │ Adapter      │
│ (PG)   │  │ (Excel/1C)   │
└────────┘  └──────────────┘
  migrated    not yet migrated
```

### 3.2. Преимущества для «Медикаменте»

| # | Преимущество | Обоснование |
|---|---|---|
| 1 | **Инкрементальность** | MVP за 2 мес.: только Scheduling; остальное — позже |
| 2 | **Малый IT-штат** | 3 человека не тянут full parallel run всех систем |
| 3 | **Rollback по домену** | Сбой Billing не откатывает Scheduling |
| 4 | **Скрытие legacy** | Ресepшен работает с Portal, не с Excel напрямую |
| 5 | **Privacy by Design** | Каждый домен мигрирует с тегами и encryption (Task 3) |
| 6 | **Совместимость с 1С** | 1C Sync Adapter — legacy adapter, не замена 1С сразу |
| 7 | **Снижение Big Bang риска** | Task 4: Big Bang — главный process risk |

### 3.3. Ограничения и митигация

| # | Ограничение | Митигация |
|---|---|---|
| 1 | Дольше total migration time vs Big Bang | Приемлемо: 12 мес. — в рамках бизнес-плана |
| 2 | Временная сложность (два backend за фасадом) | Legacy Adapter — временный; decommission по плану |
| 3 | Риск рассогласования adapter vs new service | Parallel Run **на 2 нед.** per domain cutover |
| 4 | Требует качественного API Gateway | Kong + routing rules; feature flags |
| 5 | «Тёплый» legacy code до decommission | Migration checklist; OpenMetadata lineage |

### 3.4. Комбинация с Parallel Run (точечно)

Branch by Abstraction — **основная стратегия**. Parallel Run применяется **локально** на окне cutover каждого домена (1–2 недели):

```
Domain cutover window:
  Week N:   New service (primary) + Legacy adapter (shadow read)
  Week N+1: Reconciliation daily; fix discrepancies
  Week N+2: Legacy adapter read-only
  Week N+3: Decommission legacy for this domain
```

Это снимает главный риск Parallel Run (Task 4: permanent dual-write) — parallel run **ограничен по времени и домену**.

### 3.5. High-level Design как принцип (не стратегия cutover)

Domain-Driven Design используется **внутри** Branch by Abstraction:
- Модульные границы = домены (patients, scheduling, medical, billing)
- Каждый домен — отдельный сервис + БД (Task 2)
- Миграция — по одному bounded context

## 4. Порядок миграции доменов (Strangler sequence)

| # | Домен | As-Is | Priority | Rationale |
|---|---|---|---|---|
| 1 | **Scheduling** | Excel Journal | P0 (MVP) | Бизнес-цель MVP; минимум PHI |
| 2 | **Patients (CRM)** | Excel Patients | P0 (MVP) | Нужен для Scheduling |
| 3 | **Billing** | Excel + 1С + KKM | P1 | Payment Gateway replaces OLE |
| 4 | **Medical Records** | Папки + JPG/PDF | P1 | Highest PHI risk — после отработки процесса |
| 5 | **Laboratory** | Excel Registry | P2 | Lab API |
| 6 | **Inventory** | 1С Торговля | P2 | Lower PHI exposure |
| 7 | **Analytics** | Excel + Jupyter | P3 | Anonymization pipeline ready |
| 8 | **HR/Accounting** | 1С Бухгалтерия | P3 | Keep 1C longest; sync adapter |

## 5. Итоговое решение

> **Branch by Abstraction** — основная стратегия cutover.  
> **Parallel Run** — тактика на 2–3 недели per domain.  
> **High-level Design (DDD)** — принцип проектирования модульных границ.

Это оптимальный баланс для «Медикаменте»: MVP за 2 месяца, контролируемые риски, rollback по домену, compliance при переносе PHI.
