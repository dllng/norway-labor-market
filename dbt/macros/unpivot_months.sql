{#- Turns the twelve month columns into rows (periode, value).
    Empty months are dropped by UNPIVOT. -#}
{% macro unpivot_months(source_relation, id_columns, value_name) %}
{%- set months = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli',
                  'august', 'september', 'oktober', 'november', 'desember'] -%}
select
    {{ id_columns | join(', ') }},
    make_date(
        cast(aar as integer),
        list_position(['{{ months | join("', '") }}'], monat),
        1
    ) as periode,
    {{ value_name }}
from (
    select {{ id_columns | join(', ') }}, aar, {{ months | join(', ') }}
    from {{ source_relation }}
    where row_type = 'detail'
) as src
unpivot (
    {{ value_name }} for monat in ({{ months | join(', ') }})
)
{% endmacro %}
