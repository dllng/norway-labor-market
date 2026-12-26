# The Labour Market in Your Area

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

## Data
Monthly statistics from Nav[https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/hovedtall-om-arbeidsmarkedet], the Norwegian Labour and Welfare
Administration (CSV/Excel).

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