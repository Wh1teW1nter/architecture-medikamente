# Реестр защиты данных

Основная таблица задания: **данные → обоснование необходимости защиты → инструменты защиты**.

## 1. Реестр по категориям данных

| Данные | Класс | Состояние | В чём необходимость защиты | Инструменты защиты |
|---|---|---|---|---|
| **ФИО пациента** | C2 PII | At Rest, In Transit, In Use | 152-ФЗ: идентификация субъекта ПДн; основа для re-identification при утечке PHI | PostgreSQL TDE + column encryption (Vault), TLS 1.3, RBAC (Keycloak), masking в логах (OPA), audit (Elasticsearch) |
| **Дата рождения** | C2 PII | At Rest, In Transit | Квази-идентификатор; в связке с ФИО — полная идентификация | Column encryption, TLS 1.3, ABAC, masking (год only в UI) |
| **Телефон, e-mail** | C2 PII | At Rest, In Transit | Контакт для связи; используется для фишинга, спама; 152-ФЗ | Column encryption, TLS 1.3, tokenization (Notification Service), masking (`+7***XX`) |
| **Адрес прописки** | C2 PII | At Rest, In Transit | Повышенный риск: физическая локализация; не всегда нужен для лечения | Column encryption, Data Minimization (отдельный consent), ABAC |
| **Место работы/учёбы** | C2 PII | At Rest, In Transit | Дополнительный идентификатор; не критичен для большинства услуг | Column encryption, Data Minimization, отдельный домен |
| **Хронические заболевания** | C3 PHI | At Rest, In Transit, In Use | Медицинская тайна (323-ФЗ); дискриминация, репутационный вред | PostgreSQL column encryption, mTLS, ABAC (лечащий врач), audit каждого доступа, tag.type.phi |
| **Диагнозы, назначения** | C3 PHI | At Rest, In Transit, In Use | Ядро мед. карты; наибольший ущерб при утечке | Column encryption, mTLS, ABAC, immutable audit log, versioning |
| **Результаты анализов** | C3 PHI | At Rest, In Transit | Лабораторные данные; передаются от внешней системы | Lab API (mTLS), field-level ACL, column encryption, tenant isolation (RLS) |
| **Сканы (паспорт, полис)** | C3 PII/PHI | At Rest | Документы с полным набором PII; file-level риск | Object Storage SSE-AES-256, file-level encryption, watermark, ABAC |
| **Клиентский договор** | C3 Legal | At Rest, In Transit | Юридическая сила; доказательство consent | Object Storage encryption, TLS 1.3, ЭЦП, versioning, audit |
| **Согласие на обработку ПДн** | C3 Legal | At Rest | 152-ФЗ ст. 9: без согласия обработка незаконна | Consent Management Service, encryption, timestamp, audit |
| **Суммы и история платежей** | C3 Financial | At Rest, In Transit | Финансовая тайна; fraud; 152-ФЗ (ПДн + финансы) | PostgreSQL TDE, Payment Gateway (PCI DSS), TLS 1.3, SoD, audit |
| **Данные банковских карт (PAN)** | C3 PCI | In Transit | PCI DSS: запрет хранения PAN в cleartext | Tokenization (Payment Provider), TLS 1.3, **не хранить PAN** |
| **Журнал записи на приём** | C2+C3 | At Rest, In Transit | Содержит PII + контекст PHI; смешение доменов — риск | Domain separation (scheduling_db), encryption, RBAC, PII→token в журнале |
| **Кадровые данные сотрудников** | C2 PII | At Rest, In Transit | 152-ФЗ; зарплата — чувствительная информация | hr_db encryption, RBAC (HR only), TLS, masking |
| **Учётные данные (пароли)** | C3 Credentials | At Rest | Компрометация → доступ ко всем данным | bcrypt/argon2 hash, Keycloak, MFA, rotation policy |
| **JWT / session tokens** | C3 Credentials | In Transit, In Use | Hijacking → impersonation | TLS 1.3, short TTL, HttpOnly/Secure cookies, Keycloak |
| **E-mail переписка (PII/PHI)** | C2–C3 | In Transit, At Rest | Неконтролируемый канал утечки | Exchange TLS, DLP (Microsoft Purview), encryption at-rest |
| **Audit logs (метаданные доступа)** | C2 | At Rest | Содержат user_id, resource_id; tampering → невозможность расследования | Elasticsearch index encryption, immutable storage, SIEM |
| **Backup (БД, файлы)** | C2–C3 | At Archive | Копия всех данных; часто забывают защитить | pgBackRest AES-256, encrypted offsite storage, Vault keys, access restricted |
| **CDC / Kafka events** | C2–C3 | In Transit, At Rest | Реплика operational data; широкий доступ в pipeline | Kafka TLS 1.3, SASL, at-rest log encryption, ACL |
| **Data Lake — Raw/Trusted Zone** | C2–C3 | At Rest | Staging PHI/PII перед anonymization | SSE-AES-256, network isolation, RBAC (Data Engineer only) |
| **Data Lake — Analytics Zone** | C1 | At Rest | Обезличенные; риск re-identification при малом k | k-anonymity gate, SSE-AES-256, no join to operational DB |
| **1C sync (финансы, ТМЦ)** | C3 Financial | In Transit | Legacy OLE без шифрования (As-Is) | TLS Sync Adapter, payload minimization (no PHI), audit |
| **Метаданные OpenMetadata** | C2 | At Rest | Содержат schema, tags, lineage — карта всех данных | Encryption at-rest, RBAC, audit |

