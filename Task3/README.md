# Task 3. Оценка Data Encryption at Rest and In Transit

Стратегия защиты данных «Медикаменте»: классификация, шифрование at-rest / in-transit, инструменты и автоматизированный контроль.

## Содержание

| Артефакт | Описание |
|---|---|
| [data-classification.md](data-classification.md) | Классификация данных по состоянию, чувствительности и рискам |
| [data-protection-registry.md](data-protection-registry.md) | **Реестр: данные → обоснование → инструменты защиты** |
| [encryption-strategy.md](encryption-strategy.md) | Стратегия шифрования at-rest и in-transit |
| [automated-controls.md](automated-controls.md) | Средства автоматизированного контроля |
| [tools-registry.md](tools-registry.md) | Реестр программных и аппаратных средств защиты |

## Ключевые решения

| Состояние данных | Стандарт | Инструмент |
|---|---|---|
| **At Rest** (хранение) | AES-256 | PostgreSQL TDE, Vault, Object Storage SSE |
| **In Transit** (передача) | TLS 1.3 / mTLS | API Gateway, Kong, service mesh |
| **In Use** (обработка) | RBAC/ABAC + masking | Keycloak, OPA, column-level encryption |

## Связь с предыдущими заданиями

- **Task 1:** матрица данных и тегирование → основа классификации Task 3
- **Task 2:** Privacy Governance Layer → целевая инфраструктура для шифрования
