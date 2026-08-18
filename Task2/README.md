# Task 2. Проектирование решения (Privacy by Design)

Проектирование целевой архитектуры «Медикаменте» с механизмами управления рисками конфиденциальности **до реализации**.

## Содержание

| Артефакт | Описание |
|---|---|
| [c4-context-to-be.drawio](c4-context-to-be.drawio) | **C4 Context (Level 1)** — целевое состояние системы |
| [c4-container-to-be.drawio](c4-container-to-be.drawio) | C4 Container (Level 2) — блоки Privacy by Design |
| [docs/as-is-to-be-gap-analysis.md](docs/as-is-to-be-gap-analysis.md) | Gap-анализ As-Is → To-Be |
| [docs/privacy-by-design-blocks.md](docs/privacy-by-design-blocks.md) | Новые блоки C4 и принципы PbD |
| [docs/risk-management-mechanisms.md](docs/risk-management-mechanisms.md) | Механизмы управления рисками |
| [docs/analytics-layer.md](docs/analytics-layer.md) | Аналитический слой с Privacy by Design |

## Ключевые решения

### Новые блоки C4 (Privacy by Design)

1. **Privacy Governance Layer** — тегирование, consent, policy engine, data subject rights
2. **Security Layer** — IAM, Vault, Audit, DLP, SIEM
3. **Integration Layer** — API Gateway с field-level ACL и наследованием тегов
4. **Analytics Layer** — anonymization pipeline, Data Lake (3 zones), ClickHouse
5. **Business Application Layer** — порталы, CRM, scheduling, medical records, billing

### Принципы PbD в архитектуре

| Принцип | Реализация в To-Be |
|---|---|
| Proactive not Reactive | Политики по тегам до деплоя (CI/CD validator) |
| Privacy as the Default | Restricted-by-default API, deny unless allowed |
| Full Functionality | Разделение доменов без потери бизнес-функций |
| End-to-End Security | TLS + encryption at-rest + audit на всех слоях |
| Visibility and Transparency | OpenMetadata lineage, audit dashboard |
| Respect for User Privacy | Consent management, right to erasure |

## Диаграммы

Открыть в [draw.io](https://app.diagrams.net/):

- **Context (обязательная):** `c4-context-to-be.drawio`
- **Container (детализация блоков):** `c4-container-to-be.drawio`

## Связь с Task 1

Task 2 развивает выводы Task 1: проблемные зоны P1–P3 закрываются проектируемыми блоками Privacy Governance и Analytics Layer.
