# Новые блоки C4 и Privacy by Design

## 1. Обзор целевой архитектуры

Целевая система «Платформа Медикаменте» проектируется как **многослойная платформа** с горизонтальными cross-cutting слоями Privacy by Design, которые пронизывают все бизнес-блоки.

```
┌─────────────────────────────────────────────────────────────────────┐
│                        External Actors & Systems                     │
│  Patient │ Staff │ Laboratory │ Payment Provider │ 1C │ Partners   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTPS / mTLS
┌──────────────────────────────▼──────────────────────────────────────┐
│                      Integration Layer                               │
│              API Gateway (Kong) + Field-level ACL                    │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
┌───────▼────────┐  ┌─────────▼─────────┐  ┌────────▼────────┐
│   Business     │  │    Privacy        │  │    Security     │
│  Application   │  │   Governance      │  │     Layer       │
│    Layer       │  │     Layer         │  │                 │
└───────┬────────┘  └─────────┬─────────┘  └────────┬────────┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│                      Data Domain Layer                               │
│   patients_db │ medical_records_db │ scheduling_db │ billing_db ...  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ anonymized pipeline only
┌──────────────────────────────▼──────────────────────────────────────┐
│                      Analytics Layer                                 │
│   Anonymization → Data Lake (3 zones) → ClickHouse → BI / ML / AI  │
└─────────────────────────────────────────────────────────────────────┘
```

## 2. Новые блоки C4 (Container Level)

### 2.1. Privacy Governance Layer

| Контейнер | Назначение | PbD принцип |
|---|---|---|
| **Tagging Service** | CRUD тегов, автоклассификация полей | Privacy as the Default |
| **OpenMetadata** | Data catalog, lineage, classification | Visibility and Transparency |
| **Consent Management Service** | Сбор, хранение, проверка согласий | Respect for User Privacy |
| **Policy Engine (OPA)** | ABAC-политики по тегам | Proactive not Reactive |
| **Data Subject Rights Service** | Доступ, удаление, прекращение обработки | Respect for User Privacy |
| **Retention Service** | Автоудаление по tag.retention.* | Data Minimization |

**Как работает:** каждый запрос к Business Layer проходит через Policy Engine. OPA проверяет: (1) роль пользователя, (2) теги данных, (3) наличие consent. Без явного allow — deny.

### 2.2. Security Layer

| Контейнер | Назначение | PbD принцип |
|---|---|---|
| **IAM (Keycloak)** | Аутентификация, RBAC, MFA, OAuth2/OIDC | End-to-End Security |
| **Vault** | Ключи шифрования, rotation, dynamic secrets | End-to-End Security |
| **Audit Service** | Immutable log всех операций с tagged data | Visibility and Transparency |
| **SIEM / Alerting** | Victoria Metrics + Grafana + anomaly detection | Proactive not Reactive |
| **DLP Gateway** | Контроль исходящих PII/PHI (e-mail, export) | End-to-End Security |

### 2.3. Integration Layer

| Контейнер | Назначение | PbD принцип |
|---|---|---|
| **API Gateway (Kong)** | TLS termination, rate limit, auth | End-to-End Security |
| **API Privacy Middleware** | Field masking, tag validation, response filtering | Privacy as the Default |
| **Lab Integration Adapter** | mTLS API к лаборатории | Full Functionality |
| **Partner API Adapter** | Tag inheritance для новых интеграций | Proactive not Reactive |
| **1C Sync Adapter** | TLS sync, без PII/PHI в payload где возможно | Data Minimization |

### 2.4. Business Application Layer

| Контейнер | Назначение | Домены данных |
|---|---|---|
| **Patient Portal / Mobile App** | ЛК пациента: запись, свои данные | scheduling, own PHI (RLS) |
| **Reception Portal** | Управление записями, регистрация | PII (RBAC: reception) |
| **CRM Service** | Сбор и управление данными клиентов | PII, consent |
| **Scheduling Service** | Запись, напоминания | scheduling + PII ref |
| **Medical Records Service** | Мед. карты, заключения | PHI (ABAC: doctor) |
| **Billing / Payment Service** | Платежи через gateway | financial |
| **Notification Service** | SMS, Push, Voice bot | PII ref (tokenized) |
| **Inventory Service** | ТМЦ (sync с 1C) | operational |

### 2.5. Data Domain Layer

| Контейнер | Технология | Теги по умолчанию |
|---|---|---|
| **patients_db** | PostgreSQL + RLS | tag.type.pii, tag.sensitivity.confidential |
| **medical_records_db** | PostgreSQL + RLS | tag.type.phi, tag.sensitivity.restricted |
| **scheduling_db** | PostgreSQL | tag.domain.scheduling |
| **billing_db** | PostgreSQL | tag.type.financial |
| **lab_db** | PostgreSQL | tag.type.phi |
| **hr_db** | PostgreSQL | tag.type.pii |
| **Object Storage** | S3-compatible, AES-256 | tag.type.phi (scans) |

### 2.6. Analytics Layer (Privacy-preserving)

| Контейнер | Назначение | PbD принцип |
|---|---|---|
| **Anonymization Pipeline** | k-anonymity, pseudonymization перед загрузкой | Data Minimization |
| **Data Lake — Raw Zone** | Staging (encrypted, access restricted) | End-to-End Security |
| **Data Lake — Trusted Zone** | Валидированные, tagged данные | Visibility and Transparency |
| **Data Lake — Analytics Zone** | Только обезличенные данные | Privacy as the Default |
| **ClickHouse** | OLAP на analytics zone | Data Minimization |
| **ML/AI Platform** | Модели только на anonymized data | Respect for User Privacy |
| **BI Dashboard (Grafana/Superset)** | P&L, ABC без PII | Full Functionality |

## 3. Privacy by Design — 7 принципов в блоках

| # | Принцип Ann Cavoukian | Блок(и) | Механизм |
|---|---|---|---|
| 1 | Proactive not Reactive | OPA, CI/CD Tag Validator, SIEM | Политики до деплоя, алерты до инцидента |
| 2 | Privacy as the Default | API Middleware, Analytics Zone | Deny by default, anonymized by default |
| 3 | Privacy Embedded into Design | Все слои | Теги в schema-first design |
| 4 | Full Functionality | Business Layer | Разделение доменов, не отключение функций |
| 5 | End-to-End Security | Vault, TLS, Encryption | Encrypt in transit + at rest |
| 6 | Visibility and Transparency | OpenMetadata, Audit | Lineage + audit dashboard для DPO |
| 7 | Respect for User Privacy | Consent, Data Subject Rights | Consent + erasure + access request |

## 4. Cross-cutting: как PbD пронизывает систему

```
Запрос → API Gateway → Auth (Keycloak) → Policy (OPA)
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    │                         │                         │
              tag check               consent check              role/ABAC
                    │                         │                         │
                    └─────────────────────────┼─────────────────────────┘
                                              ▼
                                    Business Service
                                              │
                              encrypt / mask / audit
                                              ▼
                                         Data Domain
                                              │
                              (optional) anonymize pipeline
                                              ▼
                                      Analytics Layer
```

## 5. Проектирование «до реализации»

| Механизм | Артефакт проектирования | Когда применяется |
|---|---|---|
| Threat Modeling | STRIDE per container | Design phase |
| Privacy Impact Assessment | PIA document per data domain | Before MVP |
| Policy-as-Code | OPA Rego policies in Git | Before deploy |
| Schema-first tagging | YAML schemas with mandatory tags | Development |
| CI/CD gate | Tag validator in pipeline | Every release |
| API contract review | OpenAPI + tag annotations | Every new integration |
