select
    product_id,
    category_name,
    category_name_english,
    weight_g,
    length_cm * height_cm * width_cm as volume_cm3,
    photos_qty
from {{ ref('core_products') }}
