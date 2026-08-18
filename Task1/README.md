# Task 1. Анализ безопасности системы «Медикаменте»

Анализ состояния As-Is: конфиденциальные данные, потоки данных, аудит безопасности и рекомендации по защите.

## Содержание

| Артефакт | Описание |
|---|---|
| [problem-areas.md](problem-areas.md) | Список проблемных зон |
| [docs/confidential-data-inventory.md](docs/confidential-data-inventory.md) | Инвентаризация конфиденциальных данных |
| [docs/security-audit.md](docs/security-audit.md) | Аудит мер безопасности и сопоставление с практиками |
| [docs/data-protection-matrix.md](docs/data-protection-matrix.md) | Матрица данных и способов защиты |
| [docs/data-tagging-mechanism.md](docs/data-tagging-mechanism.md) | Механизм тегирования данных |
| [docs/security-tools-and-measures.md](docs/security-tools-and-measures.md) | Инструменты и меры конфиденциальности |

## Диаграммы потоков данных (DFD)

Нотация: **Gane–Sarson** (Level 1, physical DFD).  
Правила: каждый процесс имеет вход и выход; каждое хранилище — входящий и исходящий поток.

### As-Is (текущее состояние)

| № | Процесс | Файл |
|---|---|---|
| 1 | Регистрация пациента | [dfd/as-is/01-patient-registration.drawio](dfd/as-is/01-patient-registration.drawio) |
| 2 | Запись на приём | [dfd/as-is/02-appointment-booking.drawio](dfd/as-is/02-appointment-booking.drawio) |
| 3 | Приём оплаты | [dfd/as-is/03-payment-processing.drawio](dfd/as-is/03-payment-processing.drawio) |
| 4 | Ведение медицинской карты | [dfd/as-is/04-medical-records.drawio](dfd/as-is/04-medical-records.drawio) |
| 5 | Учёт результатов анализов | [dfd/as-is/05-lab-results.drawio](dfd/as-is/05-lab-results.drawio) |
| 6 | Учёт ТМЦ | [dfd/as-is/06-inventory-management.drawio](dfd/as-is/06-inventory-management.drawio) |
| 7 | Бухгалтерия и кадры | [dfd/as-is/07-accounting-hr.drawio](dfd/as-is/07-accounting-hr.drawio) |

### To-Be (с мерами безопасности)

| № | Процесс | Файл |
|---|---|---|
| 1 | Регистрация пациента | [dfd/to-be/01-patient-registration.drawio](dfd/to-be/01-patient-registration.drawio) |
| 2 | Запись на приём | [dfd/to-be/02-appointment-booking.drawio](dfd/to-be/02-appointment-booking.drawio) |
| 3 | Приём оплаты | [dfd/to-be/03-payment-processing.drawio](dfd/to-be/03-payment-processing.drawio) |
| 4 | Ведение медицинской карты | [dfd/to-be/04-medical-records.drawio](dfd/to-be/04-medical-records.drawio) |
| 5 | Учёт результатов анализов | [dfd/to-be/05-lab-results.drawio](dfd/to-be/05-lab-results.drawio) |
| 6 | Учёт ТМЦ | [dfd/to-be/06-inventory-management.drawio](dfd/to-be/06-inventory-management.drawio) |
| 7 | Бухгалтерия и кадры | [dfd/to-be/07-accounting-hr.drawio](dfd/to-be/07-accounting-hr.drawio) |

Диаграммы открываются в [draw.io](https://app.diagrams.net/) или VS Code с расширением Draw.io Integration.

## Применённые принципы

- **Privacy by Design** — защита встроена в целевые потоки данных (To-Be DFD)
- **Data Minimization** — сбор и хранение только необходимых категорий данных
- **Data Lineage** — прослеживаемость происхождения и движения данных в To-Be архитектуре
