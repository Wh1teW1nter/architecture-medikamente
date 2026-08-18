# Реестр программных и аппаратных средств защиты данных

## 1. Программные средства

### 1.1. Шифрование at-rest

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-01 | **PostgreSQL + pgcrypto** | СУБД | TDE, column-level encryption | C2 PII, C3 PHI | Open Source |
| SW-02 | **HashiCorp Vault** | Key Management | DEK/KEK, rotation, dynamic secrets | Keys for all C2/C3 | Open Source / Enterprise |
| SW-03 | **MinIO / S3-compatible** | Object Storage | SSE-AES-256 для файлов | C3 scans, documents | Open Source |
| SW-04 | **pgBackRest** | Backup | Encrypted backup (AES-256-CBC) | C2–C3 backup | Open Source |
| SW-05 | **Elasticsearch** | Search/Audit | Index encryption at-rest | Audit logs | Open Source / Elastic |
| SW-06 | **LUKS / BitLocker** | OS FDE | Full disk encryption | All volumes | OS built-in |

### 1.2. Шифрование in-transit

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-07 | **Kong / NGINX Ingress** | API Gateway | TLS 1.3 termination | All API traffic | Open Source |
| SW-08 | **Istio / Linkerd** | Service Mesh | mTLS between services | Internal C2/C3 | Open Source |
| SW-09 | **Keycloak** | IAM | OAuth2/OIDC, JWT, MFA | Credentials, sessions | Open Source |
| SW-10 | **Kafka (TLS + SASL)** | Event streaming | Encrypted CDC pipeline | C2–C3 events | Open Source |
| SW-11 | **OpenSSL / cert-manager** | PKI | Certificate management, auto-renewal | TLS certs | Open Source |

### 1.3. Контроль доступа и политики

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-12 | **OPA (Open Policy Agent)** | Policy Engine | ABAC by tags, deny-by-default | C2–C3 access | Open Source |
| SW-13 | **PostgreSQL RLS** | DB Security | Row-level tenant isolation | patient_id scope | Built-in |
| SW-14 | **OpenMetadata** | Data Catalog | Tags, classification, lineage | Metadata | Open Source |

### 1.4. DLP, audit, monitoring

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-15 | **Microsoft Purview DLP** | DLP | E-mail PII/PHI control | Exchange | Commercial |
| SW-16 | **Fluentd / Logstash** | Log processing | PII/PHI sanitization | Logs | Open Source |
| SW-17 | **Victoria Metrics + Grafana** | Monitoring | Metrics, dashboards, alerts | System metrics | Open Source |
| SW-18 | **Alertmanager** | Alerting | Incident notification | Alerts | Open Source |
| SW-19 | **pg_audit** | DB Audit | PostgreSQL access logging | PHI tables | Open Source |
| SW-20 | **Semgrep / Trivy** | Security scanning | SAST, container scan | Code, images | Open Source |

### 1.5. Anonymization и analytics

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-21 | **Custom Anonymization Pipeline** | ETL | k-anonymity, pseudonymization | C2–C3 → C1 | Custom |
| SW-22 | **ClickHouse** | OLAP | Analytics on anonymized data | C1 analytics | Open Source |
| SW-23 | **Apache Airflow** | Orchestration | Pipeline scheduling | ETL jobs | Open Source |

### 1.6. Legacy integration

| # | Средство | Тип | Назначение | Данные | Лицензия |
|---|---|---|---|---|---|
| SW-24 | **1C Sync Adapter (TLS)** | Integration | Encrypted sync with 1C | C3 Financial | Custom |
| SW-25 | **Payment Gateway** | Payment | PCI DSS tokenization | C3 PAN (token) | Commercial |

## 2. Аппаратные средства

