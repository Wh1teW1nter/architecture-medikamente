# Инструменты, способы и меры обеспечения конфиденциальности

## 1. По этапам потока данных

| Этап | Угроза (As-Is) | Мера / инструмент (To-Be) | Принцип |
|---|---|---|---|
| **Сбор данных** | Избыточный сбор, нет consent | Consent Management Platform, Data Minimization forms | Privacy by Design, Data Minimization |
| **Ввод данных** | Ошибки, нет валидации | Input validation, schema enforcement (JSON Schema) | Privacy by Design |
| **Передача (in-transit)** | OLE/TCP без шифрования | TLS 1.3, mTLS между сервисами, API Gateway | Encryption in-transit |
| **Хранение (at-rest)** | Excel/файлы без шифрования | PostgreSQL TDE, AES-256, Vault (key management) | Encryption at-rest |
| **Обработка** | Нет RBAC | Keycloak (IAM) + OPA (ABAC policies) | Least Privilege |
| **Отображение (UI)** | Полные данные всем | Field-level masking, partial obfuscation | Data Minimization |
| **Логирование** | PII/PHI в логах | Structured logging + auto-masking (tag.masking.required) | Privacy by Design |
| **Аналитика (BI/ML)** | Сырые PII в Excel | Data Lake + anonymization pipeline (k-anonymity) | Anonymization |
| **Backup** | Незашифрованные копии | Encrypted backups (AES-256), Vault keys | Encryption at-rest |
| **Удаление** | Нет процесса | Retention policies по tag.retention.*, secure erase | Right to erasure |
| **Аудит** | Нет логов | Audit log service → Elasticsearch → SIEM | Data Lineage |
| **Мониторинг** | Нет алертов | Victoria Metrics + Grafana + alert rules | Defense in Depth |
| **E-mail** | PII/PHI в письмах | Exchange DLP policies | DLP |
| **API (Lab, партнёры)** | Нет API | API Gateway + field-level ACL + tag inheritance | Security by Default |

## 2. Стек инструментов (с учётом текущего стека техдиректора)

| Категория | Инструмент | Назначение |
|---|---|---|
| **СУБД** | PostgreSQL | Основное хранилище PII/PHI с RLS, column encryption |
| **IAM** | Keycloak | Аутентификация, RBAC, OAuth2/OIDC для порталов |
| **Policy Engine** | OPA (Open Policy Agent) | ABAC по тегам данных |
| **Secrets / Keys** | HashiCorp Vault | Управление ключами шифрования, rotation |
| **Data Catalog** | OpenMetadata | Тегирование, lineage, classification |
| **Audit / Search** | Elasticsearch | Хранение и поиск audit logs |
| **Analytics DB** | ClickHouse | BI-аналитика на обезличенных данных |
| **Monitoring** | Victoria Metrics + Grafana | Метрики, алерты на аномалии доступа |
| **Orchestration** | Kubernetes | Изоляция сервисов, network policies |
| **API Gateway** | Kong / NGINX Ingress | TLS termination, rate limiting, auth |
| **DLP** | Microsoft Purview / Exchange DLP | Контроль утечек через e-mail |
| **CI/CD Security** | Custom tag validator + SAST | Автопроверка релизов на работу с tagged data |
| **Payment** | PCI-compliant payment gateway | Замена прямой связи ККМ-OLE |
| **Backup** | pgBackRest (encrypted) | Шифрованные бэкапы PostgreSQL |

## 3. Меры по процессам

### 3.1. Регистрация пациента

| Мера | Инструмент |
|---|---|
| Цифровое согласие на обработку ПДн | Consent module в CRM |
| Шифрование PII at-rest | PostgreSQL + Vault |
| RBAC (только ресепшен) | Keycloak + OPA |
| Audit log | Elasticsearch |
| Data Minimization (базовая vs расширенная форма) | CRM forms |

### 3.2. Запись на приём

| Мера | Инструмент |
|---|---|
| Разделение PII и PHI доменов | PostgreSQL (separate schemas) |
| ABAC (врач → свои пациенты) | OPA |
| Шифрование in-transit | TLS через API Gateway |
| Audit log | Elasticsearch |

### 3.3. Приём оплаты

| Мера | Инструмент |
|---|---|
| Платёжный шлюз вместо Excel+OLE | Payment Gateway (PCI DSS) |
| Шифрование транзакций | TLS 1.3 |
| SoD (кассир ≠ бухгалтер) | RBAC |
| Audit log финансовых операций | Elasticsearch + 1С audit |

### 3.4. Медицинская карта

| Мера | Инструмент |
|---|---|
| Encrypted object storage для сканов | S3-compatible + AES-256 |
| ABAC (лечащий врач) | OPA |
| Версионирование документов | PostgreSQL + object storage versioning |
| Audit каждого доступа | Elasticsearch |
| Data Lineage | OpenMetadata |

### 3.5. Результаты анализов

| Мера | Инструмент |
|---|---|
| Lab API с field-level ACL | API Gateway + OPA |
| Tenant isolation (patient_id scope) | PostgreSQL RLS |
| Masking PHI в API response | API middleware |
| Audit | Elasticsearch |

### 3.6. Учёт ТМЦ

| Мера | Инструмент |
|---|---|
| Миграция 1С в client-server mode | 1С:Enterprise |
| RBAC (склад) | Keycloak |
| Audit | 1С built-in + Elasticsearch |

### 3.7. Бухгалтерия и кадры

| Мера | Инструмент |
|---|---|
| RBAC (HR vs бухгалтер) | Keycloak + 1С roles |
| Шифрование кадровых данных | PostgreSQL / 1С encryption |
| Audit | Elasticsearch |

## 4. Матрица «тег → автоматическая мера»

| Тег | Автоматически применяемые меры |
|---|---|
| `tag.sensitivity.public` | — |
| `tag.sensitivity.internal` | RBAC (employee) |
| `tag.sensitivity.confidential` | Encrypt + RBAC + audit + masking in logs |
| `tag.sensitivity.restricted` | Encrypt + ABAC + audit + DLP + masking in UI/logs |
| `tag.anonymize.for_analytics` | Anonymization pipeline перед Data Lake |
| `tag.consent.required` | Consent check before processing |
| `tag.retention.*` | Scheduled deletion job |

## 5. План поэтапного внедрения

| Этап | Срок | Меры |
|---|---|---|
| **MVP** | ~2 мес. | Тегирование, RBAC, PostgreSQL, TLS, базовый audit log |
| **Phase 2** | ~6 мес. | ABAC (OPA), Vault, Lab API, payment gateway |
| **Phase 3** | ~12 мес. | Data Lake + anonymization, DLP, SIEM, CI/CD tag validator, mobile app security |
