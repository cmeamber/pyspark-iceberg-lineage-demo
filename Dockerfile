FROM apache/spark-py:v3.4.0

USER root

# Install dependencies for downloading jars
RUN apt-get update && apt-get install -y curl

# Set version variables
ARG ICEBERG_VERSION=1.4.2
ARG OPENLINEAGE_VERSION=1.42.1

# Download Iceberg Spark runtime jar
RUN curl -L https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-3.4_2.12/1.4.2/iceberg-spark-runtime-3.4_2.12-1.4.2.jar \
    -o /opt/spark/jars/iceberg-spark-runtime.jar

# Download OpenLineage Spark agent jar
RUN curl -L https://repo1.maven.org/maven2/io/openlineage/openlineage-spark_2.12/${OPENLINEAGE_VERSION}/openlineage-spark_2.12-${OPENLINEAGE_VERSION}.jar \
    -o /opt/spark/jars/openlineage-spark-agent.jar

# Install pandas for some PySpark operations if needed
RUN pip install pandas

# Ensure spark user exists (it should be in the base image, but adding this for safety)
RUN id -u spark >/dev/null 2>&1 || useradd -m -s /bin/bash spark

WORKDIR /app
COPY pipeline.py .
RUN chown -R spark:spark /app

USER spark
