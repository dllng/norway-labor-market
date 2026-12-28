"""Dashboard on top of the dbt marts. Business logic belongs in dbt."""

import subprocess
import sys
from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse.duckdb"
ALL = "Hele fylket"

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
left, right = st.columns(2)
fylke = left.selectbox("Fylke", fylker)
kommuner = query("select kommune_navn from dim_kommune where fylke_navn = ? "
                 "order by 1", [fylke])["kommune_navn"]
kommune = right.selectbox("Kommune", [ALL, *kommuner])

if kommune == ALL:
    data = query("""
        select periode, helt_ledige, nye_stillinger, ledige_per_stilling,
               antall_undertrykt
        from fct_arbeidsmarked_fylke
        where fylke_navn = ? order by periode""", [fylke])
else:
    data = query("""
        select f.periode, f.helt_ledige, f.nye_stillinger,
               f.ledige_per_stilling, f.er_undertrykt::int as antall_undertrykt
        from fct_arbeidsmarked_kommune as f
        join dim_kommune as d using (kommune_nr)
        where d.fylke_navn = ? and d.kommune_navn = ?
        order by periode""", [fylke, kommune])

if data.empty:
    st.info("Ingen data for dette valget.")
else:
    latest = data.iloc[-1]
    st.subheader(f"Siste måned: {latest.periode:%m.%Y}")
    a, b, c = st.columns(3)
    a.metric("Helt ledige", number(latest.helt_ledige))
    b.metric("Nye stillinger", number(latest.nye_stillinger))
    c.metric("Ledige per ny stilling", number(latest.ledige_per_stilling, 1))

    if data.antall_undertrykt.sum() > 0:
        st.warning("Noen verdier er skjult av personvernhensyn og vises ikke "
                   "eller mangler i summene.")

    st.subheader("Utvikling")
    trend = data.set_index("periode")[["helt_ledige", "nye_stillinger"]]
    st.line_chart(trend.rename(columns={"helt_ledige": "Helt ledige",
                                        "nye_stillinger": "Nye stillinger"}))

st.subheader("Yrker med flest nye stillinger (hele Norge)")
yrker = query("""
    select yrkesgruppe, nye_stillinger
    from fct_stillinger_yrke
    where periode = (select max(periode) from fct_stillinger_yrke)
    order by nye_stillinger desc limit 10""")
st.bar_chart(yrker, x="yrkesgruppe", y="nye_stillinger", horizontal=True,
             sort="-nye_stillinger", x_label="Nye stillinger", y_label="")

st.caption(
    "Kilde: Nav (CC BY 4.0), bearbeidet i dette prosjektet. Helt ledige er en "
    "beholdning, nye stillinger er en tilgang i måneden. Pendling gjør tallene "
    "for små kommuner usikre."
)
