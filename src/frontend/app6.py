"""ClaimOrbit AI (enterprise design). Start FastAPI, then: streamlit run src/frontend/app6.py"""


import html
from datetime import date, datetime


import requests
import streamlit as st

from src.frontend.login import login, logout



# ==================================================
# Application Configuration
# ==================================================


API = "http://127.0.0.1:8000"


OFFICER = "user_01"
REVIEWER = "reviewer_01"


st.set_page_config(
    page_title="ClaimOrbit AI",
    page_icon="🛡️",
    layout="wide"
)

if not login():
    st.stop()



# ==================================================
# Custom CSS  —  Navy & Blue enterprise theme
# ==================================================


st.markdown("""
<style>


:root {
    --navy: #0b1f45;
    --navy-2: #0f2a5a;
    --ink: #0f2a4a;
    --muted: #64748b;
    --line: #dbe5f3;
    --accent: #2563eb;
    --accent-soft: #e8f0ff;
    --bg: #eef3fb;
    --card: #ffffff;
}


/* ---------- App shell ---------- */


.stApp {
    background: var(--bg);
    color: var(--ink);
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
}


[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
}


header[data-testid="stHeader"] {
    background: transparent;
    pointer-events: none;
}


header[data-testid="stHeader"] button {
    pointer-events: auto;
}


[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 100% !important;
    padding: 0 0 3rem 0 !important;
}


[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"],
.block-container > [data-testid="stVerticalBlock"] {
    gap: 0 !important;
}


h1, h2, h3, h4 {
    color: #0b1f45 !important;
    letter-spacing: -.02em;
    font-weight: 750;
}


a {
    color: var(--accent) !important;
}


/* ---------- Top bar ---------- */


.st-key-topbar {
    min-height: 66px;
    justify-content: center;
    background: #ffffff;
    border-bottom: 1px solid var(--line);
    padding: .75rem 2rem;
    box-shadow: 0 1px 3px rgba(15, 42, 74, .04);
}


.crumb {
    color: var(--muted);
    font-size: 14px;
    font-weight: 500;
}


.crumb span {
    margin: 0 6px;
    color: #a5b4cb;
}


.crumb b {
    color: var(--ink);
    font-weight: 700;
}


.avatar-wrap {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
}


.avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--accent);
    color: #fff;
    font-weight: 800;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(37, 99, 235, .35);
}


.avatar-wrap svg {
    width: 16px;
    height: 16px;
    color: #64748b;
}


/* ---------- Page wrapper ---------- */


.st-key-page {
    max-width: 1360px;
    margin: 0 auto;
    padding: 1.4rem 2rem 0 2rem;
}


/* ---------- Sidebar ---------- */


section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1f45 0%, #0a1b3b 100%);
    border-right: none;
}


section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-top: 1.2rem;
}


section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
    min-height: calc(100vh - 7.2rem);
}


section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
section[data-testid="stSidebar"] label p {
    color: #e3ecfb;
}


section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #b9cbe6;
    font-size: 13px;
    font-weight: 650;
}


section[data-testid="stSidebar"] hr {
    border-color: #213b69;
    margin: .9rem 0;
}


.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 25px;
    font-weight: 800;
    color: #fff;
    letter-spacing: -.01em;
}


.brand svg {
    width: 30px;
    height: 30px;
    flex: none;
}


.brand-sub {
    color: #a9c0e2;
    font-size: 11.5px;
    letter-spacing: .08em;
    font-weight: 650;
    margin-top: 6px;
}


/* Workspace radio (circle radios) */


section[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 10px;
    padding: 4px 8px;
    transition: background-color .15s ease;
}


section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(255, 255, 255, .07);
}


section[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {
    border-color: #6f8fc4 !important;
}


section[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) > div:first-child {
    background-color: #2f7bff !important;
    border-color: #2f7bff !important;
}


/* Workspace radio: hollow ring, blue when selected (current Streamlit DOM) */


section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {
    background: transparent !important;
    border: 2px solid #7f9bc9 !important;
    border-radius: 50% !important;
}


section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child {
    background: #2f7bff !important;
    border-color: #2f7bff !important;
}


/* Navigation radio (pill menu, no circles) */


[class*="st-key-nav_"],
[class*="st-key-nav_"] [data-testid="stRadio"],
[class*="st-key-nav_"] [role="radiogroup"],
[class*="st-key-nav_"] [role="radiogroup"] > div {
    width: 100% !important;
}


[class*="st-key-nav_"] [role="radiogroup"] {
    gap: 4px;
}


[class*="st-key-nav_"] [data-testid="stRadioOption"] {
    display: flex;
}


[class*="st-key-nav_"] [role="radiogroup"] label {
    width: 100%;
    padding: 11px 14px;
    border-radius: 10px;
    margin: 0;
}


[class*="st-key-nav_"] [data-baseweb="radio"] > div:first-child,
[class*="st-key-nav_"] [data-testid="stRadioOption"] > div > div:first-child {
    display: none !important;
}


[class*="st-key-nav_"] [role="radiogroup"] label:has(input:checked) {
    background: #2459d6;
    box-shadow: 0 4px 12px rgba(36, 89, 214, .35);
}


[class*="st-key-nav_"] [role="radiogroup"] label:has(input:checked) p {
    color: #ffffff;
    font-weight: 700;
}


[class*="st-key-nav_"] [role="radiogroup"] label p {
    font-size: 15px;
    font-weight: 550;
}


/* Sidebar footer */


.st-key-sidebar_footer,
[data-testid="stLayoutWrapper"]:has(> .st-key-sidebar_footer) {
    margin-top: auto;
}


.side-user {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #dbe7fb;
    font-size: 14px;
    padding-top: 14px;
    border-top: 1px solid #213b69;
}


.side-user svg {
    width: 22px;
    height: 22px;
    color: #9fb8de;
    flex: none;
}


.side-note {
    color: #8fa6cb;
    font-size: 11.5px;
    line-height: 1.45;
    margin-top: 8px;
}


/* ---------- Hero banner ---------- */


.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(105deg, #0a2350 0%, #0e3580 55%, #1f63d6 100%);
    padding: 24px 32px 26px;
    border-radius: 14px;
    color: #fff;
    margin-bottom: 20px;
    box-shadow: 0 8px 22px rgba(15, 42, 90, .22);
}


.hero::before {
    content: "";
    position: absolute;
    right: -120px;
    top: -170px;
    width: 700px;
    height: 360px;
    border-radius: 50%;
    background: radial-gradient(ellipse at 35% 65%, rgba(110, 170, 255, .55), rgba(110, 170, 255, 0) 65%);
    transform: rotate(-16deg);
}


.hero::after {
    content: "";
    position: absolute;
    right: -60px;
    bottom: -150px;
    width: 640px;
    height: 260px;
    border-radius: 50%;
    border: 2px solid rgba(160, 200, 255, .22);
    transform: rotate(-12deg);
}


.hero small,
.hero h1,
.hero p {
    position: relative;
    z-index: 1;
}


.hero small {
    display: block;
    color: #bcd6ff;
    text-transform: uppercase;
    letter-spacing: .18em;
    font-weight: 750;
    font-size: 12px;
}


.hero h1 {
    color: #fff !important;
    margin: 6px 0 4px;
    font-size: 2.1rem;
    font-weight: 800;
    padding: 0;
}


.hero p {
    color: #dbe8ff;
    margin: 0;
    font-size: 16px;
}


/* ---------- KPI cards ---------- */


.kpi {
    display: flex;
    align-items: center;
    gap: 14px;
    background: var(--card);
    border: 1px solid var(--line);
    border-top: 4px solid var(--c);
    border-radius: 12px;
    padding: 16px 18px;
    min-height: 92px;
    box-shadow: 0 2px 8px rgba(15, 42, 74, .06);
}


.kpi-icon {
    width: 46px;
    height: 46px;
    border-radius: 11px;
    background: var(--cs);
    color: var(--c);
    display: flex;
    align-items: center;
    justify-content: center;
    flex: none;
}


.kpi-icon svg {
    width: 24px;
    height: 24px;
}


.kpi-label {
    font-size: 13.5px;
    color: #475569;
    font-weight: 600;
}


.kpi-value {
    font-size: 30px;
    font-weight: 800;
    color: #0b1f45;
    line-height: 1.1;
}


.k-blue { --c: #2563eb; --cs: #e6efff; }
.k-amber { --c: #f59e0b; --cs: #fff1d6; }
.k-green { --c: #16a34a; --cs: #dcf5e5; }


/* ---------- Claim explorer panel ---------- */


.st-key-explorer {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 18px 22px 14px;
    box-shadow: 0 2px 10px rgba(15, 42, 74, .06);
    margin-top: 14px;
}


.st-key-explorer h3 {
    font-size: 1.45rem;
    padding-top: .2rem;
}


/* ---------- Table ---------- */


.tbl-wrap {
    border: 1px solid var(--line);
    border-radius: 10px;
    overflow: auto;
    max-height: 470px;
    background: #fff;
}


table.tbl {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    margin: 0;
}


table.tbl th,
table.tbl td {
    border-left: none !important;
    border-right: none !important;
    border-top: none !important;
}


.tbl th {
    position: sticky;
    top: 0;
    background: #eef3fb;
    color: #243b5a;
    text-align: left;
    font-weight: 700;
    padding: 12px 16px;
    border-bottom: 1px solid var(--line);
    white-space: nowrap;
}


.tbl td {
    padding: 12px 16px;
    border-bottom: 1px solid #eaf0f8;
    color: #14304f;
}


.tbl tbody tr:last-child td {
    border-bottom: none;
}


.tbl tbody tr:hover td {
    background: #f6f9ff;
}


/* ---------- Inputs ---------- */


[data-baseweb="input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {
    border-radius: 10px !important;
    border-color: #cfdbec !important;
    background-color: #ffffff !important;
}


[data-baseweb="input"]:focus-within,
[data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}


[data-baseweb="input"] input {
    background-color: transparent !important;
}


[data-testid="stTextInputRootElement"],
[data-testid="stTextAreaRootElement"],
[data-testid="stNumberInputContainer"],
[data-testid="stDateInput"] [data-rac][role="group"],
[data-testid="stSelectbox"] [data-rac][role="group"] {
    background-color: #ffffff !important;
    border: 1px solid #cfdbec !important;
    border-radius: 10px !important;
}


[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stSelectbox"] [data-rac][role="group"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}


[class*="st-key-search_"] input,
.st-key-top_search input {
    background-color: transparent !important;
}


[class*="st-key-search_"] input,
.st-key-top_search input {
    padding-left: 40px !important;
    background-repeat: no-repeat !important;
    background-position: 13px center !important;
    background-size: 17px !important;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><circle cx='11' cy='11' r='7'/><line x1='21' y1='21' x2='16.7' y2='16.7'/></svg>") !important;
}


[data-testid="stWidgetLabel"] p {
    font-weight: 650;
    color: #243b5a;
}


/* ---------- Buttons ---------- */


.stButton button,
.stFormSubmitButton button {
    border-radius: 10px;
    font-weight: 650;
    min-height: 40px;
    transition: background-color .2s ease, box-shadow .2s ease, transform .2s ease;
}


.stButton button:hover,
.stFormSubmitButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 14px rgba(37, 99, 235, .2);
}


.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"] {
    background: #2459d6;
    color: #fff;
    border: 1px solid #2459d6;
}


.stButton button[kind="primary"]:hover,
.stFormSubmitButton button[kind="primary"]:hover {
    background: #1d4ed8;
    border-color: #1d4ed8;
    color: #fff;
}


/* ---------- Tabs, expanders, containers ---------- */


[data-baseweb="tab-list"] {
    gap: 6px;
    border-bottom: 1px solid var(--line);
}


[data-baseweb="tab"] {
    border-radius: 10px 10px 0 0;
    font-weight: 650;
    color: var(--muted);
}


[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent);
    background: var(--accent-soft);
}


[data-baseweb="tab-highlight"] {
    background-color: var(--accent) !important;
}


[data-testid="stExpander"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
}


[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-radius: 14px !important;
    border-color: var(--line) !important;
}


/* ---------- Chat ---------- */


[data-testid="stChatMessage"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    box-shadow: 0 1px 6px rgba(15, 42, 74, .05);
}


[data-testid="stChatMessage"][aria-label*="assistant"] {
    background: #eaf2ff;
    border-color: #cfe0fb;
}


[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background: #eaf2ff;
    border-color: #cfe0fb;
}


[data-testid="stChatMessageAvatarUser"] {
    background: #2563eb !important;
}


[data-testid="stChatMessageAvatarAssistant"] {
    background: #0f2a5a !important;
}


.st-key-claim_detail,
.st-key-audit_record {
    background: #ffffff;
    border-radius: 14px;
}


[data-testid="stChatInput"] {
    border-radius: 14px;
    border: 1px solid #cfdbec;
}


/* ---------- Forms ---------- */


[data-testid="stForm"] {
    background: #fff;
    border: 1px solid var(--line);
    border-top: 4px solid var(--accent);
    border-radius: 14px;
    padding: 18px;
}


/* ---------- Status pills ---------- */


.pill {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 12.5px;
    white-space: nowrap;
}


.green { background: #d9f5e3; color: #15803d; }
.amber { background: #fdecc8; color: #9a5b00; }
.red { background: #fde2e4; color: #b42318; }
.blue { background: #e0ebff; color: #1d4ed8; }
.gray { background: #e8edf3; color: #475569; }


/* ---------- Information cards ---------- */


.info-card {
    background: white;
    border: 1px solid var(--line);
    border-top: 3px solid var(--accent);
    border-radius: 12px;
    padding: 14px 16px;
    margin: 5px 0 12px;
    min-height: 88px;
    box-shadow: 0 2px 8px rgba(15, 42, 74, .05);
}


.info-card .caption {
    font-size: 12px;
    color: var(--muted);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .04em;
}


.info-card .value {
    font-size: 17px;
    font-weight: 750;
    margin-top: 8px;
    color: #0f2a4a;
    overflow-wrap: anywhere;
}


.specialist-heading {
    padding: 12px 16px;
    background: var(--accent-soft);
    border-left: 4px solid var(--accent);
    border-radius: 8px;
    margin: 12px 0;
    color: #0b1f45;
    font-weight: 750;
}


/* ---------- Responsive ---------- */


@media(max-width: 640px) {


    .hero {
        padding: 19px;
    }


    .hero h1 {
        font-size: 1.5rem;
    }


    .st-key-page {
        padding-left: 1rem;
        padding-right: 1rem;
    }


    .st-key-topbar {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}


@media(prefers-reduced-motion: reduce) {


    .stButton button,
    .stFormSubmitButton button,
    section[data-testid="stSidebar"] [role="radiogroup"] label {
        transition: none;
        transform: none;
    }
}


</style>
""", unsafe_allow_html=True)



