import json
import os
from urllib import error, request

import streamlit as st


FLASK_AUTH_BASE_URL = os.environ.get("FLASK_AUTH_BASE_URL", "http://127.0.0.1:5000")


def _query_token():
    if hasattr(st, "query_params"):
        token = st.query_params.get("token", "")
    else:
        token = st.experimental_get_query_params().get("token", [""])[0]

    if isinstance(token, list):
        token = token[0] if token else ""

    return (token or "").strip()


def _request_json(path, payload=None, method="GET"):
    url = FLASK_AUTH_BASE_URL.rstrip("/") + path
    data = None
    headers = {"Accept": "application/json"}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = request.Request(url, data=data, headers=headers, method=method)

    try:
        with request.urlopen(req, timeout=5) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            return json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            return {"message": raw or exc.reason}
    except Exception as exc:
        return {"message": str(exc)}


def _redirect(url):
    st.markdown(f'<meta http-equiv="refresh" content="0; url={url}">', unsafe_allow_html=True)
    st.stop()


def clear_auth_state():
    for key in ["auth_token", "auth_username", "auth_name", "joined_date"]:
        st.session_state.pop(key, None)


def require_flask_auth():
    token = st.session_state.get("auth_token") or _query_token()
    if not token:
        clear_auth_state()
        _redirect(f"{FLASK_AUTH_BASE_URL}/")

    result = _request_json("/api/validate-token", {"token": token}, method="POST")
    if not result.get("valid"):
        clear_auth_state()
        _redirect(f"{FLASK_AUTH_BASE_URL}/")

    auth_context = {
        "token": token,
        "username": result.get("username") or "user",
        "name": result.get("name") or result.get("username") or "User",
        "joined_date": result.get("joined_date") or "2026",
        "mode": result.get("mode") or "user",
    }

    st.session_state.update(
        auth_token=auth_context["token"],
        auth_username=auth_context["username"],
        auth_name=auth_context["name"],
        joined_date=auth_context["joined_date"],
    )
    return auth_context


def sign_out_flask_auth():
    token = st.session_state.get("auth_token") or _query_token()
    if token:
        _request_json("/api/logout", {"token": token}, method="POST")
    clear_auth_state()
    _redirect(f"{FLASK_AUTH_BASE_URL}/")