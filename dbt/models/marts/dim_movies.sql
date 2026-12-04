with movies as (

    select * from {{ ref('stg_movies') }}

),

genres as (

    select
        movie_id,
        string_agg(genre_name, ', ' order by genre_name) as genres
    from {{ ref('stg_movie_genres') }}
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
    movies.collection_name,
    case
        when movies.poster_path is not null
            then 'https://image.tmdb.org/t/p/w500' || movies.poster_path
    end as poster_url

from movies
left join genres using (movie_id)