select *
from {{ ref('stg_movies') }}
where vote_average < 0 or vote_average > 10