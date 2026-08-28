# SDP sandbox

A tiny, self-contained [Spark Declarative Pipelines](https://spark.apache.org/docs/latest/declarative-pipelines-programming-guide.html)
(SDP) project you can run locally end to end. 

Everything runs in Docker (Java 21 + Python 3.11 + PySpark 4.2), so you don't
install Spark on your machine. The working directory is mounted into the
container, so checkpoints, the warehouse, and the metastore are written to your
local folder, not lost inside the container.

## Prerequisites

- Docker (Desktop running)
- [Task](https://taskfile.dev) (optional; every command below is just a `docker` command). Install with `brew install go-task`.

## Quickstart

```bash
task build     # build the image once (downloads PySpark 4.2)
task run       # run the pipeline, then print the resulting tables
```

`task run` executes `spark-pipelines run` and then queries the tables. You'll
see each flow move `QUEUED -> RUNNING -> COMPLETED`, then the row counts.

## Interactive (good for recording)

```bash
task shell     # drop into a shell in the container
```

Then, inside the container:

```bash
# validate the graph without running it
spark-pipelines dry-run --spec spark-pipeline.yml

# run the pipeline
spark-pipelines run --spec spark-pipeline.yml

# query the tables by name
python3 show_results.py
```

Or open a PySpark REPL and poke around directly:

```bash
task pyspark
```

```python
spark.sql("SHOW TABLES").show()
spark.table("weekly_sales").orderBy("week_start", "store_id").show()
```

## What it does

`transformations/sales.py` declares two datasets:

- **`raw_sales`** — a *streaming table* that ingests JSON files from
  `data/raw_sales/`. It uses `spark.readStream`, so it processes files
  incrementally and checkpoints its progress.
- **`weekly_sales`** — a *materialized view* that aggregates `raw_sales` by
  ISO week and store.

`spark-pipeline.yml` is the pipeline spec: it points at the transformation
files (`libraries`), sets the checkpoint location (`storage`), and nothing
else. The dependency `weekly_sales -> raw_sales` is inferred from the code, not
declared in config.

## See the streaming behaviour

SDP hardcodes the `AvailableNow` trigger: each run drains the data available
*now* and then stops. Add a new file and re-run to watch the streaming table
pick up only the new rows (the checkpoint remembers what it already read):

```bash
cat > data/raw_sales/week3.json <<'JSON'
{"date": "2026-01-19", "store_id": "S1", "amount": 500.00}
{"date": "2026-01-20", "store_id": "S2", "amount": 75.00}
JSON

task run        # raw_sales appends only week3; weekly_sales recomputes
```

To start over from scratch:

```bash
task clean      # removes checkpoints, warehouse, and metastore
```

## Where things land locally

After a run, these appear in this folder (all git-ignored):

- `storage/_checkpoints/...` — streaming-table checkpoints
- `spark-warehouse/...` — the materialized table files (parquet)
- `metastore_db/` — the Derby metastore that lets tables resolve by name

## Notes

- Declarative Pipelines is available in **Spark 4.2+**; installed here via
  `pip install "pyspark[pipelines]"`. The `spark-pipelines` CLI runs over Spark
  Connect.
- Tables persist across sessions via a local Hive/Derby metastore, enabled at
  server boot through `conf/spark-defaults.conf` (`SPARK_CONF_DIR`). It can't be
  set in the spec's `configuration` block — the Connect runner rejects changing
  static configs like `spark.sql.catalogImplementation` at runtime.
# sdp-sandbox
