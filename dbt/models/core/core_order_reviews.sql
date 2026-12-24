-- A few comments in the source are blanks only: they count as no comment, on every engine.
select
    review_id,
    order_id,
    review_score,
    nullif(trim(review_comment_title), '') as comment_title,
    nullif(trim(review_comment_message), '') as comment_message,
    review_creation_date as created_at,
    review_answer_timestamp as answered_at
from {{ source('olist_raw', 'order_reviews') }}
