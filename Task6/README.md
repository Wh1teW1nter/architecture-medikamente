# Task 6. Движок классификации данных

Проектирование слоя классификации данных перед пакетной загрузкой в аналитическое хранилище с учётом Privacy by Design.

## Содержание

| Артефакт | Описание |
|---|---|
| [c2-classification-engine.drawio](c2-classification-engine.drawio) | **C2-диаграмма** движка классификации |
| [docs/classification-engine-design.md](docs/classification-engine-design.md) | Архитектура движка, обработка schema drift |
| [docs/data-lake-layers.md](docs/data-lake-layers.md) | Слои хранилища и меры для конфиденциальных данных |
| [docs/metrics-and-scalability.md](docs/metrics-and-scalability.md) | Метрики эффективности и масштабирование |

## Ключевые решения

- **Classification Engine** — pipeline между operational systems и Data Lake
- **Schema Discovery** — автоматическое обнаружение структурных изменений
- **Auto-Classifier** — rule-based + ML для неразмеченных данных
- **5 зон Data Lake:** Landing → Classification → Trusted → Restricted Vault → Analytics
- **Quarantine + Manual Review** — для данных с низкой confidence классификации

## Связь с предыдущими заданиями

- **Task 1:** таксономия тегов (`tag.type.*`, `tag.sensitivity.*`)
- **Task 2:** Analytics Layer (3 zones) → расширено до 5 zones
- **Task 3:** классификация C0–C3, anonymization pipeline
