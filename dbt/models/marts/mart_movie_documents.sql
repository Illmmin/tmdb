select
    movie_id,
    concat_ws(
        chr(10),
        'Title: ' || title || coalesce(' (' || release_year || ')', ''),
        case original_language
            when 'hi' then 'Language: Hindi'
            when 'ta' then 'Language: Tamil'
            when 'te' then 'Language: Telugu'
            when 'ml' then 'Language: Malayalam'
            when 'kn' then 'Language: Kannada'
            when 'bn' then 'Language: Bengali'
            when 'mr' then 'Language: Marathi'
        end,
        'Genres: ' || genres,
        'Director: ' || directors,
        'Cast: ' || top_cast,
        'Keywords: ' || keywords,
        'Tagline: ' || tagline,
        'Overview: ' || overview
    ) as document_text
from {{ ref('dim_movies') }}