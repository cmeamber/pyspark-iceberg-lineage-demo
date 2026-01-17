# PySpark Iceberg & OpenLineage Demo

This project demonstrates a modern data engineering stack using **Apache Iceberg** for table management and **OpenLineage** with **Marquez** for data lineage and metadata tracking.

## 🚀 Overview

This demo showcases:
- **PySpark + Iceberg Integration**: Using Iceberg as a local catalog (Hadoop-based).
- **Advanced Iceberg Features**: Demonstrating **Schema Evolution** (adding columns) and **ACID Updates** (using `MERGE INTO`).
- **Data Lineage**: Capturing granular lineage events automatically via the OpenLineage Spark Agent.
- **Lineage Visualization**: Visualizing jobs, datasets, and their relationships in the Marquez UI.

## 🛠️ Tech Stack

- **Spark 3.4.0** (PySpark)
- **Apache Iceberg 1.4.2**
- **OpenLineage 1.42.1**
- **Marquez** (Metadata Repository & UI)
- **Docker & Docker Compose**

## 🏁 Quick Start

### 1. Prerequisite
Ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

### 2. Launch the Stack
Clone this repository and run:
```bash
docker compose up -d
```
This will start:
- `marquez-db`: PostgreSQL backend for metadata.
- `marquez`: The metadata API.
- `marquez-web`: The Marquez UI.
- `spark-iceberg`: A pre-configured Spark environment.

### 3. Run the Pipeline
Execute the sample PySpark job:
```bash
docker exec pyspark-iceberg-demo-spark-iceberg-1 /opt/spark/bin/spark-submit \
  --driver-class-path /opt/spark/jars/openlineage-spark-agent.jar:/opt/spark/jars/iceberg-spark-runtime.jar \
  --jars /opt/spark/jars/iceberg-spark-runtime.jar,/opt/spark/jars/openlineage-spark-agent.jar \
  /app/pipeline.py
```

### 4. Browse the Catalog (Amoro UI)
Open your browser to [http://localhost:1630](http://localhost:1630) (Login: `admin`/`admin`) to see a visual "Glue-like" console.

#### UI Setup (First Time Only)
To see your Spark data, you must configure the Optimizer and Catalog in the UI:

1.  **Create Optimizer**: 
    - Go to **Optimizing** -> **Optimizers** -> **Create Optimizer**.
    - **Container**: `local`.
    - **Properties**: Add `memory`: `1024` and `parallelism`: `1`.
2.  **Create Catalog**:
    - Go to **Catalogs** -> **+** (Add Catalog).
    - **Name**: `spark_catalog` (or any name except "Internal").
    - **Type**: `Iceberg`, **Metastore**: `Custom`.
    - **Properties (Mandatory)**: 
      - `catalog-impl`: `org.apache.iceberg.hadoop.HadoopCatalog`
      - `warehouse`: `/app/warehouse`
3.  **Switch Catalog**: Use the **top dropdown** menu to switch from "Internal" to your new `spark_catalog`.

Once configured, you can:
- **Browse Tables**: View all your Iceberg tables and their schemas.
- **SQL Terminal**: Query your data directly from the browser.
- **History**: View every table snapshot and transaction visually.


## 📊 Exploring the Results

### Lineage Visualization
Visit [http://localhost:3000](http://localhost:3000) to see the Marquez UI.

> [!TIP]
> To see the jobs, make sure to select the **`pyspark-iceberg-demo`** namespace from the dropdown menu at the top of the Marquez UI.

The lineage graph will show:
1. **Initial Write**: CSV -> `covid_stats` table.
2. **Schema Evolution**: The addition of the `updated_at` column.
3. **Merge Operation**: An update node showing the data flow back into the table.

### Data Catalog
The Iceberg data and metadata are stored in the local `./warehouse` directory. You can inspect the `.metadata.json` and `.avro` files to see how Iceberg handles snapshots and schema versions.

## 📁 Project Structure
- `Dockerfile`: Custom Spark image with all necessary JARs.
- `docker-compose.yml`: Orchestration for Spark, Marquez, and DB.
- `pipeline.py`: The PySpark script containing the data logic.
- `sample_data.csv`: Sample COVID statistics for the demo.


- `.gitignore`: Keeps the repository clean of temporary Spark/Docker data.

---
*Created for portfolio demonstration purposes.*
