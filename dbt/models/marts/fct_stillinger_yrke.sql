-- national level only: the source has no county breakdown
select branche, yrkesgruppe, periode, nye_stillinger
from {{ ref('stg_stillinger_yrke') }}