# ==================================================
# Inline SVG icons
# ==================================================


def _svg(inner, extra=""):

    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        f'{extra}>{inner}</svg>'
    )


ICON_LAYERS = _svg(
    '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
    '<polyline points="2 17 12 22 22 17"/>'
    '<polyline points="2 12 12 17 22 12"/>'
)

ICON_CLOCK = _svg(
    '<circle cx="12" cy="12" r="9"/>'
    '<polyline points="12 7 12 12 15 14"/>'
)

ICON_CHECK = _svg(
    '<circle cx="12" cy="12" r="9"/>'
    '<polyline points="8 12.5 11 15.5 16 9"/>'
)

ICON_INFO = _svg(
    '<circle cx="12" cy="12" r="9"/>'
    '<line x1="12" y1="11" x2="12" y2="16.5"/>'
    '<line x1="12" y1="7.6" x2="12.01" y2="7.6"/>'
)

ICON_USER = _svg(
    '<circle cx="12" cy="8" r="4"/>'
    '<path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>'
)

ICON_CHEVRON = _svg('<polyline points="6 9 12 15 18 9"/>')

LOGO = (
    '<svg viewBox="0 0 24 24">'
    '<path d="M12 2.2 4.2 5.2v6.1c0 4.9 3.3 8.9 7.8 10.5 4.5-1.6 7.8-5.6 '
    '7.8-10.5V5.2L12 2.2z" fill="#2f7bff" stroke="#a9ccff" stroke-width="1.2"/>'
    '<path d="M8.4 12.2l2.5 2.5 4.7-5" fill="none" stroke="#fff" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)



# ==================================================
# Helper Functions
# ==================================================


def display_datetime(value):


    if not value:
        return "N/A"


    if isinstance(value, datetime):
        dt = value


    else:
        try:
            dt = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )


        except (ValueError, TypeError):
            return str(value).split(".")[0]


    return dt.strftime("%d %b %Y, %I:%M %p")



