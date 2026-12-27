with source as (
    select fylke_nr, kommune, aar,
           januar, februar, mars, april, mai, juni, juli,
           august, september, oktober, november, desember
    from {{ source('raw', 'stillinger_kommune') }}
    where row_type = 'detail'
),

monthly as (
    select *
    from source
    unpivot (
        antall for monat in (
            januar, februar, mars, april, mai, juni, juli,
            august, september, oktober, november, desember
        )
    )
)

select
    fylke_nr,
    left(kommune, 4) as kommune_nr,
    substr(kommune, 6) as kommune_navn,
    make_date(cast(aar as integer), list_position(
        ['januar','februar','mars','april','mai','juni','juli',
         'august','september','oktober','november','desember'],
        monat), 1) as periode,
    try_cast(antall as integer) as nye_stillinger
from monthly