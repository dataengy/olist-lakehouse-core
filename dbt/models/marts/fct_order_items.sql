select
    i.order_id as order_id,
    i.order_item_id as order_item_id,
    i.product_id as product_id,
    i.seller_id as seller_id,
    c.customer_unique_id as customer_unique_id,
    o.order_status as order_status,
    o.purchased_at as purchased_at,
    i.shipping_limit_at as shipping_limit_at,
    i.price as price,
    i.freight_value as freight_value
from {{ ref('core_order_items') }} as i
inner join {{ ref('core_orders') }} as o on i.order_id = o.order_id
inner join {{ ref('core_customers') }} as c on o.customer_id = c.customer_id
