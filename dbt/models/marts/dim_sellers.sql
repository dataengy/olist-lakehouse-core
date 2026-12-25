select
    s.seller_id as seller_id,
    s.seller_zip_code_prefix as zip_code_prefix,
    s.seller_city as city,
    s.seller_state as state,
    g.lat as lat,
    g.lng as lng
from {{ ref('core_sellers') }} as s
left join {{ ref('core_geolocation') }} as g on s.seller_zip_code_prefix = g.zip_code_prefix
