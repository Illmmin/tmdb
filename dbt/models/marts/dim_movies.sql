with movies as (

    select * from {{ ref('stg_movies') }}

),

genres as (

    select
        movie_id,
        string_agg(genre_name, ', ' order by genre_name) as genres
    from {{ ref('stg_movie_genres') }}
    group by movie_id

),

directors as (

    select
        movie_id,
        string_agg(person_name, ', ' order by person_name) as directors
    from {{ ref('stg_movie_directors') }}
    group by movie_id

),

top_cast as (

    select
        movie_id,
        string_agg(person_name, ', ' order by billing_order) as top_cast
    from {{ ref('stg_movie_cast') }}
    where billing_order < 5
    group by movie_id

),

keywords as (

    select
        movie_id,
        string_agg(keyword_name, ', ' order by keyword_name) as keywords
    from {{ ref('stg_movie_keywords') }}
    group by movie_id

)

select
    movies.movie_id,
    movies.title,
    movies.original_title,
    movies.original_language,
    movies.release_date,
    extract(year from movies.release_date) as release_year,
    movies.runtime_minutes,
    movies.vote_average,
    movies.vote_count,
    movies.popularity,
    movies.tagline,
    movies.overview,
    movies.overview is not null as has_overview,
    genres.genres,
    directors.directors,
    top_cast.top_cast,
    keywords.keywords,
    movies.collection_name,
    case
        when movies.poster_path is not null
            then 'https://image.tmdb.org/t/p/w500' || movies.poster_path
    end as poster_url

from movies
left join genres using (movie_id)
left join directors using (movie_id)
left join top_cast using (movie_id)
left join keywords using (movie_id)