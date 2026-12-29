{#- Nav's "I alt" row as (periode, antall), used for reconciliation. -#}
{% macro unpivot_total(source_relation) %}
{%- set months = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli',
                  'august', 'september', 'oktober', 'november', 'desember'] -%}
select
    make_date(
        cast(aar as integer),
        list_position(['{{ months | join("', '") }}'], monat),
        1
    ) as periode,
    try_cast(antall as integer) as antall
from (
    select aar, {{ months | join(', ') }}
    from {{ source_relation }}
    where row_type = 'total'
) as src
unpivot (antall for monat in ({{ months | join(', ') }}))
{% endmacro %}
