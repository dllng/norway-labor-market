# The Labour Market in Your Area

**Norwegian version:** A Norwegian (Bokmål) version of this documentation is available in [README_NO.md](README_NO.md).
## Problem statement
**What does the labour market look like in Norway, a selected county or
municipality, and how does it develop over time?**

## Dashboard overview

**Dashboard**: [Arbeidsmarkedet i ditt omrade](https://norway-labor-market.streamlit.app/#arbeidsmarkedet-i-ditt-omrade)

> **Note:** Streamlit Community Cloud puts apps to sleep after about 12 hours of inactivity to save resources. If the dashboard is asleep, simply click **"Yes, get this app back up!"** and wait a few seconds for it to wake up.

![alt text](images/dashboard.png)

## Key findings
📅 Start vs. end of year: In 2026, January recorded 80% more (1.8x) new job postings than November. In 2025, January recorded 140% more (2.4x) new job postings than November.

📉 Registered unemployment: Between January and November 2026, the number of registered fully unemployed individuals decreased by nearly 10,000.

📍 Regional ratio (unemployed per new posting): In 2026, at the county level, the lowest ratios were recorded in Svalbard (0.5) and Troms (0.8), while the highest ratios were recorded in Akershus (2.9) and Østfold (2.9).

🔄 Occupation group comparison: By late 2026, new job postings in IT occupations were ~29% lower (1.4x fewer) compared to the previous year, while postings in healthcare were 20% higher (1.2x more).

📊 June–July comparison (2025 vs. 2026): Between June and July 2026, new job postings decreased by 43.2%, sitting 31.3% below July 2025. Over the same June–July period in 2025, postings increased by 14.9%.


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

## Begrensninger
- Ledige stillinger er nye utlysninger i løpet av en måned, ikke alle stillinger som er ledige akkurat nå. Navs dokumentasjon, så langt den er sjekket, sier ikke om annonser fra FINN.no, LinkedIn eller andre enkeltplattformer er inkludert.
- Små tall er prikket (undertrykt) av Nav av personvernhensyn, slik at enkelte fylkessummer er for lave.
- Helt ledige telles etter bosted, mens ledige stillinger telles etter arbeidssted. Pendling gjør forholdstallet usikkert for små kommuner.
- April–juli 2025: Et nytt arbeidssøkerregister hos Nav førte til et brudd i ledighetsstatistikken. Sammenlign 2025 og 2026 med varsomhet.

## Status
First version working.

## Future work
### Workaround for streamlit inactivity
Streamlit apps go to sleep to save resources when nobody opens them (for example, Streamlit Community Cloud has put apps to sleep after around 12 hours of inactivity, down from older multi-day windows).
- Community post on https://discuss.streamlit.io/: [Web-apps keeps on sleeping after 30 minutes or a day of inactivity](https://discuss.streamlit.io/t/web-apps-keeps-on-sleeping-after-30-minutes-or-a-day-of-inactivity/97350)