## 2. Сводка по состоянию данных

| Состояние | Данные (классы) | Обоснование | Инструменты |
|---|---|---|---|
| **At Rest** | C2 PII, C3 PHI/Financial/Legal | Основной объём утечек — компрометация хранилища (insider, theft, backup) | PostgreSQL TDE, column encryption (Vault), Object Storage SSE-AES-256, pgBackRest |
| **In Transit** | C2–C3 все | MITM, перехват API, OLE (As-Is) | TLS 1.3, mTLS (Lab/Partner), API Gateway, Kafka TLS |
| **In Use** | C2–C3 в памяти | Logging PII, memory dump, excessive permissions | OPA masking, structured logging, ABAC, no PII in logs |
| **At Archive** | Backup C2–C3 | Backup = полная копия; часто слабее защищён | Encrypted backup, offsite, key rotation |
| **In Disposal** | C2–C3 по retention | Неполное удаление → 152-ФЗ ст. 21 | Retention Service, secure erase, erasure audit |

## 3. Приоритеты внедрения

| Приоритет | Данные | Инструменты (MVP) |
|---|---|---|
| **P0** | PHI (диагнозы, анализы, мед. карты) | PostgreSQL encryption, mTLS, ABAC, audit |
| **P0** | PAN / платежи | Payment Gateway, tokenization, no PAN storage |
| **P1** | PII (ФИО, контакты) | TDE, TLS 1.3, Keycloak RBAC, masking |
| **P1** | Backup | pgBackRest encrypted |
| **P2** | Analytics pipeline | Anonymization gate, Kafka TLS |
| **P2** | E-mail DLP | Microsoft Purview |

## 4. Соответствие регуляторным требованиям

| Требование | Данные | Инструмент |
|---|---|---|
| 152-ФЗ ст. 19 (меры защиты ПДн) | C2 PII | Encryption + RBAC + audit + DLP |
| 323-ФЗ ст. 13 (мед. тайна) | C3 PHI | ABAC + encryption + audit |
| PCI DSS (карты) | C3 PAN | Tokenization, TLS, no storage |
| 152-ФЗ ст. 18 (локализация) | C2–C3 | On-prem / RF cloud, no cross-border |
| 152-ФЗ ст. 14, 21 (права субъекта) | C2–C3 | Data Subject Rights Service + erasure |