| # | Средство | Тип | Назначение | Применение | Статус |
|---|---|---|---|---|---|
| HW-01 | **Сервер Windows Server 2022** | Server | Active Directory, DNS, Exchange, файловый сервер | As-Is infra; To-Be: AD + Exchange only | Есть |
| HW-02 | **Kubernetes cluster (bare-metal/VM)** | Compute | Orchestration всех To-Be сервисов | Production workloads | Phase 1 (deploy) |
| HW-03 | **HSM (опционально)** | Hardware Security Module | Master key storage для Vault | C3 PHI keys | Phase 3 (optional) |
| HW-04 | **Encrypted storage (SSD/HDD)** | Storage | LUKS/BitLocker FDE | PostgreSQL, Object Storage, Backup | MVP |
| HW-05 | **Network firewall** | Network | Segmentation, block non-TLS | Perimeter | Есть |
| HW-06 | **KКМ (контрольно-кассовая машина)** | POS | Фискализация | Payment (via Gateway, not OLE) | Есть (upgrade) |
| HW-07 | **Offsite backup storage** | Storage | Encrypted backup copies | C2–C3 archive | MVP |
| HW-08 | **UPS / power protection** | Power | Availability (CIA) | All servers | Recommended |

## 3. Матрица «средство × класс данных × состояние»

```
                    At Rest    In Transit   In Use    Archive
C3 PHI              SW-01,02   SW-07,08     SW-12     SW-04
                    SW-03      SW-10        SW-13     HW-04
                    SW-06                   SW-16

C2 PII              SW-01,02   SW-07,09     SW-12     SW-04
                    SW-06                   SW-14

C3 Financial        SW-01,02   SW-07,25     SW-12     SW-04
                                         SW-24

C3 Credentials      SW-02      SW-09        SW-09     —
                                         SW-12

All (monitoring)    SW-19      SW-07        SW-15     SW-04
                    SW-05      SW-11        SW-16     HW-07
                               SW-17,18
```

## 4. Стоимость и приоритет внедрения

| Приоритет | Средства | Этап | Оценка |
|---|---|---|---|
| **P0 (MVP)** | SW-01, 02, 07, 09, 12, 19 + HW-04 | ~2 мес. | Open Source — минимальные лицензии |
| **P1 (Phase 2)** | SW-03, 04, 08, 10, 15, 24, 25 | ~6 мес. | Payment Gateway — commercial |
| **P2 (Phase 3)** | SW-21, 22, 23 + HW-03 (HSM) | ~12 мес. | HSM — optional, ~$5–15K |

## 5. Соответствие стеку техдиректора

| Компонент техдиректора | Средство защиты Task 3 |
|---|---|
| Java | Spring Security + Vault integration, TLS |
| PostgreSQL | TDE, pgcrypto, RLS, pg_audit |
| ClickHouse | Analytics zone only (anonymized), TLS |
| Elastic | Audit log encryption, SIEM |
| Kubernetes | cert-manager, Istio mTLS, encrypted PV |
| Victoria Metrics | Monitoring encryption coverage metrics |

## 6. Итоговая таблица (формат задания)

| Данные | В чём необходимость защиты | Инструменты защиты |
|---|---|---|
| PII (ФИО, контакты, адрес) | 152-ФЗ; идентификация; фишинг | PostgreSQL TDE + Vault, TLS 1.3 (Kong), Keycloak RBAC, OPA masking |
| PHI (диагнозы, анализы, мед. карты) | 323-ФЗ мед. тайна; максимальный вред | Column encryption, mTLS (Istio), ABAC (OPA), audit (Elasticsearch) |
| Financial (платежи, PAN) | PCI DSS; fraud | Payment Gateway, tokenization, TLS 1.3, pgBackRest backup |
| Legal (договоры, consent) | Юридическая сила; 152-ФЗ ст. 9 | Object Storage SSE, Consent Service, ЭЦП, audit |
| Credentials (пароли, tokens) | Компрометация → доступ ко всем данным | Keycloak (MFA), Vault, Argon2 hash, TLS 1.3 |
| Backup | Полная копия C2/C3; часто не защищён | pgBackRest AES-256, Vault keys, offsite (HW-07) |
| Analytics | Re-identification из обезличенных | Anonymization Pipeline, k-anonymity, ClickHouse (C1 only) |
| E-mail | Неконтролируемый канал | Exchange TLS, Microsoft Purview DLP |
| Legacy 1C sync | OLE без шифрования | TLS Sync Adapter (SW-24), payload minimization |

Полный реестр (25 SW + 8 HW) — в разделах 1–2 этого документа.
