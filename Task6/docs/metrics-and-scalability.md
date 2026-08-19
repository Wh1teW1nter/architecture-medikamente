# Метрики эффективности классификации и масштабирование

## 1. Метрики классификации данных

### 1.1. Quality metrics (качество классификации)

| Метрика | Формула / Описание | Target | Как помогает оптимизации |
|---|---|---|---|
| **Classification Coverage** | % columns with assigned tag.sensitivity / total columns | 100% | Выявляет gaps в rule set; добавить rules |
| **Auto-classification Rate** | % columns classified automatically (no manual) / total | > 95% | Низкий → улучшить ML model, добавить rules |
| **Confidence Score (avg)** | Mean confidence across all classifications | > 0.90 | Низкий → retrain ML; expand training data |
| **Quarantine Rate** | % batches quarantined / total batches | < 2% | Высокий → schema issues or weak classifier |
| **False Positive Rate** | Manual overrides: over-classified / total reviewed | < 5% | Высокий → relax rules; tune thresholds |
| **False Negative Rate** | Discovered unclassified C2/C3 in audit / total C2/C3 | < 1% | **Critical** → add rules; increase ML sensitivity |
| **Manual Review Backlog** | Count of items in Quarantine > 24h | 0 | Backlog → hire DPO time; improve auto-rate |
| **Schema Drift Detection Time** | Time from schema change to detection | < 1 batch cycle | Slow → improve Schema Discovery frequency |

### 1.2. Operational metrics (производительность pipeline)

| Метрика | Target | Оптимизация |
|---|---|---|
| **Batch Processing Latency** | p95 < 30 min for 1 GB | Scale Spark workers; partition tuning |
| **Classification Throughput** | > 100 MB/min per worker | Add workers; optimize rules order |
| **Pipeline Success Rate** | > 99.5% | Alert on failure; retry logic |
| **End-to-end Latency** (Landing → Analytics) | < 4 hours (SLA) | Parallel stages; pre-warm Spark |
| **Queue Depth** | < 10 pending batches | Scale horizontally |

### 1.3. Compliance metrics

| Метрика | Target | Оптимизация |
|---|---|---|
| **C3 in Analytics Zone** | 0 columns | OPA block; audit weekly |
| **Untagged data in Trusted** | 0 files | Gate: no load without tags |
| **Encryption Coverage** | 100% C2/C3 at-rest | Vault key audit |
| **Lineage Coverage** | 100% datasets in OpenMetadata | Automate registration step |
| **k-anonymity Violations** | 0 loads | Block at Anonymizer gate |
| **DPO Review SLA** | 100% within 48h | Alert on backlog |

### 1.4. Dashboard (Grafana)

```
┌─────────────────────────────────────────────────────────┐
│  Classification Engine Dashboard                         │
├──────────────────┬──────────────────┬───────────────────┤
│ Coverage: 98.2%  │ Quarantine: 1.1% │ Avg Confidence:   │
│                  │                  │ 0.93              │
├──────────────────┴──────────────────┴───────────────────┤
│ [Chart] Classification rate over time                    │
│ [Chart] Quarantine rate by source system                 │
│ [Chart] Schema drift events per week                     │
│ [Chart] Processing latency p50/p95/p99                   │
│ [Alert] False negative detected: 0 (target: 0)          │
└─────────────────────────────────────────────────────────┘
```

### 1.5. Как метрики помогают оптимизации (feedback loop)

```
Metrics Collection (Victoria Metrics)
         │
         ▼
   Anomaly Detection
         │
    ┌────┴────┐
    ▼         ▼
 Low conf.  High quarantine
    │         │
    ▼         ▼
 Retrain ML  Fix schema
 Add rules   discovery
    │         │
    └────┬────┘
         ▼
  Update Classifier v(N+1)
         │
         ▼
  A/B test new rules (shadow mode)
         │
         ▼
  Deploy if metrics improve
```

| Metric signal | Optimization action |
|---|---|
| Confidence ↓ on new source | Add source-specific rules |
| Quarantine ↑ after schema change | Improve Schema Discovery; fuzzy rename |
| False negative in audit | Emergency rule add; ML retrain |
| Latency p95 ↑ | Scale Spark; optimize partition size |
| Manual review backlog ↑ | Lower confidence threshold cautiously OR add rules |
| C3 detected in Analytics | **Incident** — OPA policy fix; audit access |

## 2. Масштабирование системы

### 2.1. Scaling dimensions

| Dimension | As-Is challenge | To-Be approach |
|---|---|---|
| **Data volume (5×)** | Excel/manual | Spark horizontal scale; partition by date/source |
| **Number of sources** | 5+ systems | Plugin classifier rules per source; Schema Registry per source |
| **Schema complexity** | Unstructured | Schema Registry versioning; incremental classification |
| **Users (BA, ML)** | 1 BA | ClickHouse cluster; read replicas; query queue |
| **Branches (филиалы)** | 1 office | tenant_id partitioning; per-tenant classification rules |
| **Classification rules** | Manual | Rule engine hot-reload; ML model versioning |

