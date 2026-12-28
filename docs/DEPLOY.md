# Oppsett

## Lokalt
    pip install -r requirements-dev.txt
    python run_pipeline.py
    streamlit run app/streamlit_app.py

## Docker
    docker build -t labour-market .
    docker run --rm -p 8501:8501 labour-market
Dann: http://localhost:8501

## Beskytt main (GitHub)
Settings > Rules > Rulesets > New branch ruleset, target: default branch.
Aktiver "Require a pull request before merging" og
"Require status checks to pass" med sjekkene `pipeline` og `docker`.
(Sjekkene kan velges etter at CI har kjørt én gang.)

## CD (Streamlit Community Cloud)
share.streamlit.io > Create app > velg repoet, branch `main`,
fil `app/streamlit_app.py`, Python 3.12.
Hver merge til main publiseres automatisk.