def escape(value):


    return html.escape(
        str(value if value is not None else "")
    )



def api(method, path, *, body=None, params=None, user_header=None, role=None):


    headers = {}


    if user_header:
        headers["user-id"] = user_header


    if role:
        headers["role"] = role


    try:


        response = requests.request(
            method,
            API + path,
            json=body,
            params=params,
            headers=headers,
            timeout=120
        )


        try:
            data = response.json()


        except ValueError:
            st.error(
                f"Unexpected API response ({response.status_code})"
            )
            return None


        if not response.ok:


            detail = (
                data.get("detail", data)
                if isinstance(data, dict)
                else data
            )


            st.error(
                f"API {response.status_code}: {detail}"
            )


            return None


        return data


    except requests.RequestException as exc:


        st.error(f"FastAPI unavailable: {exc}")


        return None



# ==================================================
# Status Labels
# ==================================================


LABELS = {


    "not_submitted": "Not submitted",
    "pending_human_review": "Pending review",


    "approved_for_next_step": "Approved",
    "approve": "Approved",
    "approved": "Approved",


    "needs_information": "Needs information",
    "needs_more_information": "Needs information",
    "request_more_information": "Needs information",
    "reject": "Rejected",
    "rejected": "Rejected",


    "needs_review": "Needs review",


    "registered": "Registered",
    "closed": "Closed",
    "covered": "Covered",


    "not_covered": "Not covered",
    "rejected": "Rejected"
}



def badge(value):


    return LABELS.get(
        value,
        str(value or "Not available").replace("_", " ").title()
    )



