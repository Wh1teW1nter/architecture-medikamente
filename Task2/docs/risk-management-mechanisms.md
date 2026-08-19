# Механизмы управления рисками конфиденциальности

Механизмы проектируются **до реализации** — на этапе архитектурного design, чтобы риски были закрыты до написания production-кода.

## 1. Матрица рисков и механизмов

| ID | Риск | Вероятность | Impact | Механизм (To-Be) | Блок C4 | Этап |
|---|---|---|---|---|---|---|
| R1 | Утечка PHI через общий доступ | Высокая | Критический | ABAC + RLS + encryption | Security + Data Domain | MVP |
| R2 | Пациент видит чужие данные | Средняя | Критический | Tenant isolation (patient_id scope) | Business + OPA | MVP |
| R3 | Утечка через API партнёра | Средняя | Высокий | Tag inheritance + field-level ACL | Integration Layer | Phase 2 |
| R4 | Отсутствие consent | Высокая | Высокий | Consent Management Service | Privacy Governance | MVP |
| R5 | PII в логах | Высокая | Средний | Auto-masking (tag.masking.required) | Security (Audit) | MVP |
| R6 | Несанкционированный доступ сотрудника | Средняя | Высокий | MFA + audit + SIEM anomaly | Security Layer | Phase 2 |
| R7 | Утечка через e-mail | Средняя | Высокий | DLP Gateway | Security Layer | Phase 2 |
| R8 | BI на идентифицируемых данных | Высокая | Высокий | Anonymization Pipeline (mandatory gate) | Analytics Layer | Phase 3 |
| R9 | Невозможность удалить данные | Средняя | Высокий | Data Subject Rights Service | Privacy Governance | Phase 2 |
| R10 | Новая интеграция без privacy review | Высокая | Средний | CI/CD Tag Validator + API contract template | Integration + Governance | Phase 2 |
| R11 | Компрометация ключей | Низкая | Критический | Vault rotation + HSM | Security (Vault) | MVP |
| R12 | Insiders (ресепшен → PHI) | Средняя | Высокий | Domain separation + ABAC | Privacy Governance | MVP |

## 2. Механизмы по категориям

### 2.1. Preventive (предотвращение)

| Механизм | Описание | Инструмент |
|---|---|---|
| **Default Deny** | Запрос без явной политики — отклонён | OPA |
| **Data Minimization Gate** | API не возвращает поля без business need | API Privacy Middleware |
| **Schema Tag Enforcement** | Новое поле без tag.sensitivity — build fail | CI/CD Tag Validator |
| **Consent Gate** | Обработка PII без consent_id — блок | Consent Management |
| **Analytics Gate** | Данные без tag.anonymize — не попадают в ClickHouse | Anonymization Pipeline |

### 2.2. Detective (обнаружение)

| Механизм | Описание | Инструмент |
|---|---|---|
| **Audit Trail** | Каждый read/write tagged data — в log | Audit Service → Elasticsearch |
| **Anomaly Detection** | Массовый export PHI → alert | SIEM / UEBA rules |
| **Lineage Tracking** | Откуда данные попали в analytics | OpenMetadata |
| **DLP Scan** | PII/PHI в исходящей почте → quarantine | DLP Gateway |

### 2.3. Corrective (реагирование)

| Механизм | Описание | Инструмент |
|---|---|---|
| **Incident Response Playbook** | Алерт → изоляция → расследование | SIEM + runbooks |
| **Key Rotation** | Компрометация → rotate in Vault | Vault |
| **Access Revocation** | Инцидент → disable in Keycloak | IAM |
| **Data Subject Notification** | Утечка → уведомление по 152-ФЗ | Data Subject Rights Service |

## 3. Privacy Impact Assessment (PIA) — шаблон для доменов

Для каждого data domain до MVP заполняется PIA:

```markdown
## PIA: {domain_name}
- Data categories: [PII / PHI / Financial]
- Legal basis: [consent / contract / legal obligation]
- Retention period: {tag.retention.*}
- Access roles: [list]
- Cross-border transfer: No (152-ФЗ ст. 18)
- Risks: [from matrix R1-R12]
- Mitigations: [mapped mechanisms]
- Residual risk: [Low/Medium/High]
- DPO approval: [pending]
```

## 4. Threat Modeling (STRIDE) — пример для Medical Records Service

| Threat | STRIDE | Mitigation |
|---|---|---|
| Spoofing | S | Keycloak JWT + MFA |
| Tampering | T | Audit log + DB integrity checks |
| Repudiation | R | Immutable audit in Elasticsearch |
| Information Disclosure | I | ABAC + encryption + masking |
| Denial of Service | D | API Gateway rate limiting |
| Elevation of Privilege | E | OPA deny-by-default, least privilege |

## 5. Governance process (до и после реализации)

```
Design → PIA → Policy-as-Code (OPA) → Schema Tags → CI/CD Gate → Deploy → Monitor (SIEM)
   ↑                                                                              │
   └──────────────────── Feedback from incidents / audits ──────────────────────┘
```

## 6. RACI для privacy risk management

| Activity | CTO / Architect | DPO | Dev Team | Security | BA |
|---|---|---|---|---|---|
| PIA per domain | A | R | C | C | I |
| OPA policies | A | C | R | R | I |
| Tag taxonomy | R | A | C | C | I |
| CI/CD validator | A | I | R | R | I |
| Incident response | A | R | C | R | I |
| Analytics anonymization rules | C | A | R | C | R |

R = Responsible, A = Accountable, C = Consulted, I = Informed
