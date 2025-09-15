from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.avro.functions import from_avro
from pyspark.sql import DataFrame

import logging,requests


kafka_broker_url = "fastcommerce-broker:29092"
schema_registry_url = "http://fastcommerce-schema-registry:8081"
kafka_topic = "orders"
kafka_schema_registry_subject = "orders-value"
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

        
def get_schema_from_registry():
    try:
        response = requests.get(f"{schema_registry_url}/subjects/{kafka_schema_registry_subject}/versions/latest")
        response.raise_for_status()

        response_json = response.json()
        schema = response_json["schema"]

        logger.info(f"Schema retrieved from registry (ID: {response_json['id']}, Version: {response_json['version']})")
        return schema
    except Exception as e:
        logger.error(f"Error getting schema from registry: {e}")
        raise

def read_orders_stream(spark: SparkSession) -> DataFrame:
    orders_stream_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", kafka_broker_url) \
        .option("subscribe", kafka_topic) \
        .option("startingOffsets", "earliest") \
        .option("failOnDataLoss", "false") \
        .load()
    
    logger.info(f"Spark subscribed to topic {kafka_topic}")
    return orders_stream_df

def read_product_catalog(spark: SparkSession) -> DataFrame:
    product_catalog_df = spark.read \
        .option("multiLine", "true") \
        .json("s3a://fastcommerce-data/raw/product_catalog/product_catalog.json")

    product_catalog_df.printSchema()
    return F.broadcast(product_catalog_df)

def deserialize_orders(spark: SparkSession, orders_stream_df: DataFrame) -> DataFrame:

    message_only_col = F.substr(F.col("value"), F.lit(6), F.length(F.col("value")) - F.lit(5))
    deserialized_df = orders_stream_df.withColumn("order", from_avro(message_only_col, get_schema_from_registry(), {"mode": "PERMISSIVE"}))

    deserialized_df.printSchema()
    
    return deserialized_df

def enrich_orders(spark: SparkSession, deserialized_df: DataFrame, product_catalog_df: DataFrame) -> DataFrame:
    enriched_df = deserialized_df.join(product_catalog_df, deserialized_df.items.product_id == product_catalog_df.product_id, "left")
    return enriched_df


if __name__ == "__main__":

    
    spark = spark = SparkSession.builder \
        .appName("OrderEnricher") \
        .config("spark.jars.packages", 
            "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.6,"
            "org.apache.spark:spark-avro_2.12:3.5.6,"
            "io.delta:delta-spark_2.12:3.1.0,"
            "io.delta:delta-storage:3.1.0,"
            "org.apache.hadoop:hadoop-aws:3.3.4,"
            "com.amazonaws:aws-java-sdk-bundle:1.12.533") \
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
        .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.secret.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.path.style.access", "true") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider") \
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
        .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
        .config("spark.delta.logStore.class", "org.apache.spark.sql.delta.storage.S3SingleDriverLogStore") \
        .getOrCreate()

        
    product_catalog_df = read_product_catalog(spark)
    orders_stream_df = read_orders_stream(spark)
    deserialized_df = deserialize_orders(spark, orders_stream_df) \
        .withColumnRenamed("timestamp", "kafka_timestamp") \
        .withColumnRenamed("partition", "kafka_partition") \
        .withColumnRenamed("offset", "kafka_offset") \
        .select("order.*", "kafka_timestamp", "kafka_partition", "kafka_offset") \
        .withColumn("items", F.explode(F.col("items"))) \
        .withColumn("row_uuid", F.expr("uuid()"))
    
    deserialized_df.printSchema()

    enriched_df = enrich_orders(spark, deserialized_df, product_catalog_df)

    enriched_df.printSchema()


    enriched_df.writeStream \
        .format("delta") \
        .option("path", "s3a://fastcommerce-data/delta/orders/enriched") \
        .option("checkpointLocation", "s3a://fastcommerce-data/raw/orders/enriched/checkpoint") \
        .option("mergeSchema", "true") \
        .outputMode("append") \
        .start() \
        .awaitTermination()
