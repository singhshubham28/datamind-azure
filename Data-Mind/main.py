import streamlit as st
import time
import base64
import io
import sys
from pathlib import Path
from datetime import datetime
from helper import (
    data as load_data,
    seconddata as load_second_data,
    match_elements,
    describe as describe_data,
    outliers as generate_outliers,
    drop_items,
    download_data,
    filter_data,
    num_filter_data,
    rename_columns,
    clear_image_cache,
    handling_missing_values,
    data_wrangling,
)
import pandas as pd
from convert_page import show_convert_page
from flask_auth import require_flask_auth, sign_out_flask_auth


# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataMind AI",
    page_icon="🔵",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/tHimanshu2003",
        "Report a bug": "https://github.com/tHimanshu2003",
        "About": "# DataMind AI — Smart Data Analyzer",
    },
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=DM+Mono:wght@400;500&display=swap');

html, [class*="css"] { font-family: 'DM Sans', sans-serif !important; }
.stApp { background: #f5f6fa !important; }
.stDeployButton, .stToolbar { visibility: hidden !important; }
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
.block-container { padding-top: 0 !important; padding-bottom: 2rem !important; }

.topbar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 24px; height: 56px;
  background: #ffffff; border-bottom: 1px solid #e5e7eb;
  margin: -1rem -1rem 0 -1rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.topbar-logo { display: flex; align-items: center; gap: 9px; }
.topbar-logo-icon { width: 32px; height: 32px; border-radius: 8px; overflow: hidden; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.topbar-logo-name { font-size: 1rem; font-weight: 700; color: #111827; letter-spacing: -0.02em; }
.topbar-right { display: flex; align-items: center; gap: 10px; }
.tb-icon-btn { width: 34px; height: 34px; border-radius: 8px; background: #f9fafb; border: 1px solid #e5e7eb; display: flex; align-items: center; justify-content: center; font-size: 14px; }
.tb-avatar { width: 34px; height: 34px; border-radius: 50%; background: linear-gradient(135deg,#2563eb,#7c3aed); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 0.68rem; font-weight: 700; border: 2px solid #dbeafe; }

[data-testid="stSidebar"] { background: #ffffff !important; border-right: 1px solid #e5e7eb !important; }
[data-testid="stSidebar"] .stMarkdown p { font-size: 0.72rem !important; color: #9ca3af !important; }
[data-testid="stSidebar"] .stButton > button { width: 100%; border-radius: 8px !important; font-size: 0.84rem !important; font-weight: 500 !important; background: transparent !important; color: #374151 !important; border: none !important; text-align: left !important; padding: 8px 12px !important; transition: all 0.15s !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSidebar"] .stButton > button:hover { background: #eff6ff !important; color: #2563eb !important; }

.hero-badge { display: inline-flex; align-items: center; gap: 5px; background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 100px; padding: 2px 9px; font-size: 0.65rem; font-weight: 600; color: #2563eb; margin-bottom: 8px; letter-spacing: 0.03em; }
.hero-badge-dot { width: 5px; height: 5px; border-radius: 50%; background: #2563eb; }
.hero-sub { font-size: 0.82rem; color: #6b7280; line-height: 1.6; margin-bottom: 12px; max-width: 420px; }
.hf-tag { font-family: 'DM Mono', monospace; font-size: 0.58rem; padding: 2px 8px; border-radius: 4px; background: #f3f4f6; border: 1px solid #e5e7eb; color: #6b7280; }
.hf-tag.blue { background: #eff6ff; border-color: #bfdbfe; color: #2563eb; }

.feat-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 14px; margin-bottom: 18px; }
.feat-card { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 20px 22px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); transition: all 0.2s; cursor: pointer; }
.feat-card:hover { box-shadow: 0 6px 20px rgba(37,99,235,0.1); border-color: #bfdbfe; transform: translateY(-2px); }
.feat-icon { width: 40px; height: 40px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 18px; margin-bottom: 11px; }
.feat-name { font-size: 0.9rem; font-weight: 700; color: #111827; margin-bottom: 4px; }
.feat-desc { font-size: 0.76rem; color: #6b7280; line-height: 1.6; margin-bottom: 13px; }
.feat-action { font-size: 0.76rem; font-weight: 600; color: #2563eb; }

.success-banner { display: flex; align-items: center; gap: 9px; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 10px 14px; margin: 12px 0; font-size: 0.82rem; color: #166534; }

.metric-card { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 14px 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); border-top: 3px solid var(--mc, #2563eb); }
.m-icon { width: 30px; height: 30px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 13px; margin-bottom: 8px; }
.m-val { font-family: 'DM Mono', monospace; font-size: 1.4rem; font-weight: 500; color: #111827; margin-bottom: 2px; }
.m-lbl { font-size: 0.7rem; color: #9ca3af; text-transform: uppercase; letter-spacing: 0.07em; }

.section-hdr { font-size: 0.82rem; font-weight: 700; color: #374151; padding: 9px 0; margin: 16px 0 10px; display: flex; align-items: center; gap: 8px; border-bottom: 2px solid #f3f4f6; }
.section-hdr::before { content: ''; width: 3px; height: 16px; border-radius: 2px; background: #2563eb; display: block; }

.insight-card { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; }
.insight-item { display: flex; align-items: center; gap: 10px; padding: 9px 12px; border-radius: 8px; background: #f9fafb; margin-bottom: 6px; font-size: 0.8rem; color: #374151; border: 1px solid #f3f4f6; }
.i-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

.file-info-table { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px; }
.fi-row { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid #f3f4f6; }
.fi-row:last-child { border-bottom: none; }
.fi-key { font-family: 'DM Mono', monospace; font-size: 0.63rem; color: #9ca3af; }
.fi-val { font-family: 'DM Mono', monospace; font-size: 0.63rem; font-weight: 500; color: #374151; }

.act-panel { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; overflow: hidden; }
.act-hdr { padding: 10px 14px; border-bottom: 1px solid #f3f4f6; font-size: 0.78rem; font-weight: 700; color: #374151; }
.act-item { display: flex; align-items: center; gap: 10px; padding: 9px 14px; border-bottom: 1px solid #f3f4f6; transition: background 0.15s; }
.act-item:last-child { border-bottom: none; }
.act-item:hover { background: #f9fafb; }
.act-wrap { width: 28px; height: 28px; border-radius: 7px; display: flex; align-items: center; justify-content: center; font-size: 12px; flex-shrink: 0; }
.act-title { font-size: 0.78rem; font-weight: 500; color: #374151; }
.act-sub { font-family: 'DM Mono', monospace; font-size: 0.6rem; color: #9ca3af; margin-top: 1px; }
.act-time { font-family: 'DM Mono', monospace; font-size: 0.58rem; color: #d1d5db; flex-shrink: 0; }

.stButton > button { border-radius: 8px !important; font-family: 'DM Sans', sans-serif !important; font-weight: 500 !important; font-size: 0.82rem !important; transition: all 0.18s !important; }
.stButton > button[kind="primary"] { background: #2563eb !important; border: none !important; color: #ffffff !important; }
.stButton > button[kind="primary"]:hover { background: #1d4ed8 !important; }
.stButton > button[kind="secondary"] { background: #ffffff !important; border: 1px solid #d1d5db !important; color: #374151 !important; }
.stButton > button[kind="secondary"]:hover { background: #eff6ff !important; border-color: #2563eb !important; color: #2563eb !important; }

[data-testid="stDataFrame"] { border-radius: 10px !important; overflow: hidden !important; }
[data-testid="stSelectbox"] > div > div, [data-testid="stTextInput"] > div > div > input { background: #ffffff !important; border: 1px solid #d1d5db !important; color: #374151 !important; border-radius: 8px !important; }
[data-testid="stMultiSelect"] > div { background: #ffffff !important; border: 1px solid #d1d5db !important; border-radius: 8px !important; }
[data-testid="stWidgetLabel"] p { color: #374151 !important; font-size: 0.8rem !important; font-weight: 500 !important; }

[data-testid="stTabs"] button[role="tab"] { color: #6b7280 !important; background: transparent !important; font-family: 'DM Sans', sans-serif !important; font-size: 0.8rem !important; font-weight: 500 !important; }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: #2563eb !important; font-weight: 700 !important; }

[data-testid="stFileUploader"] { background: transparent !important; border: none !important; margin: 0 !important; padding: 0 !important; }
[data-testid="stFileUploaderDropzone"] { background: #f9fafb !important; border: 1px solid #e5e7eb !important; border-top: none !important; border-bottom: none !important; border-radius: 0 !important; padding: 32px 24px !important; min-height: 140px !important; transition: border-color 0.2s, background 0.2s !important; margin: 0 !important; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: #2563eb !important; background: #eff6ff !important; }

.status-bar { height: 32px; background: #ffffff; border-top: 1px solid #e5e7eb; display: flex; align-items: center; padding: 0 20px; gap: 20px; margin: 2rem -1rem -2rem -1rem; font-size: 0.68rem; color: #9ca3af; }
.sb-item { display: flex; align-items: center; gap: 6px; }
.sb-dot { width: 5px; height: 5px; border-radius: 50%; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def _version_tuple(version_text):
    parts = str(version_text).split(".")
    parsed = []
    for p in parts[:3]:
        digits = "".join(ch for ch in p if ch.isdigit())
        parsed.append(int(digits) if digits else 0)
    while len(parsed) < 3:
        parsed.append(0)
    return tuple(parsed)


if not hasattr(st, "rerun") and hasattr(st, "experimental_rerun"):
    st.rerun = st.experimental_rerun

if _version_tuple(st.__version__) < (1, 30, 0):
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if py_ver == "3.9.7":
        st.warning(
            "Detected Python 3.9.7 with Streamlit "
            + st.__version__
            + ". Streamlit >=1.12.1 excludes Python 3.9.7. "
            "Upgrade Python to 3.9.8+ (recommended 3.10+) and reinstall requirements to use the latest Streamlit."
        )
    else:
        st.warning(
            "Detected old Streamlit "
            + st.__version__
            + ". Upgrade with: .\\venv\\Scripts\\python.exe -m pip install --upgrade streamlit"
        )


auth_context = require_flask_auth()


def _infer_file_type(uploaded_file):
    mime_type = (uploaded_file.type or "").strip().lower()
    if "/" in mime_type:
        return mime_type.split("/", 1)[1]
    return Path(uploaded_file.name).suffix.lower().lstrip(".")


def _normalized_separator(raw_separator):
    return None if raw_separator is None or not str(raw_separator).strip() else raw_separator


@st.cache_data(show_spinner=False)
def _load_dataset_cached(file_bytes, file_type, separator=None):
    return load_data(io.BytesIO(file_bytes), file_type, separator)


@st.cache_data(show_spinner=False)
def _load_second_dataset_cached(file_bytes, file_type, separator=None):
    return load_second_data(io.BytesIO(file_bytes), file_type=file_type, seperator=separator)


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def log_activity(icon, bg, title, sub):
    if "activity_log" not in st.session_state:
        st.session_state.activity_log = []
    now = datetime.now().strftime("%H:%M")
    st.session_state.activity_log.append({"icon": icon, "bg": bg, "title": title, "sub": sub, "time": now})


def render_topbar():
    st.markdown(
        '<div class="topbar">'
        '<div class="topbar-logo"><div class="topbar-logo-icon">'
        '<svg width="32" height="32" viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="80" height="80" rx="18" fill="#2563eb"/>'
        '<circle cx="40" cy="40" r="8" fill="white"/>'
        '<circle cx="20" cy="24" r="5" fill="white" opacity="0.9"/>'
        '<circle cx="60" cy="24" r="5" fill="white" opacity="0.9"/>'
        '<circle cx="18" cy="52" r="5" fill="white" opacity="0.7"/>'
        '<circle cx="62" cy="52" r="5" fill="white" opacity="0.7"/>'
        '<circle cx="40" cy="64" r="5" fill="white" opacity="0.85"/>'
        '<line x1="40" y1="40" x2="20" y2="24" stroke="white" stroke-width="1.8" opacity="0.5"/>'
        '<line x1="40" y1="40" x2="60" y2="24" stroke="white" stroke-width="1.8" opacity="0.5"/>'
        '<line x1="40" y1="40" x2="18" y2="52" stroke="white" stroke-width="1.8" opacity="0.5"/>'
        '<line x1="40" y1="40" x2="62" y2="52" stroke="white" stroke-width="1.8" opacity="0.5"/>'
        '<line x1="40" y1="40" x2="40" y2="64" stroke="white" stroke-width="1.8" opacity="0.5"/>'
        '</svg></div>'
        '<span class="topbar-logo-name" id="logo-type"></span></div>'
        '<div class="topbar-right">'
        '<div class="tb-icon-btn">🔔</div>'
        '<div class="tb-icon-btn">⚙️</div>'
        '<div class="tb-avatar">DM</div>'
        '</div></div>',
        unsafe_allow_html=True)
    st.markdown(
        '<style>#logo-type{display:inline-block;min-width:84px;}</style>'
        '<script type="text/plain" id="logo-type">DataMind</script>',
        unsafe_allow_html=True)


def render_sidebar():
    app_mode = st.session_state.get("app_mode", "📊  Data Analysis")

    st.sidebar.markdown(
        "<style>"
        ".sb-brand{font-size:1.35rem;font-weight:700;color:#111827;letter-spacing:-0.03em;"
        "padding:6px 4px 16px;border-bottom:1px solid #f1f5f9;margin-bottom:12px;"
        "display:flex;align-items:center;gap:11px;}"
        ".sb-logo{width:36px;height:36px;border-radius:10px;flex-shrink:0;overflow:hidden;display:flex;align-items:center;justify-content:center;}"
        "[data-testid='stSidebar'] .sb-nav > div > button{background:transparent!important;border:none!important;"
        "border-radius:8px!important;width:100%!important;padding:8px 10px!important;min-height:0!important;"
        "height:auto!important;text-align:left!important;font-size:0.84rem!important;font-weight:500!important;"
        "color:#374151!important;justify-content:flex-start!important;transition:all 0.12s!important;}"
        "[data-testid='stSidebar'] .sb-nav > div > button:hover{background:#f1f5f9!important;color:#111827!important;}"
        "[data-testid='stSidebar'] .sb-nav-active > div > button{background:#eff6ff!important;color:#1d4ed8!important;font-weight:600!important;}"
        "[data-testid='stSidebar'] .sb-nav-active > div > button:hover{background:#dbeafe!important;}"
        "</style>",
        unsafe_allow_html=True)

    logo_svg = (
        "<svg width='36' height='36' viewBox='0 0 80 80' xmlns='http://www.w3.org/2000/svg'>"
        "<rect width='80' height='80' rx='18' fill='#2563eb'/>"
        "<circle cx='40' cy='40' r='8' fill='white'/>"
        "<circle cx='20' cy='24' r='5' fill='white' opacity='0.9'/>"
        "<circle cx='60' cy='24' r='5' fill='white' opacity='0.9'/>"
        "<circle cx='18' cy='52' r='5' fill='white' opacity='0.7'/>"
        "<circle cx='62' cy='52' r='5' fill='white' opacity='0.7'/>"
        "<circle cx='40' cy='64' r='5' fill='white' opacity='0.85'/>"
        "<line x1='40' y1='40' x2='20' y2='24' stroke='white' stroke-width='1.8' opacity='0.5'/>"
        "<line x1='40' y1='40' x2='60' y2='24' stroke='white' stroke-width='1.8' opacity='0.5'/>"
        "<line x1='40' y1='40' x2='18' y2='52' stroke='white' stroke-width='1.8' opacity='0.5'/>"
        "<line x1='40' y1='40' x2='62' y2='52' stroke='white' stroke-width='1.8' opacity='0.5'/>"
        "<line x1='40' y1='40' x2='40' y2='64' stroke='white' stroke-width='1.8' opacity='0.5'/>"
        "</svg>"
    )

    st.sidebar.markdown(
        "<div class='sb-brand'><div class='sb-logo'>" + logo_svg + "</div><span>DataMind</span></div>",
        unsafe_allow_html=True)

    def nav_btn(label, key, active=False):
        cls = "sb-nav-active" if active else "sb-nav"
        st.sidebar.markdown("<div class='" + cls + "'>", unsafe_allow_html=True)
        clicked = st.sidebar.button(label, key=key, width="stretch")
        st.sidebar.markdown("</div>", unsafe_allow_html=True)
        return clicked

    if nav_btn("🏠  Home", "home_btn"):
        st.session_state["app_mode"] = "📊  Data Analysis"
        st.rerun()

    is_data = app_mode == "📊  Data Analysis"
    if nav_btn("📊  Data Analysis", "data_btn", active=is_data):
        st.session_state["app_mode"] = "📊  Data Analysis"
        st.rerun()

    is_conv = app_mode == "📄  File Converter"
    if nav_btn("📄  File Converter", "conv_btn", active=is_conv):
        st.session_state["app_mode"] = "📄  File Converter"
        st.rerun()

    st.sidebar.markdown("<div style='margin:18px 0 8px;padding-top:12px;border-top:1px solid #f1f5f9;'></div>", unsafe_allow_html=True)
    if st.sidebar.button("🚪 Logout", key="sidebar_logout", width="stretch"):
        sign_out_flask_auth()


def metric_card(icon, ibg, val, lbl, accent="#2563eb"):
    return (f"<div class='metric-card' style='--mc:{accent};'>"
            f"<div class='m-icon' style='background:{ibg};'>{icon}</div>"
            f"<div class='m-val'>{val}</div>"
            f"<div class='m-lbl'>{lbl}</div>"
            f"</div>")


def ai_insights_html(dataset, null_count, num_category, str_category):
    items = []
    if null_count == 0:
        items.append(("#22c55e", "✓ No missing values — clean dataset"))
    else:
        total_cells = max(dataset.shape[0] * dataset.shape[1], 1)
        pct = round(null_count / total_cells * 100, 1)
        items.append(("#f59e0b", f"⚠ {null_count} null values found ({pct}%)"))
    dup = dataset.duplicated().sum()
    if dup == 0:
        items.append(("#22c55e", "✓ No duplicate rows detected"))
    else:
        items.append(("#ef4444", f"✗ {dup} duplicate rows found"))
    if num_category:
        items.append(("#2563eb", f"~ {len(num_category)} numeric columns"))
    if str_category:
        items.append(("#7c3aed", f"~ {len(str_category)} categorical columns"))
    html = ("<div class='insight-card'>"
            "<div style='font-size:0.78rem;font-weight:700;color:#374151;margin-bottom:11px;'>AI Insights</div>")
    for col, txt in items[:4]:
        html += f"<div class='insight-item'><div class='i-dot' style='background:{col};'></div>{txt}</div>"
    return html + "</div>"


def render_activity_log():
    logs = st.session_state.get("activity_log", [])
    if not logs:
        return
    html = "<div class='act-panel'><div class='act-hdr'>Recent Activity</div>"
    for e in reversed(logs[-5:]):
        html += (
            "<div class='act-item'>"
            "<div class='act-wrap' style='background:" + e["bg"] + ";'>" + e["icon"] + "</div>"
            "<div style='flex:1;min-width:0;'>"
            "<div class='act-title'>" + e["title"] + "</div>"
            "<div class='act-sub'>" + e["sub"] + "</div>"
            "</div><div class='act-time'>" + e["time"] + "</div></div>")
    st.markdown(html + "</div>", unsafe_allow_html=True)


def render_hero():
    st.markdown("""
<style>
@keyframes tw-blink{0%,100%{opacity:1}50%{opacity:0}}
.hero{display:flex;align-items:center;justify-content:space-between;gap:28px;}
.hero-left{flex:1;min-width:0;}
.hero-title-typed{font-size:1.75rem;font-weight:800;line-height:1.2;letter-spacing:-0.03em;min-height:2.2rem;display:block;margin-bottom:10px;}
.tw-cursor{display:inline-block;width:2px;height:1.3rem;background:#2563eb;margin-left:2px;vertical-align:middle;border-radius:2px;animation:tw-blink 0.75s steps(1) infinite;}
.hero-stats-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;flex-shrink:0;width:196px;}
.hero-stat-cell{background:#f8faff;border:1px solid #e0e7ff;border-radius:10px;padding:12px 8px;text-align:center;transition:all 0.18s;}
.hero-stat-cell:hover{background:#eff6ff;border-color:#bfdbfe;transform:translateY(-1px);}
.hero-stat-val{font-family:'DM Mono',monospace;font-size:1.25rem;font-weight:700;line-height:1;}
.hero-stat-lbl{font-size:0.6rem;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-top:4px;}
</style>
<div class="hero">
  <div class="hero-left">
    <div class="hero-badge"><span class="hero-badge-dot"></span>AI-Powered Analytics</div>
    <span class="hero-title-typed"><span id="tw-typed" style="color:#2563eb;"></span><span class="tw-cursor"></span></span>
    <div class="hero-sub">Upload, analyze, visualize — All in one place</div>
    <div class="hero-formats">
      <span class="hf-tag blue">CSV</span><span class="hf-tag blue">XLSX</span>
      <span class="hf-tag">XLS</span><span class="hf-tag">TXT</span>
      <span class="hf-tag">ODS</span><span class="hf-tag">Max 200MB</span>
    </div>
  </div>
  <div class="hero-stats-grid">
    <div class="hero-stat-cell"><div class="hero-stat-val" style="color:#2563eb;">6+</div><div class="hero-stat-lbl">Formats</div></div>
    <div class="hero-stat-cell"><div class="hero-stat-val" style="color:#7c3aed;">12+</div><div class="hero-stat-lbl">Tools</div></div>
    <div class="hero-stat-cell"><div class="hero-stat-val" style="color:#0891b2;">AI</div><div class="hero-stat-lbl">Insights</div></div>
    <div class="hero-stat-cell"><div class="hero-stat-val" style="color:#16a34a;">100%</div><div class="hero-stat-lbl">No-Code</div></div>
  </div>
</div>""", unsafe_allow_html=True)
    st.markdown(
    '<div style="font-size:0.95rem;color:#2563eb;font-weight:700;letter-spacing:-0.01em;margin-top:4px;">'
    'Turn Data into Decisions.'
    '</div>',
    unsafe_allow_html=True)


def render_feature_cards():
    st.markdown('''<div class="feat-grid">
  <div class="feat-card"><div class="feat-icon" style="background:#eff6ff;">📊</div><div class="feat-name">Data Analysis</div><div class="feat-desc">Generate charts, stats and summaries instantly from any dataset.</div><span class="feat-action">→ Start</span></div>
  <div class="feat-card"><div class="feat-icon" style="background:#faf5ff;">🔄</div><div class="feat-name">File Converter</div><div class="feat-desc">Convert between formats — CSV, XLS, XLSX, ODS and more.</div><span class="feat-action">→ Convert</span></div>
  <div class="feat-card"><div class="feat-icon" style="background:#f0fdf4;">🧠</div><div class="feat-name">AI Insights</div><div class="feat-desc">Auto quality checks, null detection and column profiling.</div><span class="feat-action">→ Analyze</span></div>
</div>''', unsafe_allow_html=True)


def render_status_bar():
    st.markdown('''<div class="status-bar">
  <div class="sb-item"><div class="sb-dot" style="background:#22c55e;"></div>All systems nominal</div>
  <div class="sb-item"><div class="sb-dot" style="background:#2563eb;"></div>Active</div>
  <div class="sb-item"><div class="sb-dot" style="background:#7c3aed;"></div>v2.4</div>
  <div style="margin-left:auto;" class="sb-item">DataMind AI · © 2026</div>
</div>''', unsafe_allow_html=True)


# ─── INIT SESSION STATE ────────────────────────────────────────────────────────
for k, v in [
    ("activity_log", []),
    ("files_analyzed", 0),
    ("rows_processed", 0),
    ("charts_created", 0),
    ("app_mode", "📊  Data Analysis"),
    ("panel", None),
    ("selected_tools", []),
]:
    if k not in st.session_state:
        st.session_state[k] = v

st.session_state["username"] = auth_context["username"]
st.session_state["name"] = auth_context["name"]

# ─── RENDER SHELL ─────────────────────────────────────────────────────────────
render_topbar()
render_sidebar()

app_mode = st.session_state.get("app_mode", "📊  Data Analysis")

# ══════════════════════════════════════════════════════════════════════════════
# FILE CONVERTER
# ══════════════════════════════════════════════════════════════════════════════
if app_mode == "📄  File Converter":
    show_convert_page()

# ══════════════════════════════════════════════════════════════════════════════
# DATA ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
else:
    file_format_type = ["csv", "txt", "xls", "xlsx", "ods", "odt"]
    functions = [
        "Overview", "Outliers", "Drop Columns", "Drop Categorical Rows",
        "Drop Numeric Rows", "Rename Columns", "Display Plot",
        "Handling Missing Data", "Data Wrangling",
    ]
    excel_type = [
        "vnd.ms-excel",
        "vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "vnd.oasis.opendocument.spreadsheet",
        "vnd.oasis.opendocument.text",
    ]

    render_hero()
    render_feature_cards()

    st.markdown(
        '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:14px 14px 0 0;'
        'padding:12px 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #f3f4f6;">'
        '<span style="font-size:0.83rem;font-weight:700;color:#111827;">⬆ Upload Dataset</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;background:#f3f4f6;border:1px solid #e5e7eb;color:#6b7280;padding:2px 8px;border-radius:4px;">MAX 200MB</span>'
        '</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload your dataset", type=file_format_type,
        label_visibility="collapsed", key="center_uploader")

    st.markdown(
        '<div style="background:#fff;border:1px solid #e5e7eb;border-radius:0 0 14px 14px;border-top:none;'
        'padding:10px 20px 14px;display:flex;gap:6px;flex-wrap:wrap;margin-bottom:18px;">'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#eff6ff;border:1px solid #bfdbfe;color:#2563eb;">CSV</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#eff6ff;border:1px solid #bfdbfe;color:#2563eb;">XLSX</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#f3f4f6;border:1px solid #e5e7eb;color:#6b7280;">XLS</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#f3f4f6;border:1px solid #e5e7eb;color:#6b7280;">TXT</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#f3f4f6;border:1px solid #e5e7eb;color:#6b7280;">ODS</span>'
        '<span style="font-family:DM Mono,monospace;font-size:0.6rem;padding:3px 9px;border-radius:5px;background:#f3f4f6;border:1px solid #e5e7eb;color:#6b7280;">ODT</span>'
        '</div>', unsafe_allow_html=True)

    if uploaded_file is not None:
        file_type = _infer_file_type(uploaded_file)
        if file_type == "plain":
            _, cc, _ = st.columns([1, 2, 1])
            with cc:
                seperator = st.text_input("Data separator:", max_chars=5)
            dataset = _load_dataset_cached(uploaded_file.getvalue(), file_type, _normalized_separator(seperator))
        else:
            dataset = _load_dataset_cached(uploaded_file.getvalue(), file_type)

        if dataset is None:
            st.warning("Could not load the file yet. If this is a TXT file, enter a separator and press Enter.")
            st.stop()

        (dataset_description, shape, columns, num_category,
         str_category, null_values, dtypes, unique,
         str_category, column_with_null_values) = describe_data(dataset)

        null_count = int(null_values.sum()) if hasattr(null_values, "sum") else 0
        size_mb    = round((uploaded_file.size * 0.000977) * 0.000977, 3)
        dup_count  = int(dataset.duplicated().sum())

        fk = "logged_" + uploaded_file.name
        if not st.session_state.get(fk):
            st.session_state.files_analyzed += 1
            st.session_state.rows_processed += shape[0]
            st.session_state[fk] = True
            log_activity("📊", "rgba(37,99,235,0.1)",
                         "Analyzed " + uploaded_file.name,
                         str(shape[0]) + " rows · " + str(shape[1]) + " cols")

        st.markdown(
            f"<div class='success-banner'>✓ "
            f"<span><b>{uploaded_file.name}</b> · {shape[0]} rows · {shape[1]} cols · {size_mb} MB</span>"
            f"</div>", unsafe_allow_html=True)

        total_cells = shape[0] * shape[1]
        np_ = round(null_count / total_cells * 100, 1) if total_cells > 0 else 0
        ac  = "#ef4444" if null_count > 0 else "#22c55e"
        ib  = "#fef2f2" if null_count > 0 else "#f0fdf4"

        mc1, mc2, mc3, mc4 = st.columns(4)
        with mc1:
            st.markdown(metric_card("📋", "#eff6ff", str(shape[0]), "Total rows", "#2563eb"), unsafe_allow_html=True)
            if st.button("→ Preview data", key="open_preview", width="stretch", type="secondary"):
                st.session_state["panel"] = "preview" if st.session_state.get("panel") != "preview" else None
                st.rerun()
        with mc2:
            st.markdown(metric_card("🗂️", "#f0fdf4", str(shape[1]), "Columns", "#22c55e"), unsafe_allow_html=True)
            if st.button("→ Manage columns", key="open_columns", width="stretch", type="secondary"):
                st.session_state["panel"] = "columns" if st.session_state.get("panel") != "columns" else None
                st.rerun()
        with mc3:
            st.markdown(metric_card("⚠️", ib, str(null_count), f"Nulls ({np_}%)", ac), unsafe_allow_html=True)
            if st.button("→ Fix null values" if null_count > 0 else "✓ No nulls",
                         key="open_nulls", width="stretch", type="secondary", disabled=(null_count == 0)):
                st.session_state["panel"] = "nulls" if st.session_state.get("panel") != "nulls" else None
                st.rerun()
        with mc4:
            st.markdown(metric_card("💾", "#faf5ff", str(size_mb), "File size MB", "#7c3aed"), unsafe_allow_html=True)
            if st.button("→ Download clean", key="open_download", width="stretch", type="secondary"):
                st.session_state["panel"] = "download" if st.session_state.get("panel") != "download" else None
                st.rerun()

        active_panel = st.session_state.get("panel")

        # ── PREVIEW PANEL ──────────────────────────────────────────────────────
        if active_panel == "preview":
            st.markdown(
                "<div style='background:#fff;border:1px solid #e5e7eb;border-radius:12px;"
                "padding:18px 20px;margin:12px 0;box-shadow:0 2px 8px rgba(0,0,0,0.06);'>"
                "<div style='font-size:0.85rem;font-weight:700;color:#111827;margin-bottom:12px;'>📋 Data Preview</div>",
                unsafe_allow_html=True)
            st.dataframe(dataset.head(50), width="stretch", height=320)
            _, dlc = st.columns([4, 1])
            with dlc:
                download_data(dataset, label="preview_download")
            st.markdown("</div>", unsafe_allow_html=True)
            if st.button("✕ Close panel", key="close_preview"):
                st.session_state["panel"] = None
                st.rerun()

        # ── COLUMNS PANEL ──────────────────────────────────────────────────────
        elif active_panel == "columns":
            st.markdown(
                "<div style='background:#fff;border:1px solid #e5e7eb;border-radius:12px;"
                "padding:18px 20px;margin:12px 0;box-shadow:0 2px 8px rgba(0,0,0,0.06);'>"
                "<div style='font-size:0.85rem;font-weight:700;color:#111827;margin-bottom:4px;'>🗂️ Manage Columns</div>"
                "<div style='font-size:0.76rem;color:#6b7280;margin-bottom:14px;'>Drop unwanted columns or rename them below.</div>",
                unsafe_allow_html=True)
            col_tabs = st.tabs(["Drop Columns", "Rename Columns"])
            with col_tabs[0]:
                drop_sel = st.multiselect("Select columns to drop:", list(dataset.columns), key="qp_drop_cols")
                if drop_sel:
                    preview_drop = drop_items(dataset, drop_sel)
                    st.caption(f"Preview: {preview_drop.shape[0]} rows × {preview_drop.shape[1]} cols remaining")
                    st.dataframe(preview_drop.head(10), width="stretch", height=200)
                    download_data(preview_drop, label="drop_cols_dl")
            with col_tabs[1]:
                if "qp_rename_dict" not in st.session_state:
                    st.session_state.qp_rename_dict = {}
                rc_sel = st.selectbox("Select column to rename:", list(dataset.columns), key="qp_rename_sel")
                rc_new = st.text_input("New name:", max_chars=50, key="qp_rename_val")
                r1, r2 = st.columns(2)
                with r1:
                    if st.button("Draft", key="qp_rename_draft"):
                        st.session_state.qp_rename_dict[rc_sel] = rc_new
                        st.rerun()
                if st.session_state.qp_rename_dict:
                    st.caption("Pending renames: " + str(st.session_state.qp_rename_dict))
                    with r2:
                        if st.button("Apply", key="qp_rename_apply", type="primary"):
                            renamed = rename_columns(dataset, st.session_state.qp_rename_dict)
                            st.dataframe(renamed.head(10), width="stretch")
                            download_data(renamed, label="rename_dl")
                            st.session_state.qp_rename_dict = {}
            st.markdown("</div>", unsafe_allow_html=True)
            if st.button("✕ Close panel", key="close_columns"):
                st.session_state["panel"] = None
                st.rerun()

        # ── NULLS PANEL ────────────────────────────────────────────────────────
        elif active_panel == "nulls":
            null_series = null_values[null_values > 0]
            st.markdown(
                "<div style='background:#fff;border:1px solid #fca5a5;border-radius:12px;"
                "padding:18px 20px;margin:12px 0;box-shadow:0 2px 8px rgba(239,68,68,0.08);'>"
                f"<div style='font-size:0.85rem;font-weight:700;color:#111827;margin-bottom:6px;'>⚠️ Null Values — {null_count} found</div>"
                f"<div style='font-size:0.74rem;color:#9ca3af;margin-bottom:14px;'>{len(null_series)} columns affected · {np_}% of all cells</div>",
                unsafe_allow_html=True)
            if not null_series.empty:
                ndf_display = null_series.reset_index()
                ndf_display.columns = ["Column", "Null Count"]
                if shape[0] > 0:
                    ndf_display["% of rows"] = (ndf_display["Null Count"] / shape[0] * 100).round(1).astype(str) + "%"
                else:
                    ndf_display["% of rows"] = "0.0%"
                st.dataframe(ndf_display, width="stretch", hide_index=True)

            st.markdown("<div style='font-size:0.82rem;font-weight:600;color:#374151;margin:14px 0 8px;'>Choose how to handle nulls:</div>", unsafe_allow_html=True)
            null_action = st.radio("Action", ["Drop rows with any null", "Drop rows where ALL values are null", "Fill nulls with a value"], key="null_action_radio", label_visibility="collapsed", horizontal=True)

            if null_action in ["Drop rows with any null", "Drop rows where ALL values are null"]:
                st.session_state.pop("null_filled_df", None)
                param = "Drop all null value rows" if null_action == "Drop rows with any null" else "Only Drop Rows that contains all null values"
                cleaned_preview = handling_missing_values(dataset, param)
                removed_preview = shape[0] - cleaned_preview.shape[0]
                st.markdown(f"<div style='background:#fefce8;border:1px solid #fde68a;border-radius:8px;padding:10px 16px;margin:10px 0;font-size:0.82rem;color:#92400e;'>⚡ Preview: <b>{cleaned_preview.shape[0]}</b> rows will remain · <b>{removed_preview}</b> rows will be removed</div>", unsafe_allow_html=True)
                col_apply, col_reset = st.columns([2, 1])
                with col_apply:
                    if st.button("✅  Apply — Remove null rows now", key="null_apply_drop", type="primary", width="stretch"):
                        import io
                        buf = io.BytesIO()
                        cleaned_preview.to_csv(buf, index=False)
                        st.session_state["null_result_bytes"]   = buf.getvalue()
                        st.session_state["null_result_rows"]    = cleaned_preview.shape[0]
                        st.session_state["null_result_removed"] = removed_preview
                        st.session_state["null_result_mode"]    = "drop"
                        log_activity("🩹", "rgba(34,197,94,0.1)", "Removed null rows", f"{removed_preview} rows dropped")
                        st.rerun()
                with col_reset:
                    if st.session_state.get("null_result_bytes"):
                        if st.button("🗑 Reset", key="null_reset_drop", width="stretch"):
                            st.session_state.pop("null_result_bytes", None)
                            st.rerun()

            elif null_action == "Fill nulls with a value":
                st.session_state.pop("null_result_bytes", None)
                if "qp_fill_dict" not in st.session_state:
                    st.session_state.qp_fill_dict = {}
                fill_cols = list(null_series.index) if not null_series.empty else list(dataset.columns)
                f1, f2 = st.columns(2)
                with f1: fill_col = st.selectbox("Column with nulls:", fill_cols, key="qp_fill_col")
                with f2: fill_val = st.text_input(f"Fill value for '{fill_col}':", key="qp_fill_val")
                if st.button("＋ Add to queue", key="qp_fill_draft"):
                    if fill_col in num_category:
                        try: st.session_state.qp_fill_dict[fill_col] = int(fill_val)
                        except ValueError:
                            try: st.session_state.qp_fill_dict[fill_col] = float(fill_val)
                            except ValueError: st.error("Enter a valid number for this numeric column.")
                    else:
                        st.session_state.qp_fill_dict[fill_col] = fill_val
                    st.rerun()
                if st.session_state.qp_fill_dict:
                    items_html = " · ".join([f"<code style='background:#e0e7ff;padding:1px 5px;border-radius:3px;'>{c}</code> → <b>{v}</b>" for c, v in st.session_state.qp_fill_dict.items()])
                    st.markdown("<div style='background:#f8faff;border:1px solid #e0e7ff;border-radius:8px;padding:10px 14px;margin:8px 0;font-size:0.78rem;color:#374151;'><b>Queue:</b> " + items_html + "</div>", unsafe_allow_html=True)
                    fa, fb = st.columns([2, 1])
                    with fa:
                        if st.button("✅  Apply — Fill null values now", key="qp_fill_apply", type="primary", width="stretch"):
                            import io
                            filled    = handling_missing_values(dataset, "Filling in Missing Values", st.session_state.qp_fill_dict)
                            remaining = int(filled.isnull().sum().sum())
                            buf       = io.BytesIO()
                            filled.to_csv(buf, index=False)
                            st.session_state["null_result_bytes"]   = buf.getvalue()
                            st.session_state["null_result_rows"]    = filled.shape[0]
                            st.session_state["null_result_removed"] = null_count - remaining
                            st.session_state["null_result_mode"]    = "fill"
                            log_activity("🩹", "rgba(34,197,94,0.1)", "Filled null values", str(len(st.session_state.qp_fill_dict)) + " cols filled")
                            st.session_state.qp_fill_dict = {}
                            st.rerun()
                    with fb:
                        if st.button("✕ Clear queue", key="qp_fill_clear", width="stretch"):
                            st.session_state.qp_fill_dict = {}
                            st.rerun()

            if st.session_state.get("null_result_bytes"):
                _mode = st.session_state.get("null_result_mode", "drop")
                _msg  = (f"✓ Done! <b>{st.session_state['null_result_removed']}</b> null rows removed · <b>{st.session_state['null_result_rows']}</b> rows remaining"
                         if _mode == "drop"
                         else f"✓ Done! <b>{st.session_state['null_result_removed']}</b> nulls filled · <b>{st.session_state['null_result_rows']}</b> rows total")
                st.markdown(f"<div style='background:#f0fdf4;border:1px solid #86efac;border-radius:8px;padding:12px 16px;margin:12px 0;font-size:0.82rem;color:#166534;font-weight:500;'>{_msg}</div>", unsafe_allow_html=True)
                st.download_button(label="⬇  Download cleaned CSV", data=st.session_state["null_result_bytes"], file_name="cleaned_data.csv", mime="text/csv", width="stretch", type="primary")

            st.markdown("</div>", unsafe_allow_html=True)
            if st.button("✕ Close panel", key="close_nulls"):
                st.session_state["panel"] = None
                st.rerun()

        # ── DOWNLOAD PANEL ─────────────────────────────────────────────────────
        elif active_panel == "download":
            st.markdown(
                "<div style='background:#fff;border:1px solid #e5e7eb;border-radius:12px;"
                "padding:18px 20px;margin:12px 0;box-shadow:0 2px 8px rgba(0,0,0,0.06);'>"
                "<div style='font-size:0.85rem;font-weight:700;color:#111827;margin-bottom:12px;'>💾 Download Dataset</div>"
                "<div style='font-size:0.76rem;color:#6b7280;margin-bottom:14px;'>Download as-is, or with null rows removed.</div>",
                unsafe_allow_html=True)
            d1, d2 = st.columns(2)
            with d1:
                st.caption("Original file")
                download_data(dataset, label="raw_download")
            with d2:
                if null_count > 0:
                    st.caption("Drop all null rows first")
                    download_data(handling_missing_values(dataset, "Drop all null value rows"), label="clean_download")
                else:
                    st.success("✓ Dataset is already clean")
            st.markdown("</div>", unsafe_allow_html=True)
            if st.button("✕ Close panel", key="close_download"):
                st.session_state["panel"] = None
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        render_activity_log()
        st.markdown("<br>", unsafe_allow_html=True)

        # ── ANALYSIS TOOL BUTTONS ──────────────────────────────────────────────
        st.markdown("<div class='section-hdr'>Analysis Tools</div>", unsafe_allow_html=True)
        tool_icons = {
            "Overview": "🔍", "Outliers": "📈", "Drop Columns": "🗑️",
            "Drop Categorical Rows": "🔡", "Drop Numeric Rows": "🔢",
            "Rename Columns": "✏️", "Display Plot": "📊",
            "Handling Missing Data": "🩹", "Data Wrangling": "🔗",
        }
        tc1, tc2, tc3 = st.columns(3)
        for idx, fn_tool in enumerate(functions):
            with [tc1, tc2, tc3][idx % 3]:
                is_sel = fn_tool in st.session_state.selected_tools
                lbl    = tool_icons.get(fn_tool, "") + "  " + fn_tool + ("  ✓" if is_sel else "")
                if st.button(lbl, key="tool_btn_" + fn_tool, width="stretch", type="primary" if is_sel else "secondary"):
                    if is_sel: st.session_state.selected_tools.remove(fn_tool)
                    else:      st.session_state.selected_tools.append(fn_tool)
                    st.rerun()

        if st.session_state.selected_tools:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("✕  Clear all tools", key="clear_tools"):
                st.session_state.selected_tools = []
                st.rerun()

        mfs = st.session_state.selected_tools
        st.markdown("<br>", unsafe_allow_html=True)

        # ── TABS ───────────────────────────────────────────────────────────────
        tab1, tab2, tab3, tab4 = st.tabs(["DATA PREVIEW", "OVERVIEW", "CHARTS", "INSIGHTS"])

        with tab1:
            st.dataframe(dataset, width="stretch", height=400)
            _, dlc = st.columns([4, 1])
            with dlc:
                download_data(dataset, label="dataset_preview")

        with tab2:
            st.markdown("<br>", unsafe_allow_html=True)
            o1, o2 = st.columns(2)
            with o1:
                st.markdown("**📄 File info**")
                dc_ = "ef4444" if dup_count > 0 else "22c55e"
                nc_ = "ef4444" if null_count > 0 else "22c55e"
                st.markdown(
                    f"<div class='file-info-table'>"
                    f"<div class='fi-row'><span class='fi-key'>FILE</span><span class='fi-val'>{uploaded_file.name}</span></div>"
                    f"<div class='fi-row'><span class='fi-key'>ROWS</span><span class='fi-val'>{shape[0]}</span></div>"
                    f"<div class='fi-row'><span class='fi-key'>COLS</span><span class='fi-val'>{shape[1]}</span></div>"
                    f"<div class='fi-row'><span class='fi-key'>DUPES</span><span class='fi-val' style='color:#{dc_};'>{dup_count}</span></div>"
                    f"<div class='fi-row'><span class='fi-key'>NULLS</span><span class='fi-val' style='color:#{nc_};'>{null_count}</span></div>"
                    f"</div>", unsafe_allow_html=True)
            with o2:
                st.markdown("**📐 Column types**")
                ca, cb = st.columns(2)
                with ca:
                    st.caption("Numeric")
                    st.dataframe(pd.DataFrame(num_category, columns=["Column"]), width="stretch", hide_index=True)
                with cb:
                    st.caption("Categorical")
                    st.dataframe(pd.DataFrame(str_category, columns=["Column"]), width="stretch", hide_index=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**📊 Dataset statistics**")
            st.dataframe(dataset_description, width="stretch")

        with tab3:
            st.markdown("<br>", unsafe_allow_html=True)
            try:
                import plotly.express as px
                import plotly.graph_objects as go
                import plotly.io as pio
                HAS_PLOTLY = True
            except ImportError:
                HAS_PLOTLY = False

            CHART_TYPES = ["Bar Chart", "Horizontal Bar", "Line Chart", "Area Chart", "Pie Chart", "Donut Chart", "Scatter Plot", "Bubble Chart", "Radar Chart"]
            CHART_ICONS = {"Bar Chart":"📊","Horizontal Bar":"📉","Line Chart":"📈","Area Chart":"🏔","Pie Chart":"🥧","Donut Chart":"🍩","Scatter Plot":"✦","Bubble Chart":"🫧","Radar Chart":"🕸"}
            COLOR_PALETTES = {
                "Ocean Blue":    ["#0ea5e9","#0284c7","#0369a1","#075985","#0c4a6e"],
                "Emerald":       ["#10b981","#059669","#047857","#065f46","#064e3b"],
                "Sunset":        ["#f97316","#ef4444","#ec4899","#8b5cf6","#6366f1"],
                "Royal Purple":  ["#8b5cf6","#7c3aed","#6d28d9","#5b21b6","#4c1d95"],
                "Rose Gold":     ["#fb7185","#f43f5e","#e11d48","#be123c","#9f1239"],
                "Teal Mint":     ["#14b8a6","#0d9488","#0f766e","#115e59","#134e4a"],
                "Amber Gold":    ["#f59e0b","#d97706","#b45309","#92400e","#78350f"],
                "Slate":         ["#64748b","#475569","#334155","#1e293b","#0f172a"],
                "Vivid Rainbow": ["#3b82f6","#10b981","#f59e0b","#ef4444","#8b5cf6"],
                "Pastel":        ["#93c5fd","#6ee7b7","#fcd34d","#fca5a5","#c4b5fd"],
            }

            cc1, cc2, cc3 = st.columns(3)
            with cc1: chart_type   = st.selectbox("Chart type", CHART_TYPES, format_func=lambda x: CHART_ICONS.get(x,"")+"  "+x, key="chart_type_sel")
            with cc2: palette_name = st.selectbox("Color palette", list(COLOR_PALETTES.keys()), key="palette_sel")
            with cc3: chart_height = st.slider("Chart height (px)", 300, 700, 420, 20, key="chart_height_sl")

            palette  = COLOR_PALETTES[palette_name]
            all_cols = list(dataset.columns)
            num_cols = list(num_category) if num_category else [c for c in all_cols if pd.api.types.is_numeric_dtype(dataset[c])]
            cat_cols = list(str_category) if str_category else [c for c in all_cols if not pd.api.types.is_numeric_dtype(dataset[c])]
            if not num_cols: num_cols = all_cols
            if not cat_cols: cat_cols = all_cols

            cat_col  = cat_cols[0]; top_n = 10; line_x = all_cols[0]; line_y = num_cols[0]
            x_col    = num_cols[0]; y_col = num_cols[min(1,len(num_cols)-1)]
            size_col = num_cols[min(2,len(num_cols)-1)]; color_col = "None"

            if chart_type in ["Scatter Plot","Bubble Chart"]:
                sc1,sc2,sc3 = st.columns(3)
                with sc1: x_col = st.selectbox("X axis (numeric)", num_cols, key="scatter_x")
                with sc2: y_col = st.selectbox("Y axis (numeric)", num_cols, index=min(1,len(num_cols)-1), key="scatter_y")
                with sc3:
                    if chart_type=="Bubble Chart": size_col  = st.selectbox("Bubble size",  num_cols, index=min(2,len(num_cols)-1), key="bubble_size")
                    else:                          color_col = st.selectbox("Color by",      ["None"]+cat_cols, key="scatter_color")
            elif chart_type in ["Bar Chart","Horizontal Bar","Pie Chart","Donut Chart","Radar Chart"]:
                sc1,sc2 = st.columns(2)
                with sc1: cat_col = st.selectbox("Category column", cat_cols, key="cat_col_sel")
                with sc2: top_n   = st.slider("Show top N values", 3, 30, 10, key="top_n_sl")
            else:
                sc1,sc2 = st.columns(2)
                with sc1: line_x = st.selectbox("X axis (any column)", all_cols, key="line_x")
                with sc2: line_y = st.selectbox("Y axis (numeric)", num_cols, key="line_y")

            ex1,ex2 = st.columns(2)
            with ex1: show_values = st.checkbox("Show value labels", value=False, key="show_vals")
            with ex2: chart_title = st.text_input("Chart title (optional)", key="chart_title_inp", placeholder="My Chart")

            fig = None; err = None

            def base_layout(h, tt):
                return dict(height=h, paper_bgcolor="white", plot_bgcolor="#f9fafb",
                            font=dict(family="DM Sans, sans-serif",size=12,color="#374151"),
                            title=dict(text=tt, font=dict(size=15,color="#111827")),
                            margin=dict(l=48,r=24,t=52 if tt else 28,b=44),
                            legend=dict(bgcolor="white",bordercolor="#e5e7eb",borderwidth=1),
                            xaxis=dict(gridcolor="#f3f4f6",linecolor="#e5e7eb",tickfont=dict(size=11)),
                            yaxis=dict(gridcolor="#f3f4f6",linecolor="#e5e7eb",tickfont=dict(size=11)))

            if HAS_PLOTLY:
                try:
                    ct = chart_title or ""
                    if chart_type=="Bar Chart":
                        dv=dataset[cat_col].value_counts().head(top_n).reset_index(); dv.columns=[cat_col,"count"]
                        fig=px.bar(dv,x=cat_col,y="count",color=cat_col,color_discrete_sequence=palette,text="count" if show_values else None)
                        fig.update_traces(textposition="outside",marker_line_width=0)
                        fig.update_layout(**base_layout(chart_height,ct),showlegend=False,bargap=0.25)
                    elif chart_type=="Horizontal Bar":
                        dv=dataset[cat_col].value_counts().head(top_n).reset_index(); dv.columns=[cat_col,"count"]
                        hh=max(chart_height,top_n*44+80)
                        fig=px.bar(dv,y=cat_col,x="count",orientation="h",color=cat_col,color_discrete_sequence=palette,text="count" if show_values else None)
                        fig.update_traces(textposition="outside",marker_line_width=0)
                        fig.update_yaxes(categoryorder="total ascending")
                        fig.update_layout(**base_layout(hh,ct),showlegend=False,bargap=0.25)
                    elif chart_type=="Line Chart":
                        ld=dataset[[line_x,line_y]].dropna()
                        try: ld=ld.sort_values(line_x)
                        except: pass
                        if len(ld)>800: ld=ld.iloc[::max(1,len(ld)//800)]
                        fig=px.line(ld,x=line_x,y=line_y,color_discrete_sequence=palette)
                        fig.update_traces(line_width=2.5,mode="lines+markers" if show_values else "lines",marker=dict(size=5,color=palette[0]))
                        fig.update_layout(**base_layout(chart_height,ct))
                    elif chart_type=="Area Chart":
                        ad=dataset[[line_x,line_y]].dropna()
                        try: ad=ad.sort_values(line_x)
                        except: pass
                        if len(ad)>800: ad=ad.iloc[::max(1,len(ad)//800)]
                        r=int(palette[0][1:3],16); g=int(palette[0][3:5],16); b2=int(palette[0][5:7],16)
                        fig=go.Figure()
                        fig.add_trace(go.Scatter(x=ad[line_x],y=ad[line_y],mode="lines+markers" if show_values else "lines",fill="tozeroy",fillcolor=f"rgba({r},{g},{b2},0.18)",line=dict(color=palette[0],width=2.5),marker=dict(size=5,color=palette[0])))
                        lay=base_layout(chart_height,ct); lay["xaxis"]["title"]=line_x; lay["yaxis"]["title"]=line_y
                        fig.update_layout(**lay)
                    elif chart_type in ["Pie Chart","Donut Chart"]:
                        dv=dataset[cat_col].value_counts().head(top_n).reset_index(); dv.columns=[cat_col,"count"]
                        hole=0.55 if chart_type=="Donut Chart" else 0
                        fig=px.pie(dv,names=cat_col,values="count",color_discrete_sequence=palette,hole=hole)
                        fig.update_traces(textinfo="percent+label" if show_values else "percent",marker=dict(line=dict(color="white",width=2)))
                        fig.update_layout(height=chart_height,paper_bgcolor="white",font=dict(family="DM Sans, sans-serif",size=12,color="#374151"),title=dict(text=ct,font=dict(size=15,color="#111827")),margin=dict(l=10,r=10,t=52 if ct else 20,b=10))
                    elif chart_type=="Scatter Plot":
                        sd=dataset[[x_col,y_col]].dropna()
                        if len(sd)>2000: sd=sd.sample(2000,random_state=42)
                        if color_col!="None" and color_col in dataset.columns:
                            sd2=dataset[[x_col,y_col,color_col]].dropna()
                            if len(sd2)>2000: sd2=sd2.sample(2000,random_state=42)
                            fig=px.scatter(sd2,x=x_col,y=y_col,color=color_col,color_discrete_sequence=palette,opacity=0.72)
                        else:
                            fig=px.scatter(sd,x=x_col,y=y_col,color_discrete_sequence=palette,opacity=0.72)
                        fig.update_traces(marker=dict(size=7,line=dict(width=0)))
                        fig.update_layout(**base_layout(chart_height,ct))
                    elif chart_type=="Bubble Chart":
                        bd=dataset[[x_col,y_col,size_col]].dropna()
                        if len(bd)>1000: bd=bd.sample(1000,random_state=42)
                        bd=bd[bd[size_col]>0]
                        fig=px.scatter(bd,x=x_col,y=y_col,size=size_col,color_discrete_sequence=palette,opacity=0.68,size_max=45)
                        fig.update_traces(marker=dict(line=dict(width=1,color="white")))
                        fig.update_layout(**base_layout(chart_height,ct))
                    elif chart_type=="Radar Chart":
                        rd=dataset[cat_col].value_counts().head(top_n)
                        cats_r=list(rd.index.astype(str)); vals_r=list(rd.values.tolist())
                        if len(cats_r)<3: err="Radar chart needs at least 3 categories."
                        else:
                            cats_r=cats_r+[cats_r[0]]; vals_r=vals_r+[vals_r[0]]
                            r=int(palette[0][1:3],16); g=int(palette[0][3:5],16); b2=int(palette[0][5:7],16)
                            fig=go.Figure()
                            fig.add_trace(go.Scatterpolar(r=vals_r,theta=cats_r,fill="toself",fillcolor=f"rgba({r},{g},{b2},0.2)",line=dict(color=palette[0],width=2.5),marker=dict(color=palette[0],size=6),name=cat_col))
                            fig.update_layout(height=chart_height,paper_bgcolor="white",font=dict(family="DM Sans, sans-serif",size=12,color="#374151"),title=dict(text=ct,font=dict(size=15,color="#111827")),polar=dict(bgcolor="#f9fafb",radialaxis=dict(visible=True,gridcolor="#e5e7eb",linecolor="#e5e7eb",tickfont=dict(size=10)),angularaxis=dict(gridcolor="#e5e7eb",linecolor="#e5e7eb",tickfont=dict(size=11))),showlegend=False,margin=dict(l=60,r=60,t=52 if ct else 36,b=60))
                except Exception as e:
                    err = str(e)

            if not HAS_PLOTLY:
                st.warning("⚠ Plotly not installed. Run: `pip install plotly kaleido`")
            elif err:
                st.error(f"Chart error: {err}"); st.caption("Try different columns or chart type.")
            elif fig:
                st.plotly_chart(fig, width="stretch", config={"displaylogo":False,"modeBarButtonsToRemove":["lasso2d","select2d"],"toImageButtonOptions":{"format":"png","filename":chart_title or "datamind_chart","height":chart_height,"width":1400,"scale":2}})
                st.session_state.charts_created += 1
                dots = "".join([f"<span style='display:inline-block;width:13px;height:13px;border-radius:50%;background:{c};margin-right:3px;'></span>" for c in palette])
                st.markdown(f"<div style='display:flex;align-items:center;gap:8px;margin-top:4px;font-size:0.75rem;color:#9ca3af;'><span>Palette: <b style='color:#374151;'>{palette_name}</b></span>{dots}</div>", unsafe_allow_html=True)
                dl1,dl2,dl3 = st.columns([2,1,1])
                with dl1: st.markdown("<div style='font-size:0.78rem;font-weight:600;color:#374151;padding-top:6px;'>Download chart or data:</div>", unsafe_allow_html=True)
                with dl2:
                    try:
                        img_bytes = pio.to_image(fig, format="jpg", width=1400, height=chart_height, scale=2)
                        st.download_button(label="⬇ Download JPG", data=img_bytes, file_name=(chart_title or "chart").replace(" ","_")+".jpg", mime="image/jpeg", width="stretch", type="primary")
                    except: st.caption("Install kaleido: `pip install kaleido`")
                with dl3: download_data(dataset, label="chart_data")

        with tab4:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(ai_insights_html(dataset, null_count, num_category, str_category), unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            ndf = null_values.reset_index(); ndf.columns = ["Column","Null Count"]
            ndf = ndf[ndf["Null Count"] > 0]
            if ndf.empty: st.success("✓ No null values in any column")
            else:
                st.markdown("**🔢 Null values per column**")
                st.dataframe(ndf, width="stretch", hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── SELECTED TOOL PANELS ───────────────────────────────────────────────
        if "Overview" in mfs:
            st.markdown("<div class='section-hdr'>Dataset Overview</div>", unsafe_allow_html=True)
            st.dataframe(dataset_description, width="stretch")

        if "Outliers" in mfs:
            st.markdown("<div class='section-hdr'>Outliers</div>", unsafe_allow_html=True)
            os_ = st.multiselect("Select columns:", num_category, key="outlier_sel")
            for img in generate_outliers(dataset, os_): st.image(img)

        if "Drop Columns" in mfs:
            st.markdown("<div class='section-hdr'>Drop Columns</div>", unsafe_allow_html=True)
            md_ = st.multiselect("Select columns to drop:", dataset.columns)
            dr_ = drop_items(dataset, md_)
            st.dataframe(dr_, width="stretch")
            download_data(dr_, label="dropped")

        if "Drop Categorical Rows" in mfs:
            st.markdown("<div class='section-hdr'>Drop Categorical Rows</div>", unsafe_allow_html=True)
            fc_ = st.selectbox("Select column:", options=dataset.columns, key="drop_cat_col")
            fv_ = st.multiselect("Values to remove from '" + fc_ + "':", dataset[fc_].unique())
            fd_ = filter_data(dataset, fc_, fv_)
            st.dataframe(fd_, width="stretch")
            download_data(fd_, label="filtered")

        if "Drop Numeric Rows" in mfs:
            st.markdown("<div class='section-hdr'>Drop Numeric Rows</div>", unsafe_allow_html=True)
            opt = st.radio("Filter type", ("Delete data inside the range","Delete data outside the range"), horizontal=True)
            nfc = st.selectbox("Select column:", options=num_category, key="drop_num_col")
            sr_ = sorted([x for x in dataset[nfc].unique() if pd.notna(x)])
            if not sr_: st.warning("No numeric values available.")
            else:
                sv,ev = st.select_slider("Select range:", options=sr_, value=(min(sr_),max(sr_)))
                nfd   = num_filter_data(dataset, sv, ev, nfc, param=opt)
                st.dataframe(nfd, width="stretch")
                download_data(nfd, label="num_filtered")

        if "Rename Columns" in mfs:
            st.markdown("<div class='section-hdr'>Rename Columns</div>", unsafe_allow_html=True)
            if "rename_dict" not in st.session_state: st.session_state.rename_dict = {}
            rcs = st.selectbox("Select column:", options=dataset.columns, key="rename_col")
            rtd = st.text_input("New name for '" + rcs + "':", max_chars=50)
            rc1_,rc2_ = st.columns(2)
            with rc1_:
                if st.button("Draft Change", key="rename_draft"): st.session_state.rename_dict[rcs] = rtd
            st.code(st.session_state.rename_dict)
            with rc2_:
                if st.button("Apply Changes", key="rename_apply", type="primary"):
                    rc = rename_columns(dataset, st.session_state.rename_dict)
                    st.dataframe(rc, width="stretch")
                    download_data(rc, label="renamed")
                    st.session_state.rename_dict = {}

        if "Display Plot" in mfs:
            st.markdown("<div class='section-hdr'>Display Plot</div>", unsafe_allow_html=True)
            st.info("Use the **CHARTS** tab above for the full chart builder with 9 chart types and 10 color palettes.")

        if "Handling Missing Data" in mfs:
            st.markdown("<div class='section-hdr'>Handling Missing Data</div>", unsafe_allow_html=True)
            hmvo = st.radio("Action:", ("Drop Null Values","Filling in Missing Values"), horizontal=True)
            if hmvo=="Drop Null Values":
                dnvo = st.radio("Option:", ("Drop all null value rows","Only Drop Rows that contains all null values"))
                dnv  = handling_missing_values(dataset, dnvo)
                st.dataframe(dnv, width="stretch")
                download_data(dnv, label="dropna")
            elif hmvo=="Filling in Missing Values":
                if "missing_dict" not in st.session_state: st.session_state.missing_dict = {}
                if not column_with_null_values: st.info("No columns with missing values found.")
                else:
                    fcs = st.selectbox("Column:", options=column_with_null_values)
                    ftd = st.text_input("Fill value for '" + fcs + "':", max_chars=50)
                    fc1_,fc2_ = st.columns(2)
                    with fc1_:
                        if st.button("Draft Change", key="missing_draft"):
                            if fcs in num_category:
                                try: st.session_state.missing_dict[fcs] = int(ftd)
                                except ValueError:
                                    try: st.session_state.missing_dict[fcs] = float(ftd)
                                    except ValueError: st.error("Could not convert '" + ftd + "' to number.")
                            else: st.session_state.missing_dict[fcs] = ftd
                    st.code(st.session_state.missing_dict)
                    with fc2_:
                        if st.button("Apply Changes", key="missing_apply", type="primary"):
                            fcol = handling_missing_values(dataset, hmvo, st.session_state.missing_dict)
                            st.dataframe(fcol, width="stretch")
                            download_data(fcol, label="fillna")
                            st.session_state.missing_dict = {}

        if "Data Wrangling" in mfs:
            st.markdown("<div class='section-hdr'>Data Wrangling</div>", unsafe_allow_html=True)
            dwo = st.radio("Operation:", ("Merging On Index","Concatenating On Axis"), horizontal=True)
            ext = uploaded_file.name.split(".")[-1]
            if dwo=="Merging On Index":
                dwf = st.file_uploader("Upload second file to merge", type=[ext])
                if dwf:
                    sd_type = _infer_file_type(dwf)
                    sd = _load_second_dataset_cached(dwf.getvalue(), file_type=sd_type)
                    if sd is None:
                        st.warning("Could not load the second file for merging.")
                        st.stop()
                    sc = match_elements(dataset.columns, sd.columns)
                    mk = st.selectbox("Merge key:", options=sc)
                    md = data_wrangling(dataset, sd, mk, dwo)
                    st.dataframe(md, width="stretch")
                    download_data(md, label="merged")
            if dwo=="Concatenating On Axis":
                dwf2 = st.file_uploader("Upload second file to concatenate", type=[ext])
                if dwf2:
                    sd2_type = _infer_file_type(dwf2)
                    sd2 = _load_second_dataset_cached(dwf2.getvalue(), file_type=sd2_type)
                    if sd2 is None:
                        st.warning("Could not load the second file for concatenation.")
                        st.stop()
                    cd  = data_wrangling(dataset, sd2, None, dwo)
                    st.dataframe(cd, width="stretch")
                    download_data(cd, label="concatenated")

    else:
        # Placeholder when no file is uploaded
        st.markdown("<div style='text-align:center;font-size:0.8rem;color:#9ca3af;margin:16px 0 10px;'>Upload a file above to get started</div>", unsafe_allow_html=True)
        st.markdown("<div style='opacity:0.2;pointer-events:none;filter:blur(1px);'>", unsafe_allow_html=True)
        dc1,dc2,dc3,dc4 = st.columns(4)
        with dc1: st.markdown(metric_card("📋","#eff6ff","1,248","Total rows","#2563eb"), unsafe_allow_html=True)
        with dc2: st.markdown(metric_card("🗂️","#f0fdf4","12","Columns","#22c55e"), unsafe_allow_html=True)
        with dc3: st.markdown(metric_card("⚠️","#fef2f2","34","Null values","#ef4444"), unsafe_allow_html=True)
        with dc4: st.markdown(metric_card("💾","#faf5ff","0.04","File size MB","#7c3aed"), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

render_status_bar()