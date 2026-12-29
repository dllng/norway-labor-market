"""Dashboard on top of the dbt marts. Business logic belongs in dbt."""

import subprocess
import sys
from pathlib import Path

import altair as alt
import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse.duckdb"
ALL = "Hele fylket"
NORWAY = "Hele Norge"

st.set_page_config(page_title="Arbeidsmarkedet i ditt område", layout="wide")


@st.cache_resource(show_spinner="Bygger databasen ...")
def ensure_database():
    """Build the database on hosts that start from a fresh or updated clone."""
    inputs = [*ROOT.glob("data/excel/*.xlsx"), *ROOT.glob("src/**/*.py"),
              *ROOT.glob("dbt/models/**/*.*"), *ROOT.glob("dbt/seeds/*.csv")]
    newest = max(path.stat().st_mtime for path in inputs)
    if not DB_PATH.exists() or DB_PATH.stat().st_mtime < newest:
        subprocess.run([sys.executable, str(ROOT / "run_pipeline.py")],
                       check=True)


def query(sql, params=None):
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(sql, params or []).df()


def number(value, decimals=0):
    """Format a figure; missing or suppressed values are shown as a dash."""
    if pd.isna(value):
        return "–"
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


ensure_database()

st.title("Arbeidsmarkedet i ditt område")

fylker = query("select distinct fylke_navn from fct_arbeidsmarked_fylke "
               "order by 1")["fylke_navn"]
left, middle, right = st.columns(3)
fylke = left.selectbox("Fylke", [NORWAY, *fylker])
kommuner = query("select kommune_navn from dim_kommune where fylke_navn = ? "
                 "order by 1", [fylke])["kommune_navn"]
kommune = middle.selectbox("Kommune", [ALL, *kommuner],
                           disabled=fylke == NORWAY)
years = query("select distinct year(periode) as aar "
              "from fct_arbeidsmarked_fylke order by 1 desc")["aar"]
year = int(right.selectbox("År", years))  # newest year is preselected

if fylke == NORWAY:
    data = query("""
        select periode, helt_ledige, nye_stillinger, ledige_per_stilling,
               0 as antall_undertrykt
        from fct_arbeidsmarked_norge
        where year(periode) = ? order by periode""", [year])
elif kommune == ALL:
    data = query("""
        select periode, helt_ledige, nye_stillinger, ledige_per_stilling,
               antall_undertrykt
        from fct_arbeidsmarked_fylke
        where fylke_navn = ? and year(periode) = ?
        order by periode""", [fylke, year])
else:
    data = query("""
        select f.periode, f.helt_ledige, f.nye_stillinger,
               f.ledige_per_stilling, f.er_undertrykt::int as antall_undertrykt
        from fct_arbeidsmarked_kommune as f
        join dim_kommune as d using (kommune_nr)
        where d.fylke_navn = ? and d.kommune_navn = ?
          and year(f.periode) = ?
        order by periode""", [fylke, kommune, year])

if data.empty:
    st.info("Ingen data for dette valget.")
else:
    latest = data.iloc[-1]
    if year == 2025:
        st.info("April–juli 2025: Nav innførte nytt arbeidssøkerregister. "
                "Ledighetstallene er ikke direkte sammenlignbare.")
    if fylke == NORWAY:
        # Unemployment is a stock (average it), vacancies are a flow (sum).
        st.subheader(f"Hele Norge i {year} ({len(data)} måneder)")
        x, y = st.columns(2)
        x.metric("Helt ledige, snitt per måned",
                 number(data.helt_ledige.mean()))
        y.metric("Nye stillinger, sum", number(data.nye_stillinger.sum()))
    st.subheader(f"Siste måned: {latest.periode:%m.%Y}")
    a, b, c = st.columns(3)
    a.metric("Helt ledige", number(latest.helt_ledige))
    b.metric("Nye stillinger", number(latest.nye_stillinger))
    c.metric("Ledige per ny stilling", number(latest.ledige_per_stilling, 1))

    if data.antall_undertrykt.sum() > 0:
        st.warning("Noen verdier er skjult av personvernhensyn og vises ikke "
                   "eller mangler i summene.")

    st.subheader("Utvikling")
    months = ["jan", "feb", "mar", "apr", "mai", "jun",
              "jul", "aug", "sep", "okt", "nov", "des"]
    trend = data.rename(columns={"helt_ledige": "Helt ledige",
                                 "nye_stillinger": "Nye stillinger"})
    trend["Måned"] = [months[d.month - 1] for d in trend.periode]
    long = trend.melt("Måned", ["Helt ledige", "Nye stillinger"],
                      var_name="Serie", value_name="Antall")
    # A text axis gives exactly one label per month, in calendar order.
    st.altair_chart(
        alt.Chart(long).mark_line(point=True).encode(
            x=alt.X("Måned:N", sort=months, title=None,
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Antall:Q", title=None),
            color=alt.Color("Serie:N", title=None,
                            legend=alt.Legend(orient="bottom")),
        ))

st.subheader(f"Yrker med flest nye stillinger i {year} (hele Norge, "
             "siste måned)")
yrker = query("""
    select yrkesgruppe, nye_stillinger
    from fct_stillinger_yrke
    where periode = (select max(periode) from fct_stillinger_yrke
                     where year(periode) = ?)
    order by nye_stillinger desc limit 10""", [year])
st.bar_chart(yrker, x="yrkesgruppe", y="nye_stillinger", horizontal=True,
             sort="-nye_stillinger", x_label="Nye stillinger", y_label="")

st.caption(
    "Kilde: Nav (CC BY 4.0), bearbeidet i dette prosjektet. Helt ledige er en "
    "beholdning, nye stillinger er en tilgang i måneden. Pendling gjør tallene "
    "for små kommuner usikre."
)