# Task 5. Cutover-план миграции «Медикаменте»

Разработка детального плана переключения на новую платформу.

## Выбранная стратегия

**Branch by Abstraction** (Strangler Fig) — с элементами Parallel Run на окнах cutover отдельных доменов.

## Содержание

| Артефакт | Описание |
|---|---|
| [strategy-justification.md](strategy-justification.md) | Обоснование выбора стратегии |
| [cutover-plan.md](cutover-plan.md) | **Cutover-план (таблица + пояснения)** |
| [risk-management.md](risk-management.md) | Риски, rollback, распределение ролей |
| [cutover-flowchart.drawio](cutover-flowchart.drawio) | Блок-схема этапов миграции |

## Связь с предыдущими заданиями

- **Task 2:** To-Be C4 — целевая архитектура
- **Task 3:** Encryption — требования при переносе PHI
- **Task 4:** Ishikawa — узкие места; рекомендация Strangler Fig

## Timeline

| Фаза | Срок | Scope |
|---|---|---|
| Phase 0 | Нед. 1–4 | Подготовка, абстракция, inventory |
| Phase 1 (MVP) | Мес. 2–3 | Scheduling + Portal + CRM |
| Phase 2 | Мес. 4–8 | Medical Records, Billing, Lab |
| Phase 3 | Мес. 9–12 | Analytics, филиалы, decommission legacy |
