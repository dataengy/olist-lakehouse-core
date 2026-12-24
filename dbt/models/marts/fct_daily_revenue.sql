-- Canceled and unavailable orders are not revenue.
select
    cast(purchased_at as date) as purchase_date,
    count(*) as orders_count,
    sum(items_value) as items_revenue,
    sum(freight_total) as freight_revenue,
    sum(payment_total) as payments_received
from {{ ref('fct_orders') }}
where order_status not in ('canceled', 'unavailable')
group by cast(purchased_at as date)
