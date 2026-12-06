{{ config(materialized='table') }}

select
    movie_id,
    cast(keyword ->> '$.id' as bigint) as keyword_id,
    keyword ->> '$.name' as keyword_name
from {{ ref('stg_movie_credits') }},
    unnest(from_json(keywords -> '$.keywords', '["JSON"]')) as t(keyword)