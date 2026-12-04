select
    movie_id,
    cast(genre ->> '$.id' as integer) as genre_id,
    genre ->> '$.name' as genre_name
from {{ ref('stg_movies') }},
    unnest(from_json(genres, '["JSON"]')) as t(genre)