select
    original_language,
    release_year,
    count(*) as movie_count,
    round(avg(case when vote_count > 0 then vote_average end), 2) as avg_vote,
    round(avg(case when has_overview then 0.0 else 1.0 end), 3) as share_without_overview
from {{ ref('dim_movies') }}
group by original_language, release_year