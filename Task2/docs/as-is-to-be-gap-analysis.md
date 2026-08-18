# Gap-анализ As-Is → To-Be

## 1. Сводная таблица

| Область | As-Is | To-Be | Privacy by Design блок |
|---|---|---|---|
| Хранение PII/PHI | Excel, общий диск | PostgreSQL + Object Storage, encrypted | Data Domain Services + Vault |
| Контроль доступа | AD + NTFS ACL | RBAC + ABAC (Keycloak + OPA) | Security Layer |
| Классификация данных | Отсутствует | Теги на всех полях | Privacy Governance Layer |
| Согласие пациента | Бумага | Consent Management Service | Privacy Governance Layer |
| Аудит | Нет | Audit Service → Elasticsearch → SIEM | Security Layer |
| API / интеграции | OLE, ручной перенос | API Gateway + tag inheritance | Integration Layer |
| Аналитика | Excel + Jupyter | Data Lake + anonymization → ClickHouse | Analytics Layer |
| Уведомления | Телефон вручную | Notification Service (SMS/Push/Voice) | Business Layer |
| Платежи | ККМ-OLE + Excel | Payment Gateway (PCI DSS) | Business Layer + Security |
| Data Lineage | Нет | OpenMetadata | Privacy Governance + Analytics |

## 2. Закрытие проблем Task 1

| # Проблема (Task 1) | To-Be решение |
|---|---|
| P1: PHI на общем диске | Domain-separated PostgreSQL + encrypted object storage |
| P1: Нет аудита | Audit Service на всех операциях с tagged data |
| P1: Нет тегирования | Tagging Service + OpenMetadata + CI/CD validator |
| P1: Дубли Excel + 1C | Единый billing_db + sync adapter для 1C |
| P1: Медкарты без RBAC | Medical Records Service + ABAC (лечащий врач) |
| P2: Нет consent в IT | Consent Management Service |
| P2: Lab без API | Lab Integration API + field-level ACL |
| P2: Нет MFA | Keycloak MFA |
| P3: BI на сырых данных | Analytics Layer с обязательным anonymization |
| P3: Нет retention | Retention Service по tag.retention.* |

## 3. Этапы перехода

| Этап | Срок | Scope |
|---|---|---|
| **MVP** | ~2 мес. | CRM, Scheduling, Keycloak, PostgreSQL, базовый Audit, Patient Portal |
| **Phase 2** | ~6 мес. | Privacy Governance (tags, consent, OPA), Lab API, Payment Gateway |
| **Phase 3** | ~12 мес. | Analytics Layer, SIEM, Mobile App, Voice bot, CI/CD tag validator |

## 4. Архитектурные драйверы To-Be

1. **152-ФЗ / 323-ФЗ** — compliance by design через Privacy Governance Layer
2. **5× рост данных** — Kubernetes + PostgreSQL + ClickHouse (стек техдиректора)
3. **Новые интеграции** — tag inheritance, no re-validation
4. **BI / ML / AI** — Analytics Layer с privacy-preserving pipeline
5. **Мобильный ЛК** — tenant isolation (patient sees own data only)
