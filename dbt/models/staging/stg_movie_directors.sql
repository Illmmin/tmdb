{{ config(materialized='table') }}

select
    movie_id,
    cast(person ->> '$.id' as bigint) as person_id,
    person ->> '$.name' as person_name
from {{ ref('stg_movie_credits') }},
    unnest(from_json(credits -> '$.crew', '["JSON"]')) as t(person)
where person ->> '$.job' = 'Director'