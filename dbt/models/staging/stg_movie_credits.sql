{{ config(materialized='table') }}

select
    movie_id,
    credits,
    keywords,
    ingested_at
from {{ source('raw', 'movie_credits') }}
where not not_found
qualify row_number() over (
    partition by movie_id
    order by ingested_at desc
) = 1