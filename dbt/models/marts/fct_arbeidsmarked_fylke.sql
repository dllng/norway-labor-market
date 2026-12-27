with summert as (
    select
        d.fylke_nr,
        d.fylke_navn,
        f.periode,
        -- suppressed municipalities are missing from this sum
        sum(f.helt_ledige) as helt_ledige,
        count(*) filter (where f.er_undertrykt) as antall_undertrykt,
        sum(f.nye_stillinger) as nye_stillinger
    from {{ ref('fct_arbeidsmarked_kommune') }} as f
    inner join {{ ref('dim_kommune') }} as d using (kommune_nr)
    group by all
)

select
    *,
    helt_ledige / nullif(nye_stillinger, 0) as ledige_per_stilling
from summert
