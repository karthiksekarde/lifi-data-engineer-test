# FastCommerce Data Pipeline

## Architecture

```
Orders → Kafka → Spark → Delta Lake → ClickHouse → Reports
```

Kafka + Avro, Spark streaming, MinIO data lake, ClickHouse warehouse.

![1757925560645](image/solution/1757925560645.png)

## Components

- **Kafka + Schema Registry**: Streaming orders with Avro schema evolution
- **Spark Streaming**: Real-time processing and product enrichment
- **MinIO**: S3-compatible data lake storing Delta Lake tables
- **ClickHouse**: Data warehouse with external tables over Delta Lake
- **Docker Compose**: Infrastructure orchestration

## Quick Start

```bash
# Setup Python environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install Python dependencies
cd solution
pip install -r kafka/requirements.txt
pip install -r spark/requirements.txt  
pip install -r data_upload/requirements.txt

# Build and start infrastructure
docker-compose -f compose/main.yml up -d --build

# Upload static data to minio
cd data_upload && python upload_to_minio.py

# Send some orders to kafka
cd kafka && python order_producer.py

# Start spark job
docker exec -u root -it fastcommerce-spark-master spark-submit \
  --conf spark.jars.ivy="/tmp/.ivy" \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.6,org.apache.spark:spark-avro_2.12:3.5.6,io.delta:delta-spark_2.12:3.1.0,io.delta:delta-storage:3.1.0,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.533 \
  --master spark://fastcommerce-spark-master:7077 \
  --deploy-mode client \
  /app/order_enricher.py

# Create ClickHouse tables and views
docker exec -i fastcommerce-data-warehouse clickhouse-client --multiquery < clickhouse/ddl.sql

# Verify data flow (after job comes to idle ater the irst batch of stream)
docker exec -it fastcommerce-data-warehouse clickhouse-client --query "SELECT count(*) FROM fastcommerce.enriched_orders_external"
docker exec -it fastcommerce-data-warehouse clickhouse-client --query "SELECT order_id, channel, brand, category FROM fastcommerce.enriched_orders_external LIMIT 5"
```

## Sample Query Results

Once the pipeline is running, verify data exists in ClickHouse:

```sql
-- Check record count
SELECT count(*) FROM fastcommerce.enriched_orders_external;


-- Sample enriched orders with product info
SELECT 
    order_id,
    channel,
    brand,
    category,
    items.1 as product_id,
    items.2 as quantity,
    items.3 as unit_price
FROM fastcommerce.enriched_orders_external 
LIMIT 5;

-- Daily revenue by channel
SELECT * FROM fastcommerce.daily_revenue LIMIT 3;

-- Top selling products
SELECT * FROM fastcommerce.top_products LIMIT 5;

-- Data quality metrics
SELECT * FROM fastcommerce.data_quality_metrics;
```

## Screenshots

**Docker compose fully functional and working**

![1757931052940](image/solution/1757931052940.png)

**Order Producer**
![1757933842144](image/solution/1757933842144.png)

**Kafka order topic messages in avro format**
![1757933884434](image/solution/1757933884434.png)

**Spark Job Running**

![1757933522572](image/solution/1757933522572.png)

**Spark UI from the master**
![1757934517513](image/solution/1757934517513.png)

**Delta table in minIO(s3 like object store)**

![1757933943166](image/solution/1757933943166.png)

**Clickhouse Tables**
![1757933980308](image/solution/1757933980308.png)




## Database Setup

Run the DDL:
```bash
docker exec -it fastcommerce-data-warehouse clickhouse-client < clickhouse/ddl.sql
```

Creates:
- `enriched_orders_external` - orders with product data (from delta lake)
- `inventory_updates_external` - stock levels (from csv)
- 4 analytics views
- 3 monitoring views

## What Works

**Analytics:**
- `daily_revenue` - money by channel/country  
- `top_products` - best sellers
- `inventory_alerts` - low stock warnings
- `ops_metrics` - system health

**Monitoring:**
- `pipeline_health` - is kafka working?
- `data_quality_metrics` - bad data detection
- `anomaly_detection` - revenue spikes/drops

## Access

- Kafka UI: http://localhost:5050
- ClickHouse: `docker exec -it fastcommerce-data-warehouse clickhouse-client`
- MinIO: http://localhost:9001
- Airflow: http://localhost:7777

## Sample Queries

```sql
-- see revenue
SELECT * FROM fastcommerce.daily_revenue LIMIT 10;

-- find problems  
SELECT * FROM fastcommerce.inventory_alerts WHERE status != 'OK';

-- check if working
SELECT * FROM fastcommerce.pipeline_health;
```

## Features

Real-time streaming, schema evolution, product enrichment, inventory tracking, anomaly detection.

Built with: Kafka, Spark, Delta Lake, ClickHouse, Docker.


## Production Roadmap

### Current State
- Manual data upload to MinIO
- Docker Compose orchestration
- Basic monitoring views

### Production Enhancements

**Current State**: Docker Compose POC with manual data uploads
**Production Ready**: Core streaming pipeline with schema evolution

**Next Steps for Production:**
- **Airflow DAGs**: Replace manual uploads with scheduled ETL
- **dbt-ClickHouse**: Replace raw SQL views with proper data models, tests, and documentation
- **Custom Operators**: Data quality checks with Slack alerts  
- **Auto-scaling**: Spark workers based on Kafka consumer lag
- **Monitoring**: Prometheus/Grafana for pipeline health
- **Security**: Vault for secrets, RBAC for ClickHouse

**Why This Approach**: 
- Schema Registry handles evolution automatically
- Delta Lake provides ACID transactions + time travel
- ClickHouse external tables = no ETL latency
- Kubernetes ready (just swap docker-compose)