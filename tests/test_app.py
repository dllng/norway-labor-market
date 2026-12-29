"""Smoke test: the dashboard renders against the built database."""

from streamlit.testing.v1 import AppTest


def test_app_renders_and_filters():
    app = AppTest.from_file("../app/streamlit_app.py", default_timeout=300).run()
    assert not app.exception
    assert len(app.metric) == 5  # national view: 2 yearly + 3 monthly

    app.selectbox[0].select(app.selectbox[0].options[1]).run()
    assert len(app.metric) == 3

    # second option is the first municipality in the county
    municipality = app.selectbox[1]
    municipality.select(municipality.options[1]).run()
    assert not app.exception
