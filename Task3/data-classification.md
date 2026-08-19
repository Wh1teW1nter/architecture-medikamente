# Классификация данных

## 1. Классификация по чувствительности

| Класс | Код | Описание | Примеры | Регulatory |
|---|---|---|---|---|
| **Public** | C0 | Общедоступные | Расписание врачей (без ФИО), прайс-лист | — |
| **Internal** | C1 | Внутренние, не PII | Статистика без идентификаторов, справочники | — |
| **Confidential** | C2 | Персональные данные | ФИО, телефон, e-mail, адрес, дата рождения | 152-ФЗ |
| **Restricted** | C3 | Медицинские + финансовые + юридические | PHI, диагнозы, анализы, платежи, договоры, сканы | 152-ФЗ, 323-ФЗ, PCI DSS |

## 2. Классификация по состоянию данных

| Состояние | Описание | Где в системе | Основная угроза |
|---|---|---|---|
| **At Rest** | Данные в хранилище, не передаются | PostgreSQL, Object Storage, Data Lake, Backup, 1C DB | Кража дисков, insider, некорректный backup |
| **In Transit** | Данные передаются между узлами | API, Kafka CDC, sync 1C, Lab API, Payment API, e-mail | MITM, перехват, downgrade TLS |
| **In Use** | Данные обрабатываются в памяти | JVM heap, Python process, BI query | Memory dump, логирование PII, side-channel |
| **In Archive** | Долгосрочное хранение | Backup tapes, cold storage | Потеря/кража носителей |
| **In Disposal** | Удаление / обезличивание | Retention jobs, erasure pipeline | Неполное удаление |

## 3. Классификация по типу (domain)

| Тип | Тег | Класс | At Rest | In Transit | In Use |
|---|---|---|---|---|---|
| PII | tag.type.pii | C2 | ✅ AES-256 | ✅ TLS 1.3 | ✅ RBAC + masking |
| PHI | tag.type.phi | C3 | ✅ AES-256 + column-level | ✅ mTLS | ✅ ABAC |
| Financial | tag.type.financial | C3 | ✅ AES-256 | ✅ TLS 1.3 + tokenization | ✅ SoD + audit |
| Legal | tag.type.legal | C3 | ✅ AES-256 | ✅ TLS 1.3 | ✅ audit |
| Credentials | tag.type.credentials | C3 | ✅ hash (bcrypt/argon2) | ✅ TLS 1.3 | ✅ MFA |
| Operational | tag.type.operational | C1 | ⚠️ disk encryption | ✅ TLS 1.3 | RBAC |

## 4. Профиль риска

| Уровень риска | Критерии | Классы | Приоритет защиты |
|---|---|---|---|
| **Critical** | PHI, финансы (PCI), массовый объём PII | C3 | P0 — немедленно |
| **High** | PII, юридические документы, credentials | C2–C3 | P1 — MVP |
| **Medium** | Метаданные с PII, e-mail, журналы | C2 | P1 — MVP |
| **Low** | Internal operational | C1 | P2 — Phase 2 |
| **Minimal** | Public | C0 | Стандартный hardening |

### Матрица риска (Likelihood × Impact)

```
Impact →        Low      Medium     High       Critical
Likelihood ↓
High            C1       C2 PII     C3 PHI     C3+PCI
Medium          C0       C2         C3         C3 PHI bulk
Low             C0       C1         C2         C3
```

## 5. Классификация по месту хранения (To-Be)

| Хранилище | Классы данных | Состояние | Шифрование at-rest |
|---|---|---|---|
| patients_db (PostgreSQL) | C2 PII | At Rest | TDE + column-level (Vault keys) |
| medical_records_db | C3 PHI | At Rest | TDE + column-level |
| billing_db | C3 Financial | At Rest | TDE |
| lab_db | C3 PHI | At Rest | TDE + column-level |
| Object Storage (scans) | C3 PII/PHI | At Rest | SSE-AES-256 (server-side) |
| Data Lake — Raw Zone | C2–C3 | At Rest | SSE-AES-256, access restricted |
| Data Lake — Analytics Zone | C1 (anonymized) | At Rest | SSE-AES-256 |
| Elasticsearch (audit) | C2 metadata | At Rest | Index encryption |
| Backup storage | C2–C3 | At Archive | AES-256 (pgBackRest) |
| Kafka (CDC) | C2–C3 | In Transit | TLS + at-rest log encryption |
| 1C DB (legacy sync) | C3 Financial | At Rest | Disk encryption + TLS sync |

## 6. Классификация потоков (In Transit)

| Поток | Данные | Класс | Протокол To-Be | As-Is (проблема) |
|---|---|---|---|---|
| Patient → Portal | PII, scheduling | C2 | HTTPS TLS 1.3 | — (нет портала) |
| Portal → API Gateway → Services | PII, PHI | C2–C3 | TLS 1.3 + JWT | — |
| Service → PostgreSQL | PII, PHI | C2–C3 | TLS (SSL mode=require) | — |
| Service → Lab API | PHI | C3 | mTLS + field masking | Ручной перенос |
| Service → Payment Provider | Financial (token) | C3 | TLS 1.3 PCI DSS | OLE/TCP без TLS |
| Service → 1C Sync | Financial | C3 | TLS adapter | OLE |
| CDC → Kafka → Pipeline | PII, PHI | C2–C3 | TLS 1.3 | — |
| Notification → SMS/Push | PII ref (token) | C2 | TLS + tokenized | — |
| Staff → Exchange | PII/PHI | C2–C3 | TLS + DLP | Без DLP |
| Backup → Storage | C2–C3 | At Archive | Encrypted transfer | Не подтверждено |

## 7. Обоснование необходимости защиты по классам

| Класс | Необходимость защиты |
|---|---|
| **C3 Restricted (PHI)** | Медицинская тайна (ст. 13 323-ФЗ). Утечка → репутационный и финансовый ущерб, штрафы, потеря лицензии. PHI наиболее чувствителен для пациентов. |
| **C3 Restricted (Financial)** | PCI DSS для платёжных данных. Утечка → мошенничество, штрафы, блокировка эквайринга. |
| **C2 Confidential (PII)** | 152-ФЗ ст. 19 — обязанность оператора защищать ПДн. Утечка → штрафы до 18 млн ₽ (с 2025), иски пациентов, СМИ. |
| **C3 Legal** | Юридическая сила документов, согласия. Потеря/подмена → невозможность доказать законность обработки. |
| **C3 Credentials** | Компрометация → доступ ко всем C2/C3 данным. MFA и hashing обязательны. |
| **C1 Internal** | Риск ниже, но при компрометации может содержать агрегаты, позволяющие re-identification. |
| **C0 Public** | Минимальная защита; integrity checks достаточно. |

## 8. Data Minimization по классам

| Класс | Minimization rule |
|---|---|
| C3 PHI | Хранить только необходимое для лечения; расширенная анкета — отдельный consent |
| C2 PII | Не дублировать между Excel/1C; единый patients_db |
| C3 Financial | Не хранить PAN; только token от payment provider |
| Analytics | C2/C3 → обязательное обезличивание перед Analytics Zone |
