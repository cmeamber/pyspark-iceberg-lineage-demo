from pyspark.sql import SparkSession
import os

def main():
    # Marquez URL from environment variable
    marquez_url = os.getenv("MARQUEZ_URL", "http://localhost:5000")
    
    # Initialize Spark Session with Iceberg and OpenLineage
    spark = SparkSession.builder \
        .appName("PySparkIcebergOpenLineageDemo") \
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
        .config("spark.sql.catalog.local", "org.apache.iceberg.spark.SparkCatalog") \
        .config("spark.sql.catalog.local.type", "hadoop") \
        .config("spark.sql.catalog.local.warehouse", "/app/warehouse") \
        .config("spark.sql.defaultCatalog", "local") \
        .config("spark.extraListeners", "io.openlineage.spark.agent.OpenLineageSparkListener") \
        .config("spark.openlineage.transport.type", "http") \
        .config("spark.openlineage.transport.url", marquez_url) \
        .config("spark.openlineage.namespace", "pyspark-iceberg-demo") \
        .getOrCreate()

    print("Spark Session initialized with Iceberg and OpenLineage.")

    # Read local dataset
    dataset_path = "/app/sample_data.csv"
    print(f"Reading data from: {dataset_path}")
    
    # Read the data
    df = spark.read.csv(dataset_path, header=True, inferSchema=True)
    
    # Select a few columns
    processed_df = df.select("location", "date", "total_cases", "new_cases")

    print("--- Step 1: Initial Write to Iceberg ---")
    spark.sql("CREATE NAMESPACE IF NOT EXISTS local.demo_db")
    
    processed_df.writeTo("local.demo_db.covid_stats").createOrReplace()
    print("Initial data written.")

    print("--- Step 2: Schema Evolution (Add Column) ---")
    # Add a new column to the table
    spark.sql("ALTER TABLE local.demo_db.covid_stats ADD COLUMN updated_at TIMESTAMP")
    print("Schema updated (column 'updated_at' added).")

    print("--- Step 3: Data Update (Merge Into) ---")
    # Update some data
    from datetime import datetime
    now = datetime.now()
    
    # Create a small update dataframe
    update_data = [("USA", 100000001, 50001, now)]
    update_df = spark.createDataFrame(update_data, ["location", "total_cases", "new_cases", "updated_at"])
    update_df.createOrReplaceTempView("data_updates")

    spark.sql("""
        MERGE INTO local.demo_db.covid_stats t
        USING data_updates s
        ON t.location = s.location
        WHEN MATCHED THEN UPDATE SET 
            t.total_cases = s.total_cases,
            t.new_cases = s.new_cases,
            t.updated_at = s.updated_at
    """)
    print("Data updated via MERGE INTO.")

    # Show final results
    print("Final table content:")
    spark.read.format("iceberg").load("local.demo_db.covid_stats").show(10)

    spark.stop()

if __name__ == "__main__":
    main()
