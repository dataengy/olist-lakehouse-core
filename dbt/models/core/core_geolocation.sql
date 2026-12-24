-- The source holds many points per zip code prefix; one averaged point is enough to place a customer or a seller.
select
    geolocation_zip_code_prefix as zip_code_prefix,
    avg(geolocation_lat) as lat,
    avg(geolocation_lng) as lng
from {{ source('olist_raw', 'geolocation') }}
group by geolocation_zip_code_prefix
