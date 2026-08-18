# Механизм тегирования данных

## 1. Цель

Единая таксономия тегов для автоматического применения политик безопасности (шифрование, доступ, retention, masking) без перевалидации при каждой новой интеграции — **Privacy by Design по умолчанию**.

## 2. Таксономия тегов

### 2.1. Классификация по чувствительности

| Тег | Описание | Примеры данных | Политика по умолчанию |
|---|---|---|---|
| `tag.sensitivity.public` | Общедоступные | Расписание врачей (без ФИО пациентов) | Без ограничений |
| `tag.sensitivity.internal` | Внутренние | Статистика без PII | RBAC: сотрудники |
| `tag.sensitivity.confidential` | Конфиденциальные | PII (ФИО, телефон) | Encrypt + RBAC + audit |
| `tag.sensitivity.restricted` | Ограниченные | PHI, финансы, документы | Encrypt + ABAC + audit + DLP |

### 2.2. Классификация по типу данных

| Тег | Описание |
|---|---|
| `tag.type.pii` | Персональные данные (152-ФЗ) |
| `tag.type.phi` | Медицинские данные (323-ФЗ, мед. тайна) |
| `tag.type.financial` | Финансовые данные |
| `tag.type.legal` | Договоры, согласия |
| `tag.type.operational` | Операционные (не содержат PII/PHI) |

### 2.3. Классификация по домену

| Тег | Домен | Хранилище (To-Be) |
|---|---|---|
| `tag.domain.patient` | Данные пациента | `patients_db` |
| `tag.domain.medical` | Медицинские записи | `medical_records_db` |
| `tag.domain.scheduling` | Запись на приём | `scheduling_db` |
| `tag.domain.billing` | Оплата | `billing_db` |
| `tag.domain.laboratory` | Анализы | `lab_db` |
| `tag.domain.hr` | Кадры | `hr_db` |
| `tag.domain.inventory` | ТМЦ | `inventory_db` |

### 2.4. Служебные теги

| Тег | Назначение |
|---|---|
| `tag.retention.{period}` | Срок хранения (напр. `7y`, `3y`, `1y`) |
| `tag.masking.required` | Обязательное маскирование в UI/логах |
| `tag.anonymize.for_analytics` | Обезличить перед загрузкой в Data Lake |
| `tag.consent.required` | Требуется согласие субъекта |
| `tag.audit.required` | Обязательный audit log при доступе |
| `tag.encryption.required` | Обязательное шифрование at-rest |

## 3. Пример разметки полей

```yaml
# patient_schema.yaml
fields:
  - name: full_name
    tags: [tag.type.pii, tag.sensitivity.confidential, tag.domain.patient, tag.masking.required, tag.encryption.required, tag.audit.required]
  - name: phone
    tags: [tag.type.pii, tag.sensitivity.confidential, tag.domain.patient, tag.masking.required, tag.encryption.required]
  - name: chronic_diseases
    tags: [tag.type.phi, tag.sensitivity.restricted, tag.domain.medical, tag.encryption.required, tag.audit.required, tag.consent.required]
  - name: lab_result
    tags: [tag.type.phi, tag.sensitivity.restricted, tag.domain.laboratory, tag.encryption.required, tag.audit.required, tag.anonymize.for_analytics]
  - name: payment_amount
    tags: [tag.type.financial, tag.sensitivity.restricted, tag.domain.billing, tag.encryption.required, tag.audit.required]
```

## 4. Инструменты тегирования

| Инструмент | Назначение | Применение в «Медикаменте» |
|---|---|---|
| **OpenMetadata** | Data catalog + tagging + lineage | Центральный реестр тегов, lineage для Data Lake |
| **Apache Atlas** | Metadata management + classification | Альтернатива OpenMetadata для Hadoop/S3 стека |
| **PostgreSQL Column Comments + RLS** | Теги на уровне колонок + Row Level Security | Основная СУБД (стек техдиректора) |
| **HashiCorp Vault** | Secrets + encryption keys + dynamic secrets | Управление ключами шифрования |
| **OPA (Open Policy Agent)** | Policy-as-code по тегам | ABAC: `allow if input.tags contains "tag.type.phi" and user.role == "doctor"` |
| **Custom Tagging API** | REST API для CRUD тегов | Интеграция с CRM, порталами, Lab API |
| **CI/CD Tag Validator** | Автопроверка релизов | Pipeline проверяет, что новые поля имеют теги |

## 5. Архитектура механизма тегирования

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│  Приложения │────▶│  Tagging API     │────▶│ OpenMetadata│
│ (CRM, Portal)│     │  (CRUD тегов)    │     │  (catalog)  │
└─────────────┘     └────────┬─────────┘     └──────┬──────┘
                             │                       │
                    ┌────────▼─────────┐     ┌───────▼──────┐
                    │  OPA (policies)  │     │ Data Lineage │
                    └────────┬─────────┘     └──────────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
        ┌─────▼─────┐ ┌─────▼─────┐ ┌─────▼─────┐
        │ PostgreSQL│ │   Vault   │ │   SIEM    │
        │  (RLS)    │ │  (keys)   │ │ (alerts)  │
        └───────────┘ └───────────┘ └───────────┘
```

## 6. Жизненный цикл тега

1. **Создание** — при проектировании схемы данных (schema-first) или через Tagging API.
2. **Валидация** — CI/CD pipeline проверяет наличие тегов у всех полей (`tag.sensitivity.*` обязателен).
3. **Применение политик** — OPA/Vault/RLS автоматически применяют шифрование, masking, audit.
4. **Мониторинг** — SIEM алертит при доступе к `tag.sensitivity.restricted` без авторизации.
5. **Lineage** — OpenMetadata отслеживает, как тегированные данные перемещаются между системами.
6. **Retention** — по `tag.retention.*` автоматическое удаление/архивация.

## 7. Правила автоматического тегирования

| Правило | Условие | Действие |
|---|---|---|
| R1 | Поле содержит «ФИО», «name», «surname» | Авто-тег `tag.type.pii` |
| R2 | Поле содержит «diagnosis», «disease», «analysis» | Авто-тег `tag.type.phi` |
| R3 | Поле содержит «amount», «payment», «price» | Авто-тег `tag.type.financial` |
| R4 | Любое поле с `tag.type.phi` | Добавить `tag.encryption.required`, `tag.audit.required` |
| R5 | Данные экспортируются в Data Lake | Проверить `tag.anonymize.for_analytics` |
| R6 | Новая API-интеграция | Валидация: response не содержит untagged restricted fields |

## 8. Интеграция с API (Lab, партнёры)

API-контракты **наследуют теги** из schema:

```json
{
  "field": "lab_result",
  "tags": ["tag.type.phi", "tag.sensitivity.restricted"],
  "api_policy": {
    "visible_to": ["doctor", "patient_owner"],
    "masked_for": ["reception"],
    "hidden_for": ["warehouse", "external_partner"],
    "encryption": "required",
    "audit": "required"
  }
}
```

Новые интеграции проходят через Tagging API — если поле tagged `restricted`, политика применяется автоматически, без ручной перевалидации.
