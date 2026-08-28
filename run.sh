#!/usr/bin/env bash
set -euo pipefail

echo "==================================================================="
echo " Spark Declarative Pipelines - local sandbox"
echo "==================================================================="
echo
echo "==> Pipeline spec (spark-pipeline.yml):"
sed 's/^/    /' spark-pipeline.yml
echo
echo "==> Input files in data/raw_sales:"
ls -1 data/raw_sales | sed 's/^/    /'
echo
echo "==> Running: spark-pipelines run --spec spark-pipeline.yml"
echo "-------------------------------------------------------------------"
spark-pipelines run --spec spark-pipeline.yml
echo "-------------------------------------------------------------------"
echo
echo "==> Pipeline finished. Querying the resulting tables:"
python3 show_results.py
