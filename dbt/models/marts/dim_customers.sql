-- A person (customer_unique_id) gets a new customer_id with every order; the address is the one of the latest order.
with ranked as (
    select
        c.customer_unique_id as customer_unique_id,
        c.customer_zip_code_prefix as zip_code_prefix,
        c.customer_city as city,
        c.customer_state as state,
        o.purchased_at as purchased_at,
        row_number() over (partition by c.customer_unique_id order by o.purchased_at desc, o.order_id) as recency
    from {{ ref('core_customers') }} as c
    inner join {{ ref('core_orders') }} as o on c.customer_id = o.customer_id
),

totals as (
    select
        customer_unique_id,
        count(*) as orders_count,
        min(purchased_at) as first_purchased_at,
        max(purchased_at) as last_purchased_at
    from ranked
    group by customer_unique_id
)

select
    r.customer_unique_id as customer_unique_id,
    r.zip_code_prefix as zip_code_prefix,
    r.city as city,
    r.state as state,
    g.lat as lat,
    g.lng as lng,
    t.orders_count as orders_count,
    t.first_purchased_at as first_purchased_at,
    t.last_purchased_at as last_purchased_at
from ranked as r
inner join totals as t on r.customer_unique_id = t.customer_unique_id
left join {{ ref('core_geolocation') }} as g on r.zip_code_prefix = g.zip_code_prefix
where r.recency = 1
