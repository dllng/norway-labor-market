with kommuner as (
    select kommune_nr, kommune_navn from {{ ref('stg_ledige_kommune') }}
    union all
    select kommune_nr, kommune_navn from {{ ref('stg_stillinger_kommune') }}
),

-- names may differ between sources, so keep exactly one per number
unike as (
    select kommune_nr, min(kommune_navn) as kommune_navn
    from kommuner
    where kommune_nr is not null
    group by kommune_nr
)

select
    u.kommune_nr,
    u.kommune_navn,
    f.fylke_nr,
    f.fylke_navn
from unike as u
left join {{ ref('fylker') }} as f
    on f.fylke_nr = left(u.kommune_nr, 2)
