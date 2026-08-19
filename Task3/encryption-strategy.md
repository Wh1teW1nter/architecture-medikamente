# Стратегия шифрования: At Rest и In Transit

## 1. Архитектура управления ключами (Key Management)

```
┌─────────────────────────────────────────────────────────────┐
│                    HashiCorp Vault                           │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ Master Key  │  │ Data Keys    │  │ Rotation Policy   │  │
│  │ (HSM/opt.)  │  │ (per domain) │  │ (90 days)         │  │
│  └─────────────┘  └──────────────┘  └───────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │ dynamic secrets / DEK
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
  PostgreSQL          Object Storage       Backup
  (TDE/column)        (SSE-AES-256)       (pgBackRest)
```

### Принципы

| Принцип | Реализация |
|---|---|
| Separation of duties | Vault admin ≠ DB admin ≠ app developer |
| Key rotation | Data keys — 90 дней; TLS certs — 365 дней |
| No keys in code | Vault Agent / CSI driver inject at runtime |
| Envelope encryption | Vault DEK → encrypt data; KEK in Vault/HSM |

## 2. Encryption at Rest

### 2.1. PostgreSQL (основное хранилище C2/C3)

| Уровень | Метод | Инструмент | Данные |
|---|---|---|---|
| **Disk / Volume** | LUKS / BitLocker (Windows Server) | OS-level FDE | Все тома с данными |
| **Database TDE** | Transparent Data Encryption | PostgreSQL pgcrypto / pg_tde | Вся БД |
| **Column-level** | AES-256-GCM per column | pgcrypto + Vault DEK | PHI: диагнозы, анализы; PII: телефон, адрес |
| **Row-level** | RLS (не encryption, но isolation) | PostgreSQL RLS | patient_id scope |

```sql
-- Пример: column-level encryption
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Ключ из Vault через application layer
INSERT INTO medical_records (patient_id, diagnosis_enc)
VALUES ($1, pgp_sym_encrypt($2, vault_dek));
```

### 2.2. Object Storage (сканы, документы)

| Параметр | Значение |
|---|---|
| Алгоритм | AES-256-GCM |
| Режим | Server-Side Encryption (SSE) |
| Key management | Vault-managed keys per bucket |
| File-level | Дополнительно: client-side encryption для C3 scans |

### 2.3. Data Lake (3 zones)

| Zone | Encryption | Access |
|---|---|---|
| Raw | SSE-AES-256 | Data Engineer + Vault policy |
| Trusted | SSE-AES-256 | Data Engineer + DPO read |
| Analytics | SSE-AES-256 | BA/ML (anonymized — lower risk) |

### 2.4. Elasticsearch (audit logs)

| Параметр | Значение |
|---|---|
| Index encryption | Elasticsearch encryption at rest (X-Pack / OpenSearch) |
| Integrity | Immutable index policy |
| Retention | 3 года (compliance) |

### 2.5. Backup

| Параметр | Значение |
|---|---|
| Tool | pgBackRest |
| Algorithm | AES-256-CBC |
| Key | Vault-managed, separate from production DEK |
| Offsite | Encrypted transfer (TLS) + encrypted storage |
| Test | Monthly restore verification |

### 2.6. Legacy: 1C

| Параметр | Значение |
|---|---|
| As-Is | Файловый режим, без TDE |
| To-Be | Миграция client-server; disk encryption; TLS sync adapter |
| Data scope | Financial only — no PHI in sync payload |

## 3. Encryption in Transit

### 3.1. External-facing (Internet / Patient)

| Поток | Протокол | Cipher suites | Certificate |
|---|---|---|---|
| Patient Portal → API Gateway | HTTPS TLS 1.3 | TLS_AES_256_GCM_SHA384 | Let's Encrypt / internal CA |
| Mobile App → API | HTTPS TLS 1.3 | TLS_AES_256_GCM_SHA384 | Certificate pinning |

### 3.2. Internal services (Kubernetes)

| Поток | Протокол | Инструмент |
|---|---|---|
| Gateway → Business Services | mTLS | Istio / Linkerd service mesh |
| Service → PostgreSQL | TLS (sslmode=verify-full) | PostgreSQL SSL |
| Service → Vault | HTTPS TLS 1.3 | Vault API |
| Service → Kafka | TLS 1.3 + SASL SCRAM | Kafka brokers |
| Service → Object Storage | HTTPS TLS 1.3 | MinIO / S3 API |
| Service → Elasticsearch | HTTPS TLS 1.3 | Elastic REST |

### 3.3. External integrations

| Поток | Протокол | Требования |
|---|---|---|
| Lab API | mTLS (mutual) | Client cert + server cert; field-level ACL |
| Payment Provider | TLS 1.3 | PCI DSS; tokenized payload |
| Partner API | TLS 1.3 + OAuth2 | Tag inheritance; no raw PHI |
| 1C Sync Adapter | TLS 1.3 | Payload minimization |
| SMS/Push/Voice | TLS 1.3 | Tokenized patient reference only |

### 3.4. As-Is → To-Be migration (критичные потоки)

| As-Is | Проблема | To-Be |
|---|---|---|
| ККМ → 1C (OLE/TCP) | Нет шифрования | Payment Gateway → billing_db (TLS) → 1C Sync (TLS) |
| Lab → Excel (ручной) | PHI на USB/e-mail | Lab API (mTLS) |
| Excel на общем диске (SMB) | SMB без encryption | PostgreSQL (TLS) + Object Storage (HTTPS) |

## 4. Encryption in Use (дополнительно)

| Механизм | Описание | Инструмент |
|---|---|---|
| **Field masking** | PII/PHI не попадает в response без need | API Privacy Middleware |
| **Log sanitization** | Auto-strip PII/PHI from logs | Fluentd/Logstash filter + tag.masking.required |
| **Memory protection** | No swap for sensitive processes | Kubernetes: encrypted ephemeral storage |
| **Secure enclave** (future) | TEE для crypto operations | Optional: Intel SGX / AMD SEV |

## 5. Алгоритмы и стандарты

| Назначение | Алгоритм | Стандарт |
|---|---|---|
| Symmetric encryption | AES-256-GCM | NIST SP 800-38D |
| Asymmetric (TLS) | ECDHE + AES-256-GCM | TLS 1.3 (RFC 8446) |
| Hashing (passwords) | Argon2id / bcrypt | OWASP |
| Pseudonymization | HMAC-SHA-256 + salt | GDPR pseudonymization guidelines |
| Key derivation | HKDF | RFC 5869 |
| Digital signature | ГОСТ / RSA-2048+ (ЭЦП для договоров) | 63-ФЗ |

## 6. Roadmap внедрения шифрования

| Этап | Scope | Deliverables |
|---|---|---|
| **MVP (~2 мес.)** | PII/PHI in PostgreSQL, TLS external, Vault basic | TDE, TLS 1.3 on Gateway, column encryption for PHI |
| **Phase 2 (~6 мес.)** | mTLS internal, Object Storage, backup encryption | Service mesh, pgBackRest, Lab API mTLS |
| **Phase 3 (~12 мес.)** | Kafka TLS, Data Lake encryption, HSM (optional) | Full pipeline encryption, key rotation automation |

## 7. Метрики compliance

| Метрика | Target |
|---|---|
| % C2/C3 data encrypted at-rest | 100% |
| % API endpoints on TLS 1.3 | 100% |
| % internal service comms on mTLS | 100% (Phase 2) |
| Key rotation compliance | 100% within policy |
| Backup encryption coverage | 100% |
| Unencrypted legacy flows (OLE/SMB) | 0 (after migration) |
