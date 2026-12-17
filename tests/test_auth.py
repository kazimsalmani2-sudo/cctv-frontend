import secrets
from pathlib import Path

from streamlit.testing.v1 import AppTest

from frontend import auth


def test_local_operator(tmp_path, monkeypatch):
    path = tmp_path / "operator.json"
    monkeypatch.setattr(auth, "ACCOUNT", path)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
    password = secrets.token_hex(16)
    app.run()
    assert len(app.text_input) == 3
    app.text_input[0].set_value("Operator")
    app.text_input[1].set_value(password)
    app.text_input[2].set_value(password)
    app.button[0].click().run()
    assert not app.exception and password not in path.read_text()
    assert app.session_state["vp_user"]["name"] == "Operator"
    app.button(key="operator_logout").click().run()
    assert "vp_user" not in app.session_state
    app.text_input[0].set_value("Operator")
    app.text_input[1].set_value("wrong")
    app.button[0].click().run()
    assert app.error and "vp_user" not in app.session_state
    app.text_input[0].set_value("Operator")
    app.text_input[1].set_value(password)
    app.button[0].click().run()
    assert not app.exception and app.session_state["vp_user"]["name"] == "Operator"
