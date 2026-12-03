{{ config(materialized='incremental', unique_key='movie_id') }}

with source as (

    select * from {{ source('raw', 'movies') }}

    {% if is_incremental() %}
    where ingested_at > (select max(ingested_at) from {{ this }})
    {% endif %}

)

,

parsed as (

    select
        cast(payload ->> '$.id' as bigint) as movie_id,
        payload ->> '$.imdb_id' as imdb_id,
        payload ->> '$.title' as title,
        payload ->> '$.original_title' as original_title,
        payload ->> '$.original_language' as original_language,
        try_cast(payload ->> '$.release_date' as date) as release_date,
        payload ->> '$.status' as status,
        nullif(payload ->> '$.tagline', '') as tagline,
        nullif(payload ->> '$.overview', '') as overview,
        nullif(cast(payload ->> '$.runtime' as integer), 0) as runtime_minutes,
        nullif(cast(payload ->> '$.budget' as bigint), 0) as budget,
        nullif(cast(payload ->> '$.revenue' as bigint), 0) as revenue,
        cast(payload ->> '$.vote_average' as double) as vote_average,
        cast(payload ->> '$.vote_count' as integer) as vote_count,
        cast(payload ->> '$.popularity' as double) as popularity,
        payload ->> '$.poster_path' as poster_path,
        cast(payload ->> '$.belongs_to_collection.id' as bigint) as collection_id,
        payload ->> '$.belongs_to_collection.name' as collection_name,
        payload -> '$.genres' as genres,
        payload -> '$.production_companies' as production_companies,
        ingested_at
    from source

)

,

deduplicated as (

    select *
    from parsed
    qualify row_number() over (
        partition by movie_id
        order by ingested_at desc
    ) = 1

)

select * from deduplicated