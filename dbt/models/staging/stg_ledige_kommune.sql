with monthly as (
    {{ unpivot_months(source('raw', 'ledige_kommune'), ['kommune'], 'antall') }}
)

select
    -- "Ukjent" has no municipality number
    nullif(regexp_extract(kommune, '^[0-9]{4}'), '') as kommune_nr,
    regexp_replace(kommune, '^[0-9]{4} ', '') as kommune_navn,
    periode,
    try_cast(antall as integer) as helt_ledige,
    antall = '*' as er_undertrykt
from monthly
