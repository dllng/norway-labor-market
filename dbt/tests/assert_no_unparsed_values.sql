-- try_cast must not silently turn source values into NULL
select 'ledige' as model, kommune_nr as noekkel, periode
from {{ ref('stg_ledige_kommune') }}
where helt_ledige is null and not er_undertrykt
union all
select 'stillinger', kommune_nr, periode
from {{ ref('stg_stillinger_kommune') }}
where nye_stillinger is null
union all
select 'yrke', yrkesgruppe, periode
from {{ ref('stg_stillinger_yrke') }}
where nye_stillinger is null
