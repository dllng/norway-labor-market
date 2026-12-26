# Arbeidsmarkedet i ditt område

## Problemstilling
Hvordan ser arbeidsmarkedet ut i et valgt fylke eller en kommune, 
og hvordan utvikler det seg over tid?

## Målgruppe
Ansatte i offentlig sektor, rådgivere og andre som trenger
en rask oversikt over det lokale arbeidsmarkedet.

## Brukstilfeller
Brukeren velger et fylke eller en kommune og kan:

1. se antall helt ledige
2. se antall nye utlyste stillinger (på fylkesnivå)
3. følge utviklingen i ledighet og stillinger over tid
4. sammenligne yrkesgrupper med mange ledige og mange stillinger

## Nøkkeltall
**Helt ledige per ny stilling** = antall helt ledige / antall nye stillinger
i samme måned og fylke.

## Data
Månedlig statistikk fra Nav (CSV/Excel).

## Teknologi
Python (innlasting), DuckDB (lagring), dbt (transformasjon og testing).

## Avgrensninger
- Tallene viser nye utlyste stillinger i en måned, ikke alle ledige
  stillinger akkurat nå.
- Stillingstall vises kun på fylkesnivå. Nøkkeltallet beregnes derfor
  ikke for kommuner.
- Helt ledige er en beholdning, mens nye stillinger er en tilgang.
- Tallene viser ikke årsakssammenhenger.

## Status
Under utvikling.