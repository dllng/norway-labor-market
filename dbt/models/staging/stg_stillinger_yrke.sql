with monthly as (
    {{ unpivot_months(source('raw', 'stillinger_yrke'), ['branche', 'yrke'], 'antall') }}
)

select
    branche,
    yrke as yrkesgruppe,
    periode,
    try_cast(antall as integer) as nye_stillinger
from monthly
