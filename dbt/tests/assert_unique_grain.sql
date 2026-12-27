-- every fact has exactly one row per key and month
select 'kommune' as model, kommune_nr as noekkel, periode
from {{ ref('fct_arbeidsmarked_kommune') }}
group by all having count(*) > 1
union all
select 'fylke', fylke_nr, periode
from {{ ref('fct_arbeidsmarked_fylke') }}
group by all having count(*) > 1
union all
select 'yrke', branche || ' / ' || yrkesgruppe, periode
from {{ ref('fct_stillinger_yrke') }}
group by all having count(*) > 1
