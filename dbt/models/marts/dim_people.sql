with actors as (

    select
        person_id,
        any_value(person_name) as person_name,
        count(distinct movie_id) as films_as_actor
    from {{ ref('stg_movie_cast') }}
    group by person_id

),

directors as (

    select
        person_id,
        any_value(person_name) as person_name,
        count(distinct movie_id) as films_as_director
    from {{ ref('stg_movie_directors') }}
    group by person_id

)

select
    coalesce(actors.person_id, directors.person_id) as person_id,
    coalesce(actors.person_name, directors.person_name) as person_name,
    coalesce(actors.films_as_actor, 0) as films_as_actor,
    coalesce(directors.films_as_director, 0) as films_as_director
from actors
full outer join directors on actors.person_id = directors.person_id