def pill(value):


    if value in {
        "approve",
        "approved",
        "approved_for_next_step",
        "covered",
        "closed"
    }:
        color = "green"


    elif value in {
        "pending_human_review",
        "needs_review",
        "registered",
        "pending",
        "pending_documents"
    }:
        color = "amber"


    elif value in {
        "needs_information",
        "needs_more_information",
        "request_more_information",
        "not_covered",
        "rejected"
    }:
        color = "red"


    elif value in {
        "recommendation_overridden"
    }:
        color = "blue"


    else:
        color = "gray"


    return (
        f'<span class="pill {color}">'
        f'{escape(badge(value))}'
        f'</span>'
    )



def info_card(label, value, status=False):


    shown = pill(value) if status else escape(value)


    st.markdown(
        f'<div class="info-card">'
        f'<div class="caption">{escape(label)}</div>'
        f'<div class="value">{shown}</div>'
        f'</div>',
        unsafe_allow_html=True
    )



def kpi_card(label, value, icon, tone):


    st.markdown(
        f'<div class="kpi k-{tone}">'
        f'<div class="kpi-icon">{icon}</div>'
        f'<div>'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-value">{escape(value)}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )



def html_table(columns, rows, status_cols=()):
    """Render rows as a styled HTML table. Status columns become pills."""


    head = "".join(
        f"<th>{escape(c)}</th>" for c in columns
    )


    body = []


    for row in rows:


        cells = []


        for col in columns:


            value = row.get(col)


            if col in status_cols:
                cells.append(f"<td>{pill(value)}</td>")


            else:
                cells.append(
                    f"<td>{escape(value if value not in (None, '') else 'N/A')}</td>"
                )


        body.append("<tr>" + "".join(cells) + "</tr>")


    st.markdown(
        '<div class="tbl-wrap"><table class="tbl">'
        f'<thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody>'
        '</table></div>',
        unsafe_allow_html=True
    )



def money(value):


    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"₹{value:,.2f}"


    return "Unavailable"



def evidence_list(items):


    if not items:
        st.caption("None recorded")
        return


    for item in items:


        st.markdown(
            f"- {str(item).replace('_', ' ')}"
        )



# ==================================================
# AI Specialist Findings
# ==================================================


def render_specialist_findings(report):


    policy = report.get("policy_specialist")
    evidence = report.get("evidence_specialist")


    if not policy and not evidence:
        return


    st.markdown("### 🤖 AI Specialist Analysis")


    st.caption(
        "Policy and Evidence Specialists independently analyze "
        "retrieved documents. Their findings support human review."
    )


    # ----------------------------------------------
    # Policy Specialist
    # ----------------------------------------------


    with st.expander(
        "📘 Policy Specialist Analysis",
        expanded=True
    ):


        if not isinstance(policy, dict):


            st.info(
                "Policy specialist findings are not available."
            )


        else:


            st.markdown("#### Policy Summary")


            st.info(
                policy.get("summary")
                or "No summary available."
            )


            st.markdown("#### Applicable Policy Clauses")


            evidence_list(
                policy.get("applicable_clauses")
            )


            st.markdown("#### Policy Exclusions")


            evidence_list(
                policy.get("exclusions")
            )


            st.markdown("#### Conflicts and Uncertainties")


            evidence_list(
                policy.get("conflicts")
            )


            st.markdown("#### Supporting Citations")


            evidence_list(
                policy.get("citations")
            )


    # ----------------------------------------------
    # Evidence Specialist
    # ----------------------------------------------


    with st.expander(
        "📋 Evidence Specialist Analysis",
        expanded=True
    ):


        if not isinstance(evidence, dict):


            st.info(
                "Evidence specialist findings are not available."
            )


        else:


            st.markdown("#### Required Evidence")


            evidence_list(
                evidence.get("required_evidence")
            )


            col1, col2 = st.columns(2)


            with col1:


                st.markdown("#### Evidence Present")


                evidence_list(
                    evidence.get("present_evidence")
                )


            with col2:


                st.markdown("#### Missing Evidence")


                evidence_list(
                    evidence.get("missing_evidence")
                )


            st.markdown("#### Conditional Evidence")


            evidence_list(
                evidence.get("conditional_evidence")
            )


            st.markdown("#### Recommended Next Step")


            st.info(
                evidence.get("next_step")
                or "No recommendation available."
            )


            st.markdown("#### Supporting Citations")


            evidence_list(
                evidence.get("citations")
            )


    st.caption(
        "AI specialist findings are advisory. "
        "Final claim decisions require human review."
    )



# ==================================================
# Preliminary Assessment Report
# ==================================================


def render_report(report):


    if not report:


        st.info(
            "No preliminary assessment is available for this claim yet."
        )


        return


    st.subheader("Preliminary assessment")


    # ----------------------------------------------
    # Assessment summary
    # ----------------------------------------------


    a, b, c = st.columns(3)


    with a:
        info_card(
            "Claim",
            report.get("claim_id") or "N/A"
        )


    with b:
        info_card(
            "Coverage",
            report.get("coverage_result"),
            status=True
        )


    estimate = report.get("estimate") or {}


    with c:
        info_card(
            "Indicative repair cost",
            money(estimate.get("total_estimate"))
        )


    st.markdown("**Incident summary**")


    st.write(
        report.get("summary")
        or "Not available"
    )


    st.markdown("**Policy explanation**")


    st.write(
        report.get("policy_reason")
        or "Not available"
    )


    # ----------------------------------------------
    # Repair estimate
    # ----------------------------------------------


    if estimate:


        with st.expander("💰 Repair estimate breakdown"):


            fields = [
                ("Parts", "parts_cost"),
                ("Labour", "labour_cost"),
                ("Subtotal", "subtotal"),
                ("Tax", "tax_amount"),
                ("Total", "total_estimate")
            ]


            for title, key in fields:


                if isinstance(
                    estimate.get(key),
                    (int, float)
                ):


                    st.write(
                        f"**{title}:** {money(estimate[key])}"
                    )


            st.caption(
                estimate.get("calculation_note")
                or "Indicative estimate only, not a settlement."
            )


    # ----------------------------------------------
    # Recorded evidence
    # ----------------------------------------------


    st.markdown("### Evidence Overview")


    a, b = st.columns(2)


    with a:


        st.markdown("**Missing evidence recorded in claim**")


        evidence_list(
            report.get("missing_information")
        )


    with b:


        st.markdown("**Conditional evidence**")


        evidence_list(
            report.get("conditional_evidence")
        )


    # ----------------------------------------------
    # Multi-agent specialist analysis
    # ----------------------------------------------


    if (
        report.get("policy_specialist")
        or report.get("evidence_specialist")
    ):


        st.divider()


        render_specialist_findings(report)


    # ----------------------------------------------
    # Retrieved supporting documents
    # ----------------------------------------------


    passages = report.get("retrieved_evidence") or []


    if passages:


        st.divider()


        with st.expander(
            f"📚 Supporting evidence ({len(passages)} passages)"
        ):


            for index, item in enumerate(passages, 1):


                if not isinstance(item, dict):
                    continue


                page = item.get("page")


                location = (
                    f" · Page {page + 1}"
                    if isinstance(page, int)
                    else ""
                )


                document_id = (
                    item.get("document_id")
                    or "Document"
                )


                st.markdown(
                    f"**{index}. {document_id}{location}**"
                )


                st.caption(
                    item.get("content") or ""
                )


    # ----------------------------------------------
    # Human decision
    # ----------------------------------------------


    human = report.get("human_decision")


    if isinstance(human, dict):


        st.divider()


        st.markdown("### Human Review Decision")


        st.markdown(
            f"**Decision:** {pill(human.get('decision'))}",
            unsafe_allow_html=True
        )


        st.write(
            "**Reason:**",
            human.get("reason") or "Not provided"
        )


    st.divider()


    st.caption(
        "This is a preliminary assessment. "
        "AI specialist findings are advisory and do not represent "
        "final insurance claim approval, payout, or settlement."
    )



# ==================================================
# Assessment Panel
# ==================================================


def assessment_panel(claim_id, role, saved_report=None):


    key = f"assessment_{role}_{claim_id}"


    st.markdown("#### Preliminary claim assessment")


    st.caption(
        "Runs a fresh assessment using policy checks, "
        "evidence retrieval, and parallel AI specialists. "
        "It does not submit the claim for human review."
    )


    if st.button(
        "Run assessment",
        type="primary",
        key=f"assess_{role}_{claim_id}"
    ):


        with st.spinner(
            "Analyzing policy coverage and evidence with AI specialists..."
        ):


            result = api(
                "POST",
                f"/claims/{claim_id}/preliminary-assessment",
                role=role
            )


            if result is not None:


                if result.get("preliminary_report"):


                    st.session_state[key] = result[
                        "preliminary_report"
                    ]


                    st.success(
                        "Assessment generated successfully."
                    )


                else:


                    st.session_state.pop(key, None)


                    st.warning(
                        f"Workflow returned "
                        f"'{result.get('status', 'unknown')}' "
                        "without a preliminary report."
                    )


    report = st.session_state.get(key) or saved_report


    render_report(report)





# ==================================================
# Claim Details
# ==================================================


def render_claim_details(claim, *, officer=False):


    claim_id = claim["claim_id"]


    st.subheader(f"Claim {claim_id}")


    a, b, c = st.columns(3)


    with a:
        info_card(
            "Claim status",
            claim.get("claim_status"),
            status=True
        )


    with b:
        info_card(
            "Review status",
            claim.get("review_status"),
            status=True
        )


    with c:
        info_card(
            "Policy",
            claim.get("policy_number") or "N/A"
        )


    if st.session_state.get("role") == "Claims Officer":
        incident, assessment, review = st.tabs([
            "📋 Incident",
            "🧾 Assessment",
            "✅ Human review"
        ])
    else:
        (incident,) = st.tabs(["📋 Incident"])
        assessment = None
        review = None


    # ----------------------------------------------
    # Incident tab
    # ----------------------------------------------


    with incident:


        st.write(
            "**Description:**",
            claim.get("reported_description") or "Not available"
        )


        st.write(
            "**Date:**",
            claim.get("incident_date") or "N/A"
        )


        st.write(
            "**Vehicle:**",
            claim.get("vehicle_type") or "N/A"
        )


        st.write(
            "**Damage:**",
            str(claim.get("damage_type") or "N/A").replace("_", " ")
        )


        st.write(
            "**Severity:**",
            claim.get("severity") or "N/A"
        )


        st.write(
            "**Reported amount:**",
            money(claim.get("estimated_damage_amount"))
        )


        a, b = st.columns(2)


        with a:


            st.markdown("**Evidence present**")


            evidence_list(
                claim.get("evidence_present")
            )


        with b:


            st.markdown("**Evidence missing**")


            evidence_list(
                claim.get("evidence_missing")
            )


    # ----------------------------------------------
    # Assessment tab
    # ----------------------------------------------


    if assessment is None:
        return

    with assessment:


        assessment_panel(
            claim_id,
            "claims_officer" if officer else "claims_reviewer",
            claim.get("preliminary_report")
        )


    # ----------------------------------------------
    # Human review tab
    # ----------------------------------------------


    with review:


        st.write(
            "**Review ID:**",
            claim.get("review_id") or "Not assigned"
        )


        if claim.get("reviewer_decision"):


            st.markdown(
                f"**Decision:** "
                f"{pill(claim.get('reviewer_decision'))}",
                unsafe_allow_html=True
            )


            st.write(
                "**Reason:**",
                claim.get("reviewer_reason") or "Not provided"
            )


        elif claim.get("review_status") == "pending_human_review":


            st.info(
                "Awaiting a human reviewer decision."
            )


        else:


            st.info(
                "No reviewer decision recorded yet."
            )


        if officer and claim.get("review_status") == "not_submitted":


            st.caption(
                "Submitting for human review starts a separate "
                "workflow and creates a reviewer task."
            )


            if st.button(
                "Submit for human review",
                type="primary",
                key=f"submit_{claim_id}"
            ):


                result = api(
                    "POST",
                    f"/claims/{claim_id}/submit-for-review",
                    user_header="officer_01"
                )


                if result:


                    st.toast(
                        f"Review submitted: {result.get('review_id')}",
                        icon="✅"
                    )


                    st.rerun()



# ==================================================
# Claims Dashboard
# ==================================================


def claim_matches(claim, query):


    if not query:
        return True


    return any(
        query in str(claim.get(k) or "").lower()
        for k in (
            "claim_id",
            "policy_number",
            "damage_type"
        )
    )



def claim_list(admin=False):


    user_id = REVIEWER if admin else OFFICER


    claims = api(
        "GET",
        "/claims",
        params={"user_id": user_id}
    )


    if claims is None:
        return


    pending = sum(
        c.get("review_status") in {
            "pending_human_review",
            "needs_review"
        }
        for c in claims
    )


    approved = sum(
        c.get("reviewer_decision") == "approve"
        for c in claims
    )


    needs_info = sum(
        c.get("reviewer_decision") == "request_more_information"
        for c in claims
    )


    cards = [
        ("Total claims", len(claims), ICON_LAYERS, "blue"),
        ("Pending review", pending, ICON_CLOCK, "amber"),
        ("Approved", approved, ICON_CHECK, "green"),
        ("Needs information", needs_info, ICON_INFO, "blue")
    ]


    for col, (label, value, icon, tone) in zip(
        st.columns(4),
        cards
    ):


        with col:
            kpi_card(label, value, icon, tone)


    if not claims:


        st.info("No claims found.")
        return


    top_query = (
        st.session_state.get("top_search") or ""
    ).strip().lower()


    with st.container(key="explorer"):


        st.subheader("Claim explorer")


        a, b = st.columns([2, 1])


        with a:


            search = st.text_input(
                "Search claims",
                placeholder="Claim ID, policy or damage",
                key=f"search_{admin}"
            ).strip().lower()


        with b:


            options = ["All"] + sorted({
                c.get("review_status") or "not_submitted"
                for c in claims
            })


            selected = st.selectbox(
                "Review status",
                options,
                format_func=lambda s: (
                    "All" if s == "All" else badge(s)
                ),
                key=f"filter_{admin}"
            )


        visible = [
            c for c in claims
            if (
                selected == "All"
                or (c.get("review_status") or "not_submitted") == selected
            )
            and claim_matches(c, search)
            and claim_matches(c, top_query)
        ]


        st.caption(
            f"Showing {len(visible)} of {len(claims)} claims"
        )


        if not visible:


            st.info(
                "No claims match your search or filters."
            )
            return


        rows = [
            {
                "Claim ID": c.get("claim_id"),
                "Policy": c.get("policy_number") or "N/A",
                "Damage": str(
                    c.get("damage_type") or "N/A"
                ).replace("_", " ").title(),
                "Claim status": c.get("claim_status"),
                "Review status": (
                    c.get("review_status") or "not_submitted"
                )
            }
            for c in visible
        ]


        html_table(
            ["Claim ID", "Policy", "Damage", "Claim status", "Review status"],
            rows,
            status_cols={"Claim status", "Review status"}
        )


        st.caption(
            "Select a claim below to view its incident, "
            "assessment and review details."
        )


        ids = [
            c["claim_id"]
            for c in visible
        ]


        selection_key = f"selected_{admin}"


        choices = [None] + ids


        current_selection = st.session_state.get(
            selection_key
        )


        index = (
            choices.index(current_selection)
            if current_selection in ids
            else 0
        )


        chosen = st.selectbox(
            "Open claim details",
            choices,
            index=index,
            format_func=lambda x: (
                "Choose a claim..." if x is None else x
            ),
            key=f"claim_table_select_{admin}"
        )


        st.session_state[selection_key] = chosen


    if chosen:


        st.write("")


        detail = api(
            "GET",
            f"/claims/{chosen}",
            params={"user_id": user_id}
        )


        if detail:


            with st.container(border=True, key="claim_detail"):


                render_claim_details(
                    detail,
                    officer=not admin
                )



# ==================================================
# Claim Registration
# ==================================================


def create_claim():


    st.subheader("Register a new claim")


    st.caption(
        "Claim registration and assessment are separate steps."
    )


    if st.session_state.get("claim_created_notice"):


        st.success(
            f"Claim "
            f"{st.session_state.pop('claim_created_notice')} "
            "created. Open My Claims to generate an "
            "assessment or submit for review."
        )


    form_version = st.session_state.get(
        "claim_form_version",
        0
    )


    with st.form(
        f"create_claim_form_{form_version}",
        clear_on_submit=False
    ):


        st.markdown("#### 01 · Policy & incident")


        a, b, c = st.columns(3)


        with a:


            claim_id = st.text_input(
                "Claim ID *",
                placeholder="CLM-2002"
            )


        with b:


            policy = st.selectbox(
                "Policy",
                [
                    f"POLICY-{n}"
                    for n in range(5001, 5011)
                ]
            )


        with c:


            incident_date = st.date_input(
                "Incident date",
                max_value=date.today()
            )


        st.caption(
            "Choose a policy number that exists "
            "in your policies.json dataset."
        )


        st.markdown("#### 02 · Damage")


        a, b, c = st.columns(3)


        with a:


            vehicle = st.selectbox(
                "Vehicle type",
                ["hatchback", "sedan", "SUV"]
            )


        with b:


            damage = st.selectbox(
                "Damage type",
                [
                    "front_bumper",
                    "rear_bumper",
                    "windscreen",
                    "rear_door",
                    "side_mirror",
                    "front_fender",
                    "engine_failure",
                    "theft",
                    "fire_damage"
                ],
                format_func=lambda x: (
                    x.replace("_", " ").title()
                )
            )


        with c:


            severity = st.selectbox(
                "Severity",
                [
                    "minor",
                    "moderate",
                    "major"
                ]
            )


        amount = st.number_input(
            "Reported damage amount (₹)",
            min_value=0,
            step=1000
        )


        description = st.text_area(
            "Incident description *"
        )


        st.markdown("#### 03 · Evidence")


        a, b = st.columns(2)


        with a:


            present = st.text_input(
                "Evidence present (comma-separated)"
            )


        with b:


            missing = st.text_input(
                "Evidence missing (comma-separated)"
            )


        if st.form_submit_button(
            "Create claim",
            type="primary"
        ):


            if not claim_id.strip() or not description.strip():


                st.warning(
                    "Claim ID and description are required."
                )


            else:


                body = {
                    "claim_id": claim_id.strip().upper(),
                    "user_id": OFFICER,
                    "policy_number": policy,
                    "incident_date": incident_date.isoformat(),
                    "vehicle_type": vehicle,
                    "damage_type": damage,
                    "severity": severity,
                    "reported_description": description.strip(),
                    "estimated_damage_amount": int(amount),
                    "evidence_present": [
                        x.strip()
                        for x in present.split(",")
                        if x.strip()
                    ],
                    "evidence_missing": [
                        x.strip()
                        for x in missing.split(",")
                        if x.strip()
                    ]
                }


                result = api(
                    "POST",
                    "/claims",
                    body=body
                )


                if result:


                    st.session_state[
                        "claim_created_notice"
                    ] = result.get(
                        "claim_id",
                        body["claim_id"]
                    )


                    st.session_state[
                        "claim_form_version"
                    ] = form_version + 1


                    st.rerun()



# ==================================================
# Gemini AI Assistant
# ==================================================


def chat_screen():


    user_id = (
        OFFICER
        if st.session_state.role == "Claims Officer"
        else REVIEWER
    )


    st.subheader("Gemini AI Assistant")


    st.caption(
        "Ask about policies, procedures and claim information."
    )


    chats = api(
        "GET",
        f"/users/{user_id}/chats"
    )


    if chats is None:
        return


    with st.expander(
        "➕ New conversation",
        expanded=not bool(chats)
    ):


        with st.form(
            "new_chat",
            clear_on_submit=True
        ):


            title = st.text_input(
                "Title",
                placeholder="Motor insurance questions"
            )


            if st.form_submit_button(
                "Create conversation",
                type="primary"
            ):


                created = api(
                    "POST",
                    "/chats",
                    body={
                        "user_id": user_id,
                        "title": title.strip() or "New chat"
                    }
                )


                if created:


                    st.session_state[
                        f"active_chat_{user_id}"
                    ] = created["chat_id"]


                    st.rerun()


    if not chats:


        st.info(
            "Create a conversation to begin."
        )
        return


    ids = [
        c["chat_id"]
        for c in chats
    ]


    key = f"active_chat_{user_id}"


    if st.session_state.get(key) not in ids:
        st.session_state[key] = ids[-1]


    chosen = st.selectbox(
        "Conversation",
        ids,
        index=ids.index(st.session_state[key]),
        format_func=lambda i: next(
            (
                c.get("title") or str(i)
                for c in chats
                if c["chat_id"] == i
            ),
            str(i)
        ),
        key=f"chat_select_{user_id}"
    )


    st.session_state[key] = chosen


    history = api(
        "GET",
        f"/chats/{chosen}",
        params={"user_id": user_id}
    )


    if history is None:
        return


    for msg in history.get("messages", []):


        with st.chat_message(
            "user"
            if msg.get("role") == "user"
            else "assistant"
        ):


            st.markdown(
                msg.get("content", "")
            )


    question = st.chat_input(
        "Ask ClaimOrbit AI...",
        key=f"input_{user_id}"
    )


    if question and question.strip():


        with st.spinner("Preparing answer..."):


            role = (
                "claims_officer"
                if st.session_state.role == "Claims Officer"
                else "claims_reviewer"
            )


            result = api(
                "POST",
                "/assistant/query",
                body={
                    "question": question.strip(),
                    "user_id": user_id,
                    "chat_id": chosen,
                    "role": role
                }
            )


            if result:
                st.rerun()



# ==================================================
# Pending Human Reviews
# ==================================================


def pending_reviews():


    st.subheader("Human review queue")


    reviews = api(
        "GET",
        "/reviews/pending",
        user_header=REVIEWER
    )


    if reviews is None:
        return


    kpi_card(
        "Awaiting reviewer decision",
        len(reviews),
        ICON_CLOCK,
        "amber"
    )


    st.write("")


    if not reviews:


        st.success("No pending reviews.")
        return


    rows = [
        {
            "Review ID": r.get("review_id"),
            "Claim ID": r.get("claim_id"),
            "Created": display_datetime(
                r.get("created_at")
            ),
            "Status": "pending_human_review"
        }
        for r in reviews
    ]


    html_table(
        ["Review ID", "Claim ID", "Created", "Status"],
        rows,
        status_cols={"Status"}
    )


    st.caption(
        "Choose a review to inspect the assessment "
        "and record a decision."
    )


    review_id = st.selectbox(
        "Select review",
        [r["review_id"] for r in reviews],
        format_func=lambda i: (
            f"{next((r['claim_id'] for r in reviews if r['review_id'] == i), '')} · {i}"
        )
    )


    detail = api(
        "GET",
        f"/reviews/{review_id}",
        user_header=REVIEWER
    )


    if not detail:
        return


    st.write(
        "**Claim:**",
        detail.get("claim_id")
    )


    # LangGraph checkpoint assessment
    if detail.get("preliminary_report"):


        render_report(
            detail["preliminary_report"]
        )


    else:


        st.warning(
            "This review checkpoint has no preliminary report."
        )


    with st.form(
        f"review_form_{review_id}"
    ):


        decision = st.radio(
            "Decision",
            [
                "approve",
                "request_more_information",
                "reject"
            ],
            format_func=lambda x: {
                "approve": "✅ Approve",
                "request_more_information": "📩 Request more information",
                "reject": "❌ Reject",
            }[x],
            horizontal=True
        )


        reason = st.text_area(
            "Reason"
        )


        if st.form_submit_button(
            "Submit decision",
            type="primary"
        ):


            result = api(
                "POST",
                f"/reviews/{review_id}/decision",
                user_header=REVIEWER,
                body={
                    "decision": decision,
                    "reason": reason.strip(),
                    "new_recommendation": None
                }
            )


            if result:


                st.toast(
                    f"Review updated: "
                    f"{badge(result.get('status'))}",
                    icon="✅"
                )


                st.rerun()



# ==================================================
# Audit History
# ==================================================


def audit_history():


    st.subheader("Review audit history")


    claims = api(
        "GET",
        "/claims",
        params={"user_id": REVIEWER}
    )


    if claims is None:
        return


    records = []


    for claim in claims:


        if claim.get("review_id"):


            entries = api(
                "GET",
                f"/cases/{claim['claim_id']}/audit",
                user_header=REVIEWER
            )


            if isinstance(entries, list):
                records.extend(entries)


    kpi_card(
        "Audit entries",
        len(records),
        ICON_LAYERS,
        "blue"
    )


    st.write("")


    if not records:


        st.info(
            "No completed decisions recorded."
        )
        return


    selected = st.selectbox(
        "Filter by claim",
        ["All"] + sorted({
            str(r.get("claim_id"))
            for r in records
        })
    )


    visible = [
        r for r in records
        if (
            selected == "All"
            or str(r.get("claim_id")) == selected
        )
    ]


    visible.sort(
        key=lambda r: str(
            r.get("created_at") or ""
        ),
        reverse=True
    )


    if not visible:


        st.info(
            "No audit entries match this filter."
        )
        return


    audit_rows = [
        {
            "Claim ID": r.get("claim_id"),
            "Decision": r.get("decision"),
            "Previous status": r.get("old_status"),
            "New status": r.get("new_status"),
            "Reviewer": r.get("reviewer_id") or "N/A",
            "Date / time": display_datetime(
                r.get("created_at")
            )
        }
        for r in visible
    ]


    html_table(
        [
            "Claim ID",
            "Decision",
            "Previous status",
            "New status",
            "Reviewer",
            "Date / time"
        ],
        audit_rows,
        status_cols={"Decision", "Previous status", "New status"}
    )


    st.caption(
        "Select an entry to see the recorded reason."
    )


    options = list(
        range(len(visible))
    )


    selected_entry = st.selectbox(
        "Audit entry",
        options,
        format_func=lambda i: (
            f"{visible[i].get('claim_id')} · "
            f"{badge(visible[i].get('decision'))} · "
            f"{display_datetime(visible[i].get('created_at'))}"
        )
    )


    record = visible[selected_entry]


    with st.container(border=True, key="audit_record"):


        st.markdown(
            f"**Claim:** {escape(record.get('claim_id'))}"
        )


        st.markdown(
            f"**Decision:** {pill(record.get('decision'))}",
            unsafe_allow_html=True
        )


        st.write(
            f"**Status change:** "
            f"{badge(record.get('old_status'))} → "
            f"{badge(record.get('new_status'))}"
        )


        st.write(
            "**Reviewer:**",
            record.get("reviewer_id") or "N/A"
        )


        st.write(
            "**Reason:**",
            record.get("reason") or "Not provided"
        )



# ==================================================
# Sidebar Navigation
# ==================================================


NAV_ICONS = {
    "My Claims": "bar_chart",
    "All Claims": "bar_chart",
    "Create Claim": "add",
    "Pending Reviews": "schedule",
    "Audit History": "history",
    "AI Assistant": "smart_toy"
}


with st.sidebar:


    st.markdown(
        f'<div class="brand">{LOGO}ClaimOrbit AI</div>'
        '<div class="brand-sub">INTELLIGENT  · MOTOR CLAIMS</div>',
        unsafe_allow_html=True
    )


    st.divider()


    role = st.session_state["role"]
    st.markdown(f"**Workspace:** {role}")
    if st.button("Logout", use_container_width=True):
        logout()


    st.divider()


    if role == "Claims Officer":


        screens = [
            "My Claims",
            "Create Claim",
            "AI Assistant"
        ]


        nav_key = "nav_officer"


    else:


        screens = [
            "All Claims",
            "Pending Reviews",
            "Audit History",
            "AI Assistant"
        ]


        nav_key = "nav_reviewer"


    name = st.radio(
        "Navigate",
        screens,
        format_func=lambda s: f":material/{NAV_ICONS[s]}: {s}",
        label_visibility="collapsed",
        key=nav_key
    )


    with st.container(key="sidebar_footer"):


        st.markdown(
            f'<div class="side-user">{ICON_USER}'
            f'<span>Demo user: '
            f'{OFFICER if role == "Claims Officer" else REVIEWER}'
            f'</span></div>'
            '<div class="side-note">Demo role switch only; '
            'no verified authentication or authorization.</div>',
            unsafe_allow_html=True
        )



# ==================================================
# Top Bar
# ==================================================


CLAIM_SCREENS = {"My Claims", "All Claims"}


with st.container(key="topbar"):


    left, middle, right = st.columns(
        [4, 5, 1.2],
        vertical_alignment="center"
    )


    with left:


        st.markdown(
            f'<div class="crumb">ClamOrbit AI'
            f'<span>›</span><b>{escape(name)}</b></div>',
            unsafe_allow_html=True
        )


    with middle:


        if name in CLAIM_SCREENS:


            st.text_input(
                "Search claims",
                placeholder="Search claims by ID, policy or damage...",
                key="top_search",
                label_visibility="collapsed"
            )


    with right:


        initials = "U1" if role == "Claims Officer" else "R1"


        st.markdown(
            f'<div class="avatar-wrap"><div class="avatar">{initials}</div>'
            f'{ICON_CHEVRON}</div>',
            unsafe_allow_html=True
        )



# ==================================================
# Main Page
# ==================================================


subtitle = {


    "My Claims":
        "Track your claims and generate assessments",


    "All Claims":
        "Review claim activity across the workspace",


    "Create Claim":
        "Register a motor incident",


    "Pending Reviews":
        "Make and record human decisions",


    "Audit History":
        "Trace review decisions",


    "AI Assistant":
        "Your policy and claims knowledge companion"


}[name]



with st.container(key="page"):


    st.markdown(
        f'<div class="hero">'
        f'<small>{escape(role)} workspace</small>'
        f'<h1>{escape(name)}</h1>'
        f'<p>{escape(subtitle)}</p>'
        f'</div>',
        unsafe_allow_html=True
    )


    # ------------------------------------------
    # Page Routing
    # ------------------------------------------


    if name in CLAIM_SCREENS:


        claim_list(
            admin=name == "All Claims"
        )


    elif name == "Create Claim":


        create_claim()


    elif name == "AI Assistant":


        chat_screen()


    elif name == "Pending Reviews":


        pending_reviews()


    elif name == "Audit History":


        audit_history()
