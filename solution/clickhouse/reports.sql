-- FastCommerce Reports

-- 1. Daily revenue by channel and region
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

-- 2. Top products and customer insights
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

-- 3. Inventory analysis and low-stock alerts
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

-- 4. Operational metrics and performance tracking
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
