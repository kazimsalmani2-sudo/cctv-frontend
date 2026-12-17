"""Single-operator access to the local Streamlit dashboard."""
import hashlib
import hmac
import json
from pathlib import Path
import secrets

import streamlit as st

ACCOUNT = Path(__file__).resolve().parents[1] / "data" / "operator.json"


def _digest(password, salt):
    return hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt),
                          n=2**15, r=8, p=3, maxmem=64*1024**2).hex()


def require_login():
    if st.session_state.get("vp_user"):
        return
    setup = not ACCOUNT.exists()
    with st.container(width=440):
        st.title("VisionPulse")
        st.subheader("Create local operator" if setup else "Sign in")
        st.caption("This account is for the local dashboard on this computer.")
        with st.form("operator_login", clear_on_submit=True):
            name = st.text_input("Operator name", max_chars=64).strip()
            password = st.text_input("Password", type="password", max_chars=256)
            if setup:
                confirm = st.text_input("Confirm password", type="password", max_chars=256)
            submitted = st.form_submit_button("Create account" if setup else "Sign in",
                                               type="primary", width="stretch")
        if not submitted:
            st.stop()
        try:
            if setup:
                if not name or len(password) < 12 or password != confirm:
                    st.error("Enter a name and matching passwords of at least 12 characters.")
                    st.stop()
                salt = secrets.token_hex(16)
                account = dict(name=name, salt=salt, digest=_digest(password, salt))
                ACCOUNT.parent.mkdir(parents=True, exist_ok=True)
                with ACCOUNT.open("x", encoding="utf8") as file:
                    json.dump(account, file)
            else:
                account = json.loads(ACCOUNT.read_text(encoding="utf8"))
                valid = hmac.compare_digest(_digest(password, account["salt"]), account["digest"])
                if not valid or name != account["name"]:
                    st.error("Incorrect operator name or password.")
                    st.stop()
        except (OSError, ValueError, KeyError, TypeError):
            st.error("Unable to access the local operator account. Check the account file and retry.")
            st.stop()
        st.session_state["vp_user"] = {"name": name}
        st.rerun()


def profile_page():
    st.header("My profile")
    st.text(st.session_state["vp_user"]["name"])
    st.caption("Local operator · VisionPulse")
    if st.button("Back to dashboard"):
        st.session_state.pop("vp_profile_open", None)
        st.rerun()


def logout():
    st.session_state.clear()
    st.rerun()
