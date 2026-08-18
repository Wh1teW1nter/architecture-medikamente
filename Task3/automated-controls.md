# Автоматизированный контроль данных

## 1. Обзор

Автоматизированный контроль обеспечивает **непрерывную проверку** того, что данные C2/C3 зашифрованы, доступ авторизован, а нарушения обнаружены до или сразу после инцидента.

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  CI/CD Gate  │    │  Runtime     │    │  Monitoring  │    │  Response    │
│  (pre-deploy)│    │  (in-flight) │    │  (detect)    │    │  (correct)   │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │                   │
  Tag validator       OPA policy check      SIEM alerts         Auto-revoke
  TLS config check    Vault key inject      Anomaly detect      Key rotation
  Schema audit        mTLS enforce          DLP quarantine      Incident playbook
```

## 2. Контроль на этапе разработки (Shift-Left)

| Средство | Что контролирует | Когда | Действие при нарушении |
|---|---|---|---|
| **CI/CD Tag Validator** | Новые поля без tag.sensitivity | Pull Request / build | ❌ Build fail |
| **SAST (Semgrep/Bandit)** | Hardcoded secrets, SQL injection | Pull Request | ❌ Block merge |
| **Schema Linter** | PII/PHI fields without encryption flag | Schema change | ❌ Block merge |
| **OpenAPI Linter** | API response exposes restricted fields | API spec change | ⚠️ Warning / block |
| **Terraform/Helm Policy** | Resources without encryption config | Infrastructure PR | ❌ Block deploy |
| **Container Scanner (Trivy)** | Vulnerable base images | Image build | ❌ Block deploy |

### Пример: CI/CD Tag Validator

```yaml
# .github/workflows/tag-validator.yml
- name: Validate data tags
  run: |
    python scripts/validate_tags.py --schema schemas/
    # Fail if any field missing tag.sensitivity.*
    # Fail if tag.type.phi without tag.encryption.required
```

## 3. Контроль at runtime

| Средство | Что контролирует | Как |
|---|---|---|
| **OPA (Policy Engine)** | Access to tagged data | Every API request: check role + tags + consent |
| **API Gateway (Kong)** | TLS version, auth, rate limit | Reject TLS < 1.3; reject unauthenticated |
| **Vault Agent** | Key injection, no static keys | Dynamic secrets; revoke on compromise |
| **PostgreSQL RLS** | Row-level tenant isolation | patient_id scope for patient portal |
| **Service Mesh (Istio)** | mTLS between services | Enforce STRICT mTLS mode |
| **Kafka ACL + TLS** | Topic access, encrypted transport | SASL + TLS on all brokers |

## 4. Контроль хранения (at-rest monitoring)

| Средство | Что контролирует | Как |
|---|---|---|
| **Vault Audit Device** | Key access, rotation events | Log every key operation |
| **PostgreSQL pg_audit** | DDL, sensitive table access | Log SELECT/UPDATE on PHI tables |
| **Object Storage access logs** | File download/upload | Alert on bulk download |
| **Backup verification job** | Backup encrypted and restorable | Monthly automated restore test |
| **Disk encryption checker** | LUKS/BitLocker status | Ansible/K8s daemonset check |

## 5. Контроль передачи (in-transit monitoring)

| Средство | Что контролирует | Как |
|---|---|---|
| **SSL Labs / testssl.sh** | TLS config on endpoints | Weekly scan; alert on TLS < 1.3 |
| **Service Mesh telemetry** | mTLS coverage | Grafana: % mTLS connections |
| **Network IDS (Suricata)** | Unencrypted PHI on wire | Rule: detect PHI patterns on non-TLS ports |
| **API Gateway logs** | Protocol downgrade attempts | Alert on TLS 1.0/1.1 connections |

## 6. DLP и контроль утечек

| Средство | Канал | Действие |
|---|---|---|
| **Microsoft Purview DLP** | Exchange e-mail | Quarantine/block e-mail with PII/PHI |
| **DLP on API Gateway** | API responses | Block response if untagged restricted fields |
| **Log sanitizer (Fluentd)** | Application logs | Strip PII/PHI before indexing |
| **Export control (OPA)** | Bulk data export | Block export > N records without DPO approval |

## 7. SIEM и алертинг

| Правило | Условие | Severity | Действие |
|---|---|---|---|
| **Bulk PHI access** | > 50 PHI records in 5 min by one user | Critical | Alert + auto-suspend session |
| **After-hours access** | PHI access outside 08:00–20:00 | High | Alert to security |
| **Failed decryption** | Vault key access denied | High | Alert + investigate |
| **TLS downgrade** | TLS < 1.3 detected | Medium | Alert + block |
| **Unencrypted backup** | Backup job without encryption flag | Critical | Block backup + alert |
| **New untagged field** | Schema change in prod without tags | High | Alert to DPO |
| **Cross-tenant access** | patient_id mismatch in query | Critical | Block + alert |
| **Key rotation overdue** | Key age > 90 days | Medium | Alert to Vault admin |

### Стек мониторинга

```
Audit logs / Vault / Gateway / pg_audit
              │
              ▼
        Elasticsearch
              │
              ▼
     Victoria Metrics + Grafana (dashboards)
              │
              ▼
        Alertmanager → Slack/PagerDuty → Incident Response
```

## 8. Compliance reporting (автоматический)

| Отчёт | Частота | Содержание |
|---|---|---|
| Encryption coverage | Weekly | % C2/C3 encrypted at-rest and in-transit |
| Access audit summary | Monthly | Who accessed PHI, anomalies |
| Key rotation status | Monthly | Keys within policy |
| DLP incidents | Monthly | Blocked e-mail/export attempts |
| Backup verification | Monthly | Restore test results |
| Tag compliance | Per release | % fields with required tags |

## 9. Data Subject Rights — automated erasure

```
Patient request (Portal / DPO)
        │
        ▼
Data Subject Rights Service
        │
        ├── Verify identity (Keycloak)
        ├── Check legal basis (Consent Service)
        ├── Erasure job:
        │     ├── PostgreSQL: DELETE + VACUUM
        │     ├── Object Storage: delete objects
        │     ├── Elasticsearch: purge audit (retain anonymized)
        │     ├── Backup: mark for exclusion
        │     └── Analytics: already anonymized — no action
        └── Audit: log erasure with timestamp
```

## 10. RACI автоматизированного контроля

| Control | Owner | Automated? |
|---|---|---|
| Tag validation in CI/CD | Dev Team | ✅ |
| OPA runtime policies | Security / Architect | ✅ |
| TLS/mTLS enforcement | Platform (K8s admin) | ✅ |
| SIEM rules | Security | ✅ (rules), manual (tuning) |
| DLP policies | DPO + Security | ✅ |
| Backup verification | Platform | ✅ |
| Key rotation | Vault admin | ✅ (Vault auto-rotate) |
| Compliance reports | DPO | ✅ (generated), manual (review) |
