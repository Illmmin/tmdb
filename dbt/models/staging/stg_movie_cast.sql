{{ config(materialized='table') }}

select
    movie_id,
    cast(person ->> '$.id' as bigint) as person_id,
    person ->> '$.name' as person_name,
    person ->> '$.character' as character_name,
    cast(person ->> '$.order' as integer) as billing_order,
    cast(person ->> '$.popularity' as double) as person_popularity
from {{ ref('stg_movie_credits') }},
    unnest(from_json(credits -> '$.cast', '["JSON"]')) as t(person)