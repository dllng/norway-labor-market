# The Labour Market in Your Area

## Result

![alt text](images/dashboard.png)

## Problem statement
What does the labour market look like in Norway, a selected county or
municipality, and how does it develop over time?

## Target audience
Public sector employees, consultants and others who need a quick
overview of the local labour market.

## Use cases
The user selects Norway, a county or a municipality, and a year, and can:

1. see yearly figures for Norway (average unemployment, total vacancies)
2. see the number of registered fully unemployed people
2. see the number of newly advertised vacancies
3. follow the monthly trend within the selected year
5. see the ten occupation groups with most new vacancies (national level)

## Key metric
**Fully unemployed per new vacancy** = number of fully unemployed /
number of new vacancies in the same month and area.

**Fully unemployed** are people registered with Nav as job seekers who are
available for work and have been without work for the last two weeks.
Fully laid-off workers are included.

## Architecture

```mermaid
flowchart TD
    nav[Nav statistics<br/>Excel files] --> extract[Extract<br/>Python]
    extract --> csv[(Raw CSV)]
    csv --> load[Load<br/>Python]
    load --> raw[(DuckDB<br/>raw)]

    subgraph dbt [dbt: transform and test]
        staging[Staging] --> marts[(Marts)]
    end

    raw --> staging
    marts --> app[Streamlit dashboard]

    ci[GitHub Actions] -. checks pipeline, tests<br/>and Docker build .-> dbt
    docker[Docker] -. packages pipeline<br/>and dashboard .-> app

    classDef source fill:#fde68a,stroke:#d97706,color:#1f2937
    classDef python fill:#bfdbfe,stroke:#2563eb,color:#1f2937
    classDef storage fill:#ddd6fe,stroke:#7c3aed,color:#1f2937
    classDef transform fill:#99f6e4,stroke:#0d9488,color:#1f2937
    classDef output fill:#fbcfe8,stroke:#db2777,color:#1f2937
    classDef ops fill:#e5e7eb,stroke:#6b7280,color:#1f2937

    class nav source
    class extract,load python
    class csv,raw storage
    class staging,marts transform
    class app output
    class ci,docker ops

    style dbt fill:#f0fdfa,stroke:#0d9488,color:#0f766e
```

## Technology
- Python: extraction and ingestion
- DuckDB: storage
- dbt: transformation and data tests
- Streamlit: dashboard
- Docker: reproducible runtime
- GitHub Actions: pipeline, tests and Docker build on every pull request

## Getting started
Run the commands from the project root (Python 3.12).

```bash
pip install -r requirements-dev.txt
python run_pipeline.py
streamlit run app/streamlit_app.py
```

Run the tests after the pipeline:

```bash
python -m pytest tests
```

With Docker, then open http://localhost:8501:

```bash
docker build -t labour-market .
docker run --rm -p 8501:8501 labour-market
```

## Project structure
| Folder | Content |
|---|---|
| `data/excel/` | Original Nav files (versioned) |
| `src/ingest/` | Extraction and loading scripts |
| `dbt/` | Models, seed, macros and tests |
| `app/` | Streamlit dashboard |
| `tests/` | Dashboard smoke test |
| `.github/workflows/` | CI workflow |

## Data sources
Monthly statistics from Nav, the Norwegian Labour and Welfare
Administration.

| Nav table | Content | 2025 (Jan–Dec) | 2026 (Jan–Nov) |
|---|---|---|---|
| HL060 | Fully unemployed by county and municipality | [Archive 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-helt-ledige.2025) | [Current](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/helt-ledige) |
| STIL030 | New vacancies by county and municipality | [Archive 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-ledige-stillinger.2025) | [Current](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |
| STIL040 | New vacancies by occupation | [Archive 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-ledige-stillinger.2025) | [Current](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |

Data retrieved: December 2026.

## Licence
Source: Nav. Nav's statistics are open data licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

The data has been transformed, combined and aggregated in this project.
Nav is not responsible for these changes and does not endorse the project.

## Limitations
- Vacancies are new advertisements in a month, not all vacancies open
  right now.
- Unemployment is a stock figure, new vacancies are a flow.
- Occupation figures are available at national level only.
- Small values are suppressed by Nav, so some county sums are too low.
- Unemployed are counted by residence, vacancies by workplace. Commuting
  makes the metric uncertain for small municipalities.
- The vacancy statistics do not cover the whole job market. Informal
  openings, such as those filled through personal networks, are missing.
- Nav's documentation, as far as checked, does not say whether ads from
  FINN.no, LinkedIn or other individual platforms are included.
- Nav adjusts the number of positions in some ads (for example, very
  large or duplicate ads).
- April–July 2025: a new job seeker register at Nav caused a break in the
  unemployment statistics. Compare 2025 and 2026 with caution.
- The figures do not show causal relationships.

## Status
First version working. Planned: year-over-year comparison and automated
data retrieval.

## Lessons learned
- Excel exports need explicit parsing: title rows, stacked blocks and
  empty columns.
- Missing and suppressed values are not the same as zero.
- Nav's total rows are useful for reconciling results.
- Stock and flow figures must be interpreted differently.