-- Portable SQL only (run on DuckDB and ClickHouse; written for BigQuery too, not run there):
--  * every joined column is aliased - ClickHouse may keep the table qualifier in the output name;
--  * totals never reuse a source column name as alias - ClickHouse resolves aliases inside the same select;
--  * a left join gives null for a missing row - a ClickHouse setup turns that on with join_use_nulls = 1;
--  * left-joined totals are coalesced, so an order without items shows 0, not null;
--  * late means after the promised day: the estimate is always midnight. Not cast(... as date): ClickHouse rejects null there.
with items as (
    select
        order_id,
        count(*) as items_count,
        sum(price) as items_value,
        sum(freight_value) as freight_total
    from {{ ref('core_order_items') }}
    group by order_id
),

payments as (
    select
        order_id,
        sum(payment_value) as payment_total
    from {{ ref('core_order_payments') }}
    group by order_id
)

select
    o.order_id as order_id,
    c.customer_unique_id as customer_unique_id,
    c.customer_state as customer_state,
    o.order_status as order_status,
    o.purchased_at as purchased_at,
    o.delivered_at as delivered_at,
    o.estimated_delivery_at as estimated_delivery_at,
    coalesce(i.items_count, 0) as items_count,
    coalesce(i.items_value, 0) as items_value,
    coalesce(i.freight_total, 0) as freight_total,
    coalesce(p.payment_total, 0) as payment_total,
    {{ dbt.date_trunc('day', 'o.delivered_at') }} > {{ dbt.date_trunc('day', 'o.estimated_delivery_at') }} as is_delivered_late
from {{ ref('core_orders') }} as o
inner join {{ ref('core_customers') }} as c on o.customer_id = c.customer_id
left join items as i on o.order_id = i.order_id
left join payments as p on o.order_id = p.order_id
