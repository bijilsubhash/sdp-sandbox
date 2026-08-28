# Self-contained Spark Declarative Pipelines (SDP) sandbox.
# Java 21 + Python 3.11 + PySpark 4.2 with the pipelines extra.
FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-21-jre-headless procps \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-arm64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# pandas<3 keeps PySpark 4.2 quiet (it warns on pandas>=3).
RUN pip install --no-cache-dir "pyspark[pipelines]==4.2.0" "pandas<3"

# Boot Spark with a Derby-backed metastore so tables persist and resolve by
# name across sessions. It must be set here (server boot), not in the pipeline
# spec's `configuration` block, which the Connect runner rejects as a static
# config change at runtime.
ENV SPARK_CONF_DIR=/pipeline/conf

WORKDIR /pipeline
COPY conf ./conf
COPY spark-pipeline.yml ./
COPY transformations ./transformations
COPY data ./data
COPY run.sh show_results.py ./

CMD ["bash", "run.sh"]
