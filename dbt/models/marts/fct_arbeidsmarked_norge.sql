-- National figures per month, taken from Nav's own total rows. Summing
-- municipalities would miss "Ukjent" and suppressed values.
with ledige as (
    select periode, sum(antall) as helt_ledige
    from ({{ unpivot_total(source('raw', 'ledige_kommune')) }}) as t
    group by periode
),

stillinger as (
    select periode, antall as nye_stillinger
    from ({{ unpivot_total(source('raw', 'stillinger_kommune')) }}) as t
)

select
    periode,
    l.helt_ledige,
    s.nye_stillinger,
    l.helt_ledige / nullif(s.nye_stillinger, 0) as ledige_per_stilling
from ledige as l
full outer join stillinger as s using (periode)
