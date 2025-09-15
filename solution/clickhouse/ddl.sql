-- FastCommerce ClickHouse DDL Statements

-- Create database
CREATE DATABASE IF NOT EXISTS fastcommerce;

-- EXTERNAL TABLES

-- 1. Enriched Orders External Table
CREATE OR REPLACE TABLE fastcommerce.enriched_orders_external (
    order_id String,
    customer_id String,
    timestamp DateTime,
    channel String,
    items Tuple(String, Int32, Float64),  -- (product_id, quantity, unit_price)
    shipping_address Tuple(String, String, String),  -- (country, state, city)
    status String,
    brand String,
    category String,
    launch_date String,
    price Float64,
    product_id String,
    kafka_timestamp DateTime,
    kafka_partition Int32,
    kafka_offset Int64,
    row_uuid String
) ENGINE = S3('http://minio:9000/fastcommerce-data/delta/orders/enriched/*.parquet', 'minioadmin', 'minioadmin', 'Parquet');

-- 2. Inventory Updates External Table
CREATE OR REPLACE TABLE fastcommerce.inventory_updates_external (
    product_id String,
    available_quantity Int32,
    warehouse_location String,
    last_updated String
) ENGINE = S3('http://minio:9000/fastcommerce-data/raw/inventory/inventory_updates.csv', 'minioadmin', 'minioadmin', 'CSV')
SETTINGS input_format_with_names_use_header = 1;

-- ANALYTICS VIEWS

-- 1. Daily Revenue by Channel and Region
CREATE OR REPLACE VIEW fastcommerce.daily_revenue AS
SELECT 
    toDate(timestamp) as date,
    channel,
    shipping_address.1 as country,
    count(*) as orders,
    sum(items.2 * items.3) as revenue,
    avg(items.2 * items.3) as avg_order_value
FROM fastcommerce.enriched_orders_external
WHERE status = 'confirmed'
GROUP BY date, channel, country
ORDER BY date DESC, revenue DESC;

-- 2. Top Products and Customer Insights
CREATE OR REPLACE VIEW fastcommerce.top_products AS
SELECT 
    items.1 as product_id,
    brand,
    category,
    count(*) as total_orders,
    sum(items.2) as total_sold,
    sum(items.2 * items.3) as total_revenue,
    uniq(customer_id) as unique_customers,
    round(avg(items.3), 2) as avg_price
FROM fastcommerce.enriched_orders_external
WHERE status = 'confirmed'
GROUP BY product_id, brand, category
ORDER BY total_revenue DESC;

-- 3. Inventory Analysis and Low-Stock Alerts
CREATE OR REPLACE VIEW fastcommerce.inventory_alerts AS
SELECT 
    i.product_id,
    i.available_quantity as stock,
    i.warehouse_location as warehouse,
    COALESCE(s.daily_sales, 0) as daily_sales,
    CASE 
        WHEN s.daily_sales > 0 THEN round(i.available_quantity / s.daily_sales, 1)
        ELSE NULL 
    END as days_remaining,
    CASE 
        WHEN i.available_quantity <= 10 THEN 'CRITICAL'
        WHEN i.available_quantity <= 50 THEN 'LOW'
        ELSE 'OK'
    END as status
FROM fastcommerce.inventory_updates_external i
LEFT JOIN (
    SELECT 
        items.1 as product_id, 
        sum(items.2) / 30.0 as daily_sales
    FROM fastcommerce.enriched_orders_external 
    WHERE status = 'confirmed' 
      AND timestamp >= now() - INTERVAL 30 DAY
    GROUP BY product_id
) s ON i.product_id = s.product_id
ORDER BY days_remaining ASC;

-- 4. Operational Metrics and Performance Tracking
CREATE OR REPLACE VIEW fastcommerce.ops_metrics AS
SELECT 
    toDate(timestamp) as date,
    channel,
    count(*) as total_orders,
    countIf(status = 'confirmed') as successful_orders,
    round(countIf(status = 'confirmed') / count(*) * 100, 2) as success_rate,
    sum(items.2 * items.3) as revenue,
    uniq(customer_id) as unique_customers,
    uniq(items.1) as unique_products
FROM fastcommerce.enriched_orders_external
GROUP BY date, channel
ORDER BY date DESC;

-- Data Quality Dashboard

CREATE VIEW fastcommerce.data_quality_metrics AS
SELECT 
    toDate(timestamp) as date,
    channel,
    count(*) as total_records,
    countIf(order_id = '') as missing_order_ids,
    countIf(items.2 <= 0) as invalid_quantities,
    countIf(items.3 <= 0) as invalid_prices,
    countIf(status NOT IN ('confirmed', 'cancelled', 'pending')) as invalid_status,
    round(countIf(status = 'confirmed') / count(*) * 100, 2) as quality_score
FROM fastcommerce.enriched_orders_external
GROUP BY date, channel;

-- Anomaly Detection View
CREATE VIEW fastcommerce.anomaly_detection AS
SELECT 
    date,
    channel,
    revenue,
    avg(revenue) OVER (PARTITION BY channel ORDER BY date ROWS BETWEEN 6 PRECEDING AND 1 PRECEDING) as avg_revenue_7d,
    CASE 
        WHEN revenue > avg_revenue_7d * 2 THEN 'SPIKE'
        WHEN revenue < avg_revenue_7d * 0.5 THEN 'DROP'
        ELSE 'NORMAL'
    END as anomaly_type
FROM fastcommerce.daily_revenue;

-- Spark Pipeline Health View 
CREATE VIEW fastcommerce.pipeline_health AS
SELECT 
    toDate(now()) as check_date,
    'Kafka' as component,
    CASE 
        WHEN count(*) > 0 AND max(kafka_timestamp) >= now() - INTERVAL 10 MINUTE THEN 'HEALTHY'
        WHEN count(*) > 0 AND max(kafka_timestamp) >= now() - INTERVAL 1 HOUR THEN 'WARNING' 
        ELSE 'UNHEALTHY' 
    END as status,
    max(kafka_timestamp) as last_message_time,
    count(*) as messages_last_hour,
    round(dateDiff('minute', max(kafka_timestamp), now()), 2) as minutes_since_last_message
FROM fastcommerce.enriched_orders_external 
WHERE kafka_timestamp >= now() - INTERVAL 1 HOUR;