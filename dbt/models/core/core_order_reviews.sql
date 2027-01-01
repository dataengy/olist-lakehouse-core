-- A few comments in the source are spaces only: they count as no comment, on every engine.
-- Comments of line breaks only (18 in the published file) stay on DuckDB; BigQuery documents that its trim removes them.
select
    review_id,
    order_id,
    review_score,
    nullif(trim(review_comment_title), '') as comment_title,
    nullif(trim(review_comment_message), '') as comment_message,
    review_creation_date as created_at,
    review_answer_timestamp as answered_at
from {{ source('olist_raw', 'order_reviews') }}
