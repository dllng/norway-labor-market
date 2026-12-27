-- sum of occupation groups must equal the sum of Nav's branch totals
with total as (
    select periode, sum(antall) as antall
    from ({{ unpivot_total(source('raw', 'stillinger_yrke')) }}) as t
    group by periode
),

summert as (
    select periode, sum(nye_stillinger) as antall
    from {{ ref('stg_stillinger_yrke') }}
    group by periode
)

select periode, t.antall as total, s.antall as summert
from total as t
full outer join summert as s using (periode)
where t.antall is distinct from s.antall
