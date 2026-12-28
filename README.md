# The Labour Market in Your Area

## Result

![alt text](image.png)
![alt text](image-1.png)

## Problem statement
What does the labour market look like in a selected county or
municipality, and how is it developing over time?

## Target audience
Public sector employees, consultants and others who need a quick
overview of the local labour market.

## Use cases
The user selects a county or municipality and can:

1. see the number of fully unemployed people
2. see the number of newly advertised vacancies (county level)
3. follow trends in unemployment and vacancies over time
4. compare occupational groups with many unemployed and many vacancies

## Key metric
**Fully unemployed per new vacancy** = number of fully unemployed /
number of new vacancies in the same month and county.

## Data sources

Monthly statistics from Nav, the Norwegian Labour and Welfare
Administration, exported to CSV.

| File | Content | Source |
|---|---|---|
| `nav_ledige/2026/fylke_kommune.csv` | Fully unemployed by county and municipality, Jan–Nov 2026 | [Hovedtall om arbeidsmarkedet](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/hovedtall-om-arbeidsmarkedet) |
| `nav_stillinger/2026/kommune.csv` | New vacancies by municipality, Jan–Nov 2026 | [Ledige stillinger](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |
| `nav_stillinger/2026/yrke.csv` | New vacancies by occupation, Jan–Nov 2026 | [Ledige stillinger](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |

Data retrieved: 27 December 2026.

## Licence

Source: Nav. Nav's statistics are open data licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

The data has been transformed, combined and aggregated in this project.
Nav is not responsible for these changes and does not endorse the project.

## Technology
Python (ingestion), DuckDB (storage), dbt (transformation and testing).

## Limitations
- The figures show new vacancies advertised in a month, not all
  vacancies open right now.
- Vacancy figures are shown at county level only. The metric is
  therefore not calculated for municipalities.
- Fully unemployed is a stock figure, while new vacancies are a flow.
- The figures do not show causal relationships.

## Status
Under development.