### 2.2. Horizontal scaling architecture

```
                    ┌─────────────────┐
                    │  Airflow Scheduler│
                    └────────┬────────┘
                             │ trigger
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ Spark    │  │ Spark    │  │ Spark    │
        │ Worker 1 │  │ Worker 2 │  │ Worker N │  ← HPA on CPU/memory
        └──────────┘  └──────────┘  └──────────┘
              │              │              │
              └──────────────┼──────────────┘
                             ▼
                    ┌─────────────────┐
                    │  MinIO (S3)     │  ← distributed storage
                    │  Data Lake      │
                    └─────────────────┘
```

### 2.3. Scaling strategies by component

| Component | Scale strategy | Trigger (HPA) |
|---|---|---|
| **Spark Workers** | Horizontal Pod Autoscaler (K8s) | Queue depth > 5 batches |
| **Auto-Classifier (ML)** | Multiple replicas behind load balancer | Request latency p95 > 1s |
| **Schema Discovery** | Lightweight; 2 replicas for HA | — |
| **OPA** | Sidecar per service; cache policies | — |
| **MinIO** | Distributed mode (4+ nodes) | Storage > 70% |
| **ClickHouse** | Sharding by tenant_id / date | Query queue > 10 |
| **OpenMetadata** | Single + read replica | API latency |
| **Kafka (CDC input)** | Partition by source system | Consumer lag > 1000 |

### 2.4. Data partitioning strategy

| Partition key | Rationale |
|---|---|
| `source_system` | Isolate CRM vs Billing vs Lab pipelines |
| `tenant_id` (branch) | Multi-tenancy for филиалы |
| `ingestion_date` | Time-based retention; efficient pruning |
| `sensitivity_class` | Physical separation C3 → Restricted Vault path |

### 2.5. Growth roadmap

| Stage | Volume | Users | Infrastructure |
|---|---|---|---|
| **MVP** | < 100 GB | 1 BA, 1 DE | 2 Spark workers; single MinIO; ClickHouse 1 node |
| **Growth** | 100 GB – 1 TB | 3 BA, 2 ML | 4 Spark workers HPA; MinIO distributed; ClickHouse 3 nodes |
| **Scale (5×)** | 1–5 TB | 10+ users, 5 branches | 8+ Spark workers; MinIO erasure coding; ClickHouse sharded |
| **Enterprise** | 5+ TB | 50+ users | Dedicated classification cluster; ML GPU nodes; federated catalog |

### 2.6. Performance optimizations

| Optimization | Impact |
|---|---|
| **Incremental classification** | New columns only → 10× faster on schema v(N+1) |
| **Rule ordering** | High-confidence rules first → skip ML for 80% columns |
| **Column sampling** | Classify on 1000 rows sample → sufficient for type detection |
| **Parquet column pruning** | Read only new columns on schema drift |
| **Caching schema registry** | Reduce lookup latency |
| **Async DPO review** | Don't block pipeline for confidence 0.70–0.89 |
| **Pre-computed anonymization** | Materialized views in Analytics Zone |

### 2.7. Cost vs scale tradeoff

| Approach | Cost | Scale limit | When to use |
|---|---|---|---|
| Batch (Spark) | Low | 5 TB+ | Default for Medicamente |
| Streaming (Flink) | Medium | Real-time | Phase 3 if near-real-time BI needed |
| Manual classification | High (DPO time) | < 10 sources | Quarantine only |
| ML GPU inference | Medium | Complex unstructured | Phase 3 for PDF/OCR scans |

## 3. Расширение системы

### 3.1. New data source onboarding

```
1. Register source in OpenMetadata
2. Add source-specific classification rules (config, not code)
3. Run shadow classification (no load) on first batch
4. DPO review shadow results
5. Enable production pipeline
6. Monitor metrics for 2 weeks
```

### 3.2. New branch (филиал)

| Change | Action |
|---|---|
| New tenant_id | Partition rule; RLS policy |
| Same schema | Reuse existing classification rules |
| Local regulations | Optional region-specific tags |

### 3.3. New sensitivity class (regulatory change)

| Change | Action |
|---|---|
| New tag in taxonomy | Update Tag Assigner; OPA policies; re-classify Trusted Zone |

## 4. SLI/SLO для Classification Engine

| SLI | SLO |
|---|---|
| Classification coverage | 99.9% columns tagged within 4h of ingestion |
| Pipeline availability | 99.5% monthly uptime |
| Quarantine resolution | 95% reviewed within 48h |
| Zero C3 in Analytics | 100% (hard SLO — incident if violated) |
| Batch latency p95 | < 30 min per GB |
