# Arbeidsmarkedet i ditt område

## Problemstilling
**Hvordan ser arbeidsmarkedet ut i Norge, et valgt fylke eller en valgt kommune, og hvordan utvikler det seg over tid?**

## Oversikt over dashbordet

**Dashbord**: [Arbeidsmarkedet i ditt område](https://norway-labor-market.streamlit.app/#arbeidsmarkedet-i-ditt-omrade)

> **Merk:** Streamlit Community Cloud setter apper i dvale etter rundt 12 timer uten aktivitet for å spare ressurser. Hvis dashbordet er i dvale, klikker du bare på **«Yes, get this app back up!»** og venter noen sekunder til det starter opp igjen.

![alt text](images/dashboard.png)

## Hovedfunn
📅 Starten vs. slutten av året: I 2026 ble det registrert 80 % flere (1,8x) nye stillingsutlysninger i januar enn i november. I 2025 ble det registrert 140 % flere (2,4x) nye stillingsutlysninger i januar enn i november.

📉 Registrert arbeidsledighet: Mellom januar og november 2026 gikk antallet registrerte helt ledige ned med nesten 10 000 personer.

📍 Regionalt forholdstall (ledige per ny stilling): I 2026 ble de laveste forholdstallene på fylkesnivå registrert på Svalbard (0,5) og i Troms (0,8), mens de høyeste forholdstallene ble registrert i Akershus (2,9) og Østfold (2,9).

🔄 Sammenligning av yrkesgrupper: Mot slutten av 2026 var antallet nye stillingsutlysninger innen IT-yrker omtrent 29 % lavere (1,4x færre) sammenlignet med året før, mens utlysningene innen helse og omsorg var 20 % høyere (1,2x flere).

📊 Sammenligning av juni–juli (2025 vs. 2026): Mellom juni og juli 2026 falt antallet nye stillingsutlysninger med 43,2 %, og lå 31,3 % under nivået i juli 2025. I den samme juni–juli-perioden i 2025 økte utlysningene med 14,9 %.

## Målgruppe
Ansatte i offentlig sektor, konsulenter og andre som trenger en rask oversikt over det lokale arbeidsmarkedet.

## Bruksområder
Brukeren velger Norge, et fylke eller en kommune, samt et år, og kan:

1. se årstall for Norge (gjennomsnittlig ledighet, total tilgang på ledige stillinger)
2. se antallet registrerte helt ledige
3. se antallet nye utlyste stillinger
4. følge den månedlige utviklingen innenfor det valgte året
5. se de ti yrkesgruppene med flest nye stillinger (nasjonalt nivå)

## Nøkkeltall
**Helt ledige per ny stilling** = antall helt ledige / antall nye stillinger i samme måned og område.

**Helt ledige** er personer som er registrert hos Nav som arbeidssøkere, som er tilgjengelige for arbeid og har vært uten arbeid de siste to ukene. Helt permitterte er inkludert.

## Arkitektur

```mermaid
flowchart TD
    nav[Nav-statistikk<br/>Excel-filer] --> extract[Extract<br/>Python]
    extract --> csv[(Rå CSV)]
    csv --> load[Load<br/>Python]
    load --> raw[(DuckDB<br/>raw)]

    subgraph dbt [dbt: transformering og testing]
        staging[Staging] --> marts[(Marts)]
    end

    raw --> staging
    marts --> app[Streamlit-dashbord]

    ci[GitHub Actions] -. sjekker pipeline, tester<br/>og Docker-build .-> dbt
    docker[Docker] -. pakker pipeline<br/>og dashbord .-> app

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

## Teknologi
- Python: uthenting og innlasting (extraction og ingestion)
- DuckDB: lagring
- dbt: transformering og datatester
- Streamlit: dashbord
- Docker: reproduserbart kjøremiljø
- GitHub Actions: pipeline, tester og Docker-build ved hver pull request

## Kom i gang
Kjør kommandoene fra prosjektets rotmappe (Python 3.12).

```bash
pip install -r requirements-dev.txt
python run_pipeline.py
streamlit run app/streamlit_app.py
```

Kjør testene etter at pipelinen er kjørt:

```bash
python -m pytest tests
```

Med Docker, åpne deretter http://localhost:8501:

```bash
docker build -t labour-market .
docker run --rm -p 8501:8501 labour-market
```

## Prosjektstruktur

| Mappe | Innhold |
|---|---|
| `data/excel/` | Originale Nav-filer (versjonert) |
| `src/ingest/` | Skript for uthenting og innlasting |
| `dbt/` | Modeller, seed, makroer og tester |
| `app/` | Streamlit-dashbord |
| `tests/` | Smoke-test for dashbordet |
| `.github/workflows/` | CI-arbeidsflyt |

## Datakilder
Månedlig statistikk fra Nav (Arbeids- og velferdsetaten).

| Nav-tabell | Innhold | 2025 (jan–des) | 2026 (jan–nov) |
|---|---|---|---|
| HL060 | Helt ledige etter fylke og kommune | [Arkiv 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-helt-ledige.2025) | [Gjeldende](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/helt-ledige) |
| STIL030 | Tilgang på ledige stillinger etter fylke og kommune | [Arkiv 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-ledige-stillinger.2025) | [Gjeldende](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |
| STIL040 | Tilgang på ledige stillinger etter yrke | [Arkiv 2025](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/relatert-informasjon/arkiv-ledige-stillinger.2025) | [Gjeldende](https://www.nav.no/no/nav-og-samfunn/statistikk/arbeidssokere-og-stillinger-statistikk/ledige-stillinger) |

Data hentet: desember 2026.

## Lisens
Kilde: Nav. Navs statistikk er åpne data lisensiert under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Dataene er transformert, kombinert og aggregert i dette prosjektet.
Nav er ikke ansvarlig for disse endringene og går ikke god for prosjektet.

## Begrensninger
- Ledige stillinger er nye utlysninger i løpet av en måned, ikke alle stillinger som er ledige akkurat nå.
- Arbeidsledighet er et beholdningstall (stock), mens nye stillinger er et strømningstall (flow).
- Yrkesfordelte tall er kun tilgjengelige på nasjonalt nivå.
- Små tall er prikket (undertrykt) av Nav av personvernhensyn, slik at enkelte fylkessummer er for lave.
- Helt ledige telles etter bosted, mens ledige stillinger telles etter arbeidssted. Pendling gjør forholdstallet usikkert for små kommuner.
- Stillingsstatistikken dekker ikke hele arbeidsmarkedet. Uformelle stillinger, som besettes gjennom personlige nettverk, mangler.
- Navs dokumentasjon, så langt den er sjekket, sier ikke om annonser fra FINN.no, LinkedIn eller andre enkeltplattformer er inkludert.
- Nav justerer antallet stillinger i enkelte annonser (for eksempel svært store annonser eller duplikater).
- April–juli 2025: Et nytt arbeidssøkerregister hos Nav førte til et brudd i ledighetsstatistikken. Sammenlign 2025 og 2026 med varsomhet.
- Tallene viser ikke årsakssammenhenger.

## Status
Første versjon fungerer.

## Videre arbeid
### Løsning for inaktivitet i Streamlit
Streamlit-apper går i dvale for å spare ressurser når ingen åpner dem (for eksempel setter Streamlit Community Cloud apper i dvale etter rundt 12 timer uten aktivitet, ned fra tidligere vinduer på flere dager).
- Innlegg på forumet https://discuss.streamlit.io/: [Web-apps keeps on sleeping after 30 minutes or a day of inactivity](https://discuss.streamlit.io/t/web-apps-keeps-on-sleeping-after-30-minutes-or-a-day-of-inactivity/97350)
