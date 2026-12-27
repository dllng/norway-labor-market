-- sum of municipalities must equal Nav's grand total
with total as (
    {{ unpivot_total(source('raw', 'stillinger_kommune')) }}
),

summert as (
    select periode, sum(nye_stillinger) as antall
    from {{ ref('stg_stillinger_kommune') }}
    group by periode
)

select periode, t.antall as total, s.antall as summert
from total as t
full outer join summert as s using (periode)
where t.antall is distinct from s.antall
