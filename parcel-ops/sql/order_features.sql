-- ANSI-style warehouse sketch. Adapt timestamp/date syntax to your engine.
-- One output row per order. Post-purchase fields are intentionally excluded from predictors.
WITH item_agg AS (
    SELECT order_id,
           COUNT(*) AS item_count,
           SUM(price) AS item_value,
           SUM(freight_value) AS freight_value,
           COUNT(DISTINCT seller_id) AS seller_count,
           COUNT(DISTINCT product_id) AS product_count
    FROM olist_order_items_dataset
    GROUP BY order_id
)
SELECT o.order_id, o.order_purchase_timestamp, c.customer_state,
       i.item_count, i.item_value, i.freight_value, i.seller_count, i.product_count,
       CASE WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
            THEN CASE WHEN CAST(o.order_delivered_customer_date AS DATE)
                               >= CAST(o.order_estimated_delivery_date AS DATE) + INTERVAL '1' DAY
                      THEN 1 ELSE 0 END
            ELSE NULL END AS is_late
FROM olist_orders_dataset o
LEFT JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
LEFT JOIN item_agg i ON i.order_id = o.order_id;
