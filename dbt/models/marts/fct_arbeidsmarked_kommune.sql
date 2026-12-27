with ledige as (
    select * from {{ ref('stg_ledige_kommune') }}
    where kommune_nr is not null
),

stillinger as (
    select * from {{ ref('stg_stillinger_kommune') }}
)

select
    kommune_nr,
    periode,
    l.helt_ledige,
    coalesce(l.er_undertrykt, false) as er_undertrykt,
    s.nye_stillinger,
    l.helt_ledige / nullif(s.nye_stillinger, 0) as ledige_per_stilling
from ledige as l
full outer join stillinger as s using (kommune_nr, periode)
