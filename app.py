
import streamlit as st
import pandas as pd
import sqlite3
import random
import re
import html
from pathlib import Path
from collections import Counter

# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="PhishCoach",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "phishing_emails.csv"
DB_PATH = BASE_DIR / "phishcoach_progress.db"

REQUIRED_COLUMNS = [
    "email_id",
    "subject",
    "sender",
    "body",
    "category",
    "difficulty",
    "is_phishing",
    "explanation"
]


# ============================================================
# STYLING — PURPLE AND BLACK
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&family=Fredoka:wght@500;600;700&display=swap');

:root {
    --bg: #100d16;
    --bg2: #17121f;
    --surface: #211a2c;
    --surface2: #2b2038;
    --surface3: #352744;
    --ink: #f4efff;
    --muted: #b7a9c9;
    --purple: #a982e8;
    --purple-dark: #8055c7;
    --purple-light: #c7a9ff;
    --purple-soft: #302341;
    --line: #49365e;
    --success: #8fd6b0;
    --warning: #f0c477;
    --danger: #f08b9b;
}

/* Main application background */
html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    color: var(--ink);
}

html, body {
    background: var(--bg) !important;
    color-scheme: dark;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: var(--bg) !important;
    color: var(--ink) !important;
}

[data-testid="stHeader"] {
    background: var(--bg) !important;
}

[data-testid="stMain"] .block-container {
    max-width: 1300px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* General text */
h1, h2, h3, h4, h5, h6 {
    color: var(--ink) !important;
    font-family: 'Fredoka', sans-serif;
    font-weight: 600;
}

p, li, label, span, div {
    color: inherit;
}

.stMarkdown,
.stMarkdown p,
.stMarkdown li {
    color: var(--ink);
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: var(--muted) !important;
}

small {
    color: var(--muted) !important;
}

/* Sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {
    background: #17121f !important;
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.4rem 1rem;
}

[data-testid="stSidebar"] h2 {
    font-family: 'Fredoka', sans-serif;
    color: var(--purple-light) !important;
    font-size: 1.7rem;
    letter-spacing: .3px;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: var(--muted) !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: .3rem;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: .55rem .85rem;
    border-radius: 12px;
    font-weight: 700;
    border: 1px solid transparent;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: var(--purple-soft) !important;
    border-color: var(--line);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: #39294d !important;
    border-color: var(--purple-dark);
}

[data-testid="stSidebar"] [data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: 16px;
    padding: 10px 14px;
    box-shadow: none;
}

/* Page headings */
.main-title {
    font-family: 'Fredoka', sans-serif;
    color: var(--ink) !important;
    font-size: clamp(2.2rem, 4vw, 3.1rem);
    font-weight: 700;
    line-height: 1.1;
    margin: .2rem 0 .4rem;
}

.subtitle {
    color: var(--muted) !important;
    font-size: 1.08rem;
    margin-bottom: 1.6rem;
    font-weight: 600;
}

.badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    background: #302341 !important;
    color: var(--purple-light) !important;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .8px;
    margin-bottom: 10px;
    border: 1px solid var(--line);
}

/* Cards */
.section-card,
.info-card,
.warning-card,
.success-card {
    animation: pop .3s ease both;
}

.section-card {
    background: #211a2c !important;
    color: var(--ink) !important;
    border: 1px solid var(--line);
    padding: 22px 26px;
    border-radius: 20px;
    margin: 12px 0 18px;
    line-height: 1.75;
    box-shadow: 0 8px 24px rgba(0, 0, 0, .22);
}

.hero-card {
    background: linear-gradient(135deg, #302341 0%, #211a2c 100%) !important;
    border: 1px solid #624783;
    border-radius: 24px;
    padding: 26px 30px;
    display: flex;
    align-items: center;
    gap: 22px;
    margin: 8px 0 22px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, .25);
}

.hero-eyebrow {
    color: var(--purple-light) !important;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 1.4px;
    text-transform: uppercase;
}

.hero-title {
    font-family: 'Fredoka', sans-serif;
    font-size: 28px;
    font-weight: 700;
    color: var(--ink) !important;
    margin: 4px 0;
}

.hero-text {
    color: var(--muted) !important;
    font-weight: 600;
}

.info-card {
    background: #2b2038 !important;
    color: #e6d8ff !important;
    border: 1px solid #624783;
    border-radius: 18px;
    padding: 18px 22px;
    margin: 12px 0;
    line-height: 1.7;
}

.warning-card {
    background: #392b26 !important;
    color: #f4d8b0 !important;
    border: 1px solid #77553b;
    border-radius: 16px;
    padding: 13px 18px;
    margin: 9px 0;
    line-height: 1.6;
    font-weight: 600;
}

.success-card {
    background: #20352d !important;
    color: #b9efd0 !important;
    border: 1px solid #416b55;
    border-radius: 16px;
    padding: 13px 18px;
    margin: 9px 0;
    line-height: 1.6;
    font-weight: 600;
}

.small-muted {
    color: var(--muted) !important;
    font-size: .86rem;
}

/* Metrics */
[data-testid="stMetric"] {
    background: #211a2c !important;
    border: 1px solid var(--line) !important;
    border-radius: 18px;
    padding: 16px 20px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, .2);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: var(--muted) !important;
    font-weight: 800;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: var(--purple-light) !important;
    font-family: 'Fredoka', sans-serif;
    font-weight: 700;
}

/* Form fields */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
    background: #211a2c !important;
    color: var(--ink) !important;
    border: 1px solid #624783 !important;
    border-radius: 12px !important;
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #9c8cac !important;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--purple) !important;
    box-shadow: 0 0 0 2px rgba(169, 130, 232, .2) !important;
}

/* Selectbox text and dropdown */
[data-baseweb="select"] *,
[data-baseweb="popover"] *,
[data-baseweb="menu"] * {
    color: var(--ink) !important;
}

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[data-baseweb="menu"] ul {
    background: #211a2c !important;
    border: 1px solid var(--line) !important;
}

[data-baseweb="menu"] li:hover {
    background: #39294d !important;
}

/* Radio buttons and checkboxes */
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {
    color: var(--ink) !important;
}

[data-testid="stRadio"] label:hover,
[data-testid="stCheckbox"] label:hover {
    color: var(--purple-light) !important;
}

[data-testid="stRadio"] input,
[data-testid="stCheckbox"] input {
    accent-color: var(--purple);
}

/* Buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] button {
    background: #8055c7 !important;
    color: #ffffff !important;
    border: 1px solid #a982e8 !important;
    border-radius: 12px;
    padding: .65rem 1.5rem;
    font-weight: 800;
    font-family: 'Nunito', sans-serif;
    box-shadow: 0 5px 14px rgba(0, 0, 0, .25);
    transition: background .18s ease, border-color .18s ease;
}

div.stButton > button p,
div[data-testid="stFormSubmitButton"] button p {
    color: #ffffff !important;
}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: #966ed8 !important;
    color: #ffffff !important;
    border-color: #c7a9ff !important;
}

div.stButton > button:active {
    background: #6942a8 !important;
}

/* Progress bar */
[data-testid="stProgressBar"] > div {
    background: #302341 !important;
    border-radius: 99px;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #8055c7, #c7a9ff) !important;
    border-radius: 99px;
}

/* Expanders */
[data-testid="stExpander"],
[data-testid="stExpander"] details,
details {
    background: #211a2c !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span {
    color: var(--ink) !important;
    font-weight: 800;
}

[data-testid="stExpander"] summary:hover {
    color: var(--purple-light) !important;
}

[data-testid="stExpander"] details > div {
    background: #211a2c !important;
    color: var(--ink) !important;
}

/* Alerts and notifications */
[data-testid="stAlert"],
[data-testid="stNotification"],
[data-testid="stToast"] {
    background: #2b2038 !important;
    color: var(--ink) !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: var(--ink) !important;
}

/* Code blocks */
code,
[data-testid="stCode"],
[data-testid="stCode"] *,
.stCodeBlock,
.stCodeBlock *,
pre,
pre code {
    background: #211a2c !important;
    color: #dfcaff !important;
    border-color: #624783 !important;
}

[data-testid="stCode"],
.stCodeBlock,
pre {
    border: 1px solid #624783 !important;
    border-radius: 12px !important;
}

/* Tables and dataframe containers */
[data-testid="stDataFrame"],
[data-testid="stDataFrame"] > div,
[data-testid="stTable"],
[data-testid="stTable"] > div {
    background: #211a2c !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
    overflow: hidden;
}

/* Tabs */
[data-testid="stTabs"] [role="tablist"] {
    background: #17121f !important;
    border-bottom: 1px solid var(--line);
}

[data-testid="stTabs"] button {
    color: var(--muted) !important;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--purple-light) !important;
    border-bottom-color: var(--purple) !important;
}

/* Dividers */
hr,
[data-testid="stDivider"] {
    border-color: var(--line) !important;
}

/* Links */
a {
    color: var(--purple-light) !important;
}

/* Charts and general widget containers */
[data-testid="stVerticalBlock"] > div {
    color: var(--ink);
}

[data-testid="stPlotlyChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
    background: #211a2c !important;
    border-radius: 14px;
}

/* Form containers */
[data-testid="stForm"] {
    background: #211a2c !important;
    border: 1px solid var(--line) !important;
    border-radius: 16px !important;
    padding: 18px !important;
}

/* Keep all text readable inside custom cards */
.section-card *,
.info-card *,
.warning-card *,
.success-card *,
.hero-card * {
    color: inherit;
}

@keyframes pop {
    from {
        opacity: 0;
        transform: translateY(6px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (max-width: 768px) {
    [data-testid="stMain"] .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .section-card {
        padding: 16px;
    }

    .main-title {
        font-size: 2rem;
    }

    .hero-card {
        flex-direction: column;
        text-align: center;
    }
}
</style>
""", unsafe_allow_html=True)


PAGE_EMOJI = {
    "Dashboard": "🏡", "Email Analyzer": "🔍", "Phishing Quiz": "🎣",
    "My Progress": "🌱", "Learning Center": "📚", "Safety Checklist": "✅",
    "Dataset Explorer": "🧸",
}


def page_header(title, subtitle):
    st.markdown(
        '<div class="badge"> PHISHCOACH · LEARN • CHECK • PROTECT</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="main-title">{safe_text(title)}'
        f'</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="subtitle">{safe_text(subtitle)}</div>',
        unsafe_allow_html=True
    )


def safe_text(value):
    return html.escape(str(value))


# ============================================================
# DATABASE: SAVE QUIZ PROGRESS
# ============================================================

def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id TEXT,
                category TEXT,
                difficulty TEXT,
                correct INTEGER,
                selected_answer INTEGER,
                correct_answer INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_attempt(email, category, difficulty, correct,
                 selected_answer, correct_answer):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO quiz_history
            (email_id, category, difficulty, correct,
             selected_answer, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(email),
            str(category),
            str(difficulty),
            int(correct),
            int(selected_answer),
            int(correct_answer)
        ))


def get_history():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM quiz_history ORDER BY id DESC",
            conn
        )


initialize_database()


# ============================================================
# LOAD AND VALIDATE CSV
# ============================================================

@st.cache_data
def load_dataset(file_path, modified_time):
    data = pd.read_csv(file_path, dtype={"email_id": str})

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            "Missing required CSV columns: " + ", ".join(missing)
        )

    data = data[REQUIRED_COLUMNS].copy()

    for column in REQUIRED_COLUMNS:
        if data[column].dtype == "object":
            data[column] = data[column].fillna("").astype(str).str.strip()

    data["is_phishing"] = pd.to_numeric(
        data["is_phishing"], errors="coerce"
    )

    if data["is_phishing"].isna().any():
        raise ValueError("The is_phishing column contains invalid values.")

    if not data["is_phishing"].isin([0, 1]).all():
        raise ValueError("is_phishing must contain only 0 or 1.")

    if data["email_id"].duplicated().any():
        raise ValueError("Duplicate email IDs were found.")

    if (data[REQUIRED_COLUMNS] == "").any().any():
        raise ValueError("Some required CSV fields are blank.")

    data["is_phishing"] = data["is_phishing"].astype(int)

    return data


if not CSV_PATH.exists():
    st.error(
        "Could not find phishing_emails.csv. "
        "Place it in the same folder as app.py."
    )
    st.stop()

try:
    dataset = load_dataset(str(CSV_PATH), CSV_PATH.stat().st_mtime)
except Exception as error:
    st.error(f"Dataset error: {error}")
    st.stop()


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "quiz_queue": [],
    "quiz_index": 0,
    "quiz_score": 0,
    "quiz_total": 0,
    "quiz_finished": False,
    "quiz_mode": "All Categories",
    "quiz_generation": 0,
    "analyzer_history": [],
    "checklist_result": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# SENDER ADDRESS ANALYSIS
# ============================================================

KNOWN_COMPANY_NAMES = [
    "paypal",
    "amazon",
    "netflix",
    "microsoft",
    "google",
    "fedex",
    "dropbox",
    "starbucks"
]


def levenshtein_distance(first, second):
    """Calculate simple edit distance between two strings."""
    if len(first) < len(second):
        return levenshtein_distance(second, first)

    previous = list(range(len(second) + 1))

    for i, char_a in enumerate(first):
        current = [i + 1]

        for j, char_b in enumerate(second):
            insertions = previous[j + 1] + 1
            deletions = current[j] + 1
            substitutions = previous[j] + (char_a != char_b)

            current.append(
                min(insertions, deletions, substitutions)
            )

        previous = current

    return previous[-1]


def analyze_sender(sender):
    findings = []
    sender = sender.strip().lower()

    if not sender or "@" not in sender:
        return ["The sender address does not appear to be a valid email format."]

    local_part, domain = sender.rsplit("@", 1)

    if not local_part or not domain or "." not in domain:
        findings.append("The sender address has an unusual format.")
        return findings

    domain_name = domain.split(".")[0]

    normalized = domain_name.replace("0", "o")
    normalized = normalized.replace("1", "l")
    normalized = normalized.replace("i", "l")

    simplified = re.sub(r"[^a-z]", "", normalized)

    matched_company = None

    for company in KNOWN_COMPANY_NAMES:
        distance = levenshtein_distance(simplified, company)

        if simplified == company:
            matched_company = company
            break

        if distance == 1 and len(company) >= 5:
            matched_company = company
            break

    if matched_company:
        findings.append(
            f"The domain resembles the company name '{matched_company}'. "
            "Check the official domain independently before trusting it."
        )

    if re.search(r"[0-9]", domain_name):
        if matched_company:
            findings.append(
                "The domain uses numbers that may replace letters "
                "in a familiar company name."
            )

    if "-" in domain_name and matched_company:
        findings.append(
            "The domain includes a hyphen in a company-like name."
        )

    if re.search(r"[._+-]", local_part):
        findings.append(
            "The sender uses symbols in the username. "
            "This is common and is not suspicious by itself."
        )

    if re.search(r"\d", local_part):
        findings.append(
            "The username contains numbers. This is common for personal "
            "email addresses and is not proof of phishing."
        )

    if not findings:
        findings.append(
            "No obvious lookalike pattern was detected. "
            "This does not verify that the sender is legitimate."
        )

    return findings


# ============================================================
# EMAIL TEXT ANALYSIS
# ============================================================

def analyze_email(subject, sender, body):
    full_text = f"{subject} {body}".lower()

    warnings = []
    score = 0

    sender_findings = analyze_sender(sender)

    for finding in sender_findings:
        if (
            "resembles the company" in finding
            or "numbers that may replace" in finding
            or "hyphen in a company-like" in finding
        ):
            warnings.append(finding)
            score += 3

    patterns = [
        (
            r"urgent|immediately|act now|expires soon|final warning",
            "The message uses urgent language to pressure the reader.",
            2
        ),
        (
            r"password|login credentials|verify your account|sign in",
            "The message asks the reader to interact with an account.",
            2
        ),
        (
            r"gift card|wire transfer|payment required|send money",
            "The message mentions money or unusual payment methods.",
            3
        ),
        (
            r"account suspended|account locked|unusual activity",
            "The message uses an account warning that may create fear.",
            2
        ),
        (
            r"click here|open the link|follow this link",
            "The message encourages the reader to follow a link.",
            1
        ),
        (
            r"confirm your identity|social security|bank details",
            "The message may be requesting sensitive personal information.",
            3
        ),
        (
            r"attachment|attached file|download the file",
            "The message refers to an attachment or download.",
            1
        )
    ]

    for pattern, explanation, points in patterns:
        if re.search(pattern, full_text):
            warnings.append(explanation)
            score += points

    links = re.findall(
        r"(?:https?://|www\.)\S+",
        f"{subject} {body}",
        flags=re.IGNORECASE
    )

    if links:
        warnings.append(
            f"The message contains {len(links)} visible web address(es). "
            "Inspect links independently; do not open them just to test them."
        )
        score += 1

    score = min(score, 10)

    if score >= 7:
        risk = "High"
    elif score >= 4:
        risk = "Medium"
    else:
        risk = "Low"

    return {
        "score": score,
        "risk": risk,
        "warnings": warnings,
        "links": links,
        "sender_findings": sender_findings
    }


# ============================================================
# QUIZ FUNCTIONS
# ============================================================

def build_quiz_queue(data, category=None):
    if category and category != "All Categories":
        data = data[data["category"] == category]

    phishing = data[data["is_phishing"] == 1].to_dict("records")
    legitimate = data[data["is_phishing"] == 0].to_dict("records")

    random.shuffle(phishing)
    random.shuffle(legitimate)

    queue = []
    last_answer = None
    streak = 0

    while phishing or legitimate:
        available = []

        if phishing and not (last_answer == 1 and streak >= 2):
            available.append(1)

        if legitimate and not (last_answer == 0 and streak >= 2):
            available.append(0)

        if not available:
            available = [
                label for label, items in [
                    (1, phishing),
                    (0, legitimate)
                ] if items
            ]

        chosen = random.choice(available)

        if chosen == 1:
            item = phishing.pop()
        else:
            item = legitimate.pop()

        queue.append(item)

        if chosen == last_answer:
            streak += 1
        else:
            last_answer = chosen
            streak = 1

    return queue


def start_quiz(category="All Categories"):
    st.session_state.quiz_generation += 1
    st.session_state.quiz_mode = category
    st.session_state.quiz_queue = build_quiz_queue(
        dataset, category
    )
    st.session_state.quiz_index = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_total = 0
    st.session_state.quiz_finished = False


# ============================================================
# NAVIGATION
# ============================================================

st.sidebar.markdown("## PhishCoach")
st.sidebar.caption("Your friendly helper for spotting sneaky emails ")

pages = [
    "Dashboard",
    "Email Analyzer",
    "Phishing Quiz",
    "My Progress",
    "Learning Center",
    "Safety Checklist",
    "Dataset Explorer"
]

page = st.sidebar.radio(
    "Navigation",
    pages,
    key="page",
    format_func=lambda p: f"{PAGE_EMOJI[p]}  {p}"
)

st.sidebar.divider()

st.sidebar.markdown("### Your Dataset")
st.sidebar.metric("Email examples", len(dataset))
st.sidebar.metric(
    "Phishing examples",
    int(dataset["is_phishing"].sum())
)
st.sidebar.metric(
    "Legitimate examples",
    int((dataset["is_phishing"] == 0).sum())
)

st.sidebar.divider()
st.sidebar.caption("PhishCoach is an educational tool, not a security scanner. ")


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    page_header(
        "Dashboard",
        "Your phishing-awareness training overview."
    )

    st.markdown(
        '<div class="hero-card">'
        '<div class="hero-emoji"></div>'
        '<div>'
        '<div class="hero-eyebrow">Your cozy practice space</div>'
        '<div class="hero-title">Think before you click! </div>'
        '<div class="hero-text">Build your phishing-awareness skills, '
        'spot sneaky patterns, and verify messages with confidence.</div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    history = get_history()

    total_attempts = len(history)
    correct_answers = int(history["correct"].sum()) if total_attempts else 0

    accuracy = (
        correct_answers / total_attempts * 100
        if total_attempts else 0
    )

    phishing_count = int(dataset["is_phishing"].sum())
    legitimate_count = int((dataset["is_phishing"] == 0).sum())

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Email Examples", len(dataset))
    col2.metric("Quiz Attempts", total_attempts)
    col3.metric("Correct Answers", correct_answers)
    col4.metric("Overall Accuracy", f"{accuracy:.1f}%")

    st.subheader("Dataset Overview")

    left, right = st.columns(2)

    with left:
        st.markdown("#### Example Types")
        st.bar_chart(pd.DataFrame({
            "Email Type": ["Phishing", "Legitimate"],
            "Count": [phishing_count, legitimate_count]
        }).set_index("Email Type"), color="#a982e8")

    with right:
        st.markdown("#### Difficulty Levels")
        difficulty_counts = dataset["difficulty"].value_counts()
        st.bar_chart(difficulty_counts, color="#c7a9ff")

    st.markdown("### Your Training Areas")

    category_counts = dataset["category"].value_counts()

    for category, count in category_counts.items():
        st.markdown(f"**{category}** — {count} examples")

    st.markdown("""
    <div class="info-card">
        <b>How to use PhishCoach</b><br>
        1. Analyze a sample email to learn about warning signs.<br>
        2. Practice identifying phishing and legitimate emails.<br>
        3. Review your weaker categories.<br>
        4. Use the safety checklist to practice making safer decisions.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# EMAIL ANALYZER
# ============================================================

elif page == "Email Analyzer":

    page_header(
        "Email Analyzer",
        "Review an email and learn which details deserve closer attention."
    )

    st.info(
        "Use fictional or non-sensitive examples. Do not paste passwords, "
        "verification codes, private documents, or confidential information."
    )

    subject = st.text_input("Email subject")
    sender = st.text_input("Sender email address")
    body = st.text_area(
        "Email message",
        height=200,
        placeholder="Paste the email text here..."
    )

    if st.button("Analyze Email", type="primary"):
        if not sender.strip() and not body.strip() and not subject.strip():
            st.warning("Enter some email information first.")
        else:
            result = analyze_email(subject, sender, body)

            st.session_state.analyzer_history.insert(0, {
                "subject": subject,
                "sender": sender,
                "risk": result["risk"],
                "score": result["score"]
            })

            st.subheader("Analysis Results")

            col1, col2 = st.columns(2)
            col1.metric("Risk Indicator", result["risk"])
            col2.metric("Indicator Score", f"{result['score']}/10")

            st.progress(result["score"] / 10)

            if result["risk"] == "High":
                st.error("Several warning signs were detected.")
            elif result["risk"] == "Medium":
                st.warning("Some details deserve further review.")
            else:
                st.success("Few warning patterns were detected.")

            st.markdown("### Sender Address Review")

            for finding in result["sender_findings"]:
                st.write("• " + finding)

            st.markdown("### Message Warning Signs")

            if result["warnings"]:
                for warning in result["warnings"]:
                    st.markdown(
                        f'<div class="warning-card">{safe_text(warning)}</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.markdown(
                    '<div class="success-card">'
                    'No obvious warning patterns were found in the text.'
                    '</div>',
                    unsafe_allow_html=True
                )

            if result["links"]:
                st.markdown("### Web Addresses Found")
                for link in result["links"]:
                    st.code(link)

            st.markdown("### Recommended Next Steps")
            st.write(
                "- Verify the sender through a contact method you already trust."
            )
            st.write(
                "- Visit an organization's official website independently "
                "rather than using an unexpected email link."
            )
            st.write(
                "- Do not provide passwords, payment details, or verification codes."
            )
            st.write(
                "- If this is a work or school account, report suspicious "
                "messages through the appropriate IT channel."
            )

            st.caption(
                "This analyzer uses simple text patterns and sender-name "
                "comparisons. It does not authenticate the sender, inspect "
                "email headers, verify websites, or guarantee that a message "
                "is safe or malicious."
            )

    if st.session_state.analyzer_history:
        st.divider()
        st.subheader("Recent Analysis History")

        st.dataframe(
            pd.DataFrame(st.session_state.analyzer_history),
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# PHISHING QUIZ
# ============================================================

elif page == "Phishing Quiz":

    page_header(
        "Phishing Quiz",
        "Practice distinguishing phishing emails from legitimate messages."
    )

    categories = [
        "All Categories"
    ] + sorted(dataset["category"].unique().tolist())

    selected_category = st.selectbox(
        "Practice category",
        categories
    )

    if st.button("Start / Restart Quiz", type="primary"):
        start_quiz(selected_category)

    queue = st.session_state.quiz_queue

    if not queue:
        st.markdown(
            '<div class="info-card">'
            'Start a quiz to begin practicing!'
            '</div>',
            unsafe_allow_html=True
        )

    elif st.session_state.quiz_finished:
        total = st.session_state.quiz_total
        score = st.session_state.quiz_score
        percentage = score / total * 100 if total else 0

        st.subheader("Quiz Complete!")

        st.metric("Final Score", f"{score}/{total}")
        st.metric("Accuracy", f"{percentage:.1f}%")

        if percentage >= 80:
            st.success("Great work! You recognized most of the examples.")
        elif percentage >= 60:
            st.warning("Good effort. Review the explanations for missed questions.")
        else:
            st.info("Keep practicing. Review the Learning Center before trying again.")

        if st.button("Try Another Quiz"):
            start_quiz(st.session_state.quiz_mode)
            st.rerun()

    else:
        index = st.session_state.quiz_index
        total_questions = len(queue)
        item = queue[index]

        st.progress((index + 1) / total_questions)

        st.caption(
            f"Question {index + 1} of {total_questions} "
            f"• {item['difficulty']} difficulty"
        )

        st.markdown("### Email Example")

        st.markdown(
            f'<div class="section-card">'
            f'<b>Subject:</b> {safe_text(item["subject"])}<br><br>'
            f'<b>From:</b> {safe_text(item["sender"])}<br><br>'
            f'<b>Message:</b><br>{safe_text(item["body"])}'
            f'</div>',
            unsafe_allow_html=True
        )

        answer_key = (
            f"quiz_answer_{st.session_state.quiz_generation}_"
            f"{item['email_id']}"
        )

        selected = st.radio(
            "How would you classify this email?",
            ["Phishing", "Legitimate"],
            key=answer_key
        )

        if st.button("Submit Answer", type="primary"):
            selected_value = 1 if selected == "Phishing" else 0
            correct_value = int(item["is_phishing"])
            correct = selected_value == correct_value

            st.session_state.quiz_total += 1

            if correct:
                st.session_state.quiz_score += 1
                st.success("Correct!")
            else:
                st.error("Not quite. Check the explanation below.")

            st.markdown("### Explanation")
            st.write(item["explanation"])

            st.write(f"**Category:** {item['category']}")
            st.write(f"**Correct answer:** {'Phishing' if correct_value else 'Legitimate'}")

            save_attempt(
                item["email_id"],
                item["category"],
                item["difficulty"],
                correct,
                selected_value,
                correct_value
            )

            st.session_state.quiz_index += 1

            if st.session_state.quiz_index >= total_questions:
                st.session_state.quiz_finished = True

            st.button(
                "Continue",
                on_click=lambda: st.rerun()
            )

        st.caption(
            f"Current score: {st.session_state.quiz_score}/"
            f"{st.session_state.quiz_total}"
        )


# ============================================================
# MY PROGRESS
# ============================================================

elif page == "My Progress":

    page_header(
        "My Progress",
        "See what you have learned and which categories need more practice."
    )

    history = get_history()

    if history.empty:
        st.info(
            "No quiz results yet. Complete some quiz questions to start "
            "tracking your progress."
        )

    else:
        total = len(history)
        correct = int(history["correct"].sum())
        accuracy = correct / total * 100

        col1, col2, col3 = st.columns(3)
        col1.metric("Questions Answered", total)
        col2.metric("Correct Answers", correct)
        col3.metric("Accuracy", f"{accuracy:.1f}%")

        st.subheader("Category Performance")

        category_stats = (
            history.groupby("category")
            .agg(
                Attempts=("correct", "count"),
                Correct=("correct", "sum")
            )
        )

        category_stats["Accuracy"] = (
            category_stats["Correct"] /
            category_stats["Attempts"] * 100
        )

        st.dataframe(
            category_stats.style.format({"Accuracy": "{:.1f}%"}),
            use_container_width=True
        )

        st.bar_chart(category_stats["Accuracy"], color="#a982e8")

        practiced = category_stats[
            category_stats["Attempts"] >= 2
        ]

        if not practiced.empty:
            weakest = practiced["Accuracy"].idxmin()

            st.markdown(
                f'<div class="info-card">'
                f'<b>Suggested practice area:</b> {safe_text(weakest)}'
                f'<br>Based on your accuracy in categories with at least '
                f'two attempts.'
                f'</div>',
                unsafe_allow_html=True
            )

            if st.button("Practice My Weakest Category"):
                start_quiz(weakest)
                st.session_state.page = "Phishing Quiz"
                st.rerun()

        st.subheader("Recent Attempts")

        recent = history.head(15).copy()
        recent["Result"] = recent["correct"].map({
            1: "Correct",
            0: "Incorrect"
        })

        st.dataframe(
            recent[
                ["email_id", "category", "difficulty", "Result", "created_at"]
            ],
            use_container_width=True,
            hide_index=True
        )

        if st.button("Clear Saved Quiz History"):
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("DELETE FROM quiz_history")

            st.success("Quiz history cleared.")
            st.rerun()


# ============================================================
# LEARNING CENTER
# ============================================================

elif page == "Learning Center":

    page_header(
        "Learning Center",
        "Learn how phishing works and how to recognize common warning signs."
    )

    lessons = {
        "1. Understanding Phishing": {
            "overview": (
                "Phishing is a type of online deception in which someone "
                "pretends to be a trusted person or organization to persuade "
                "another person to reveal information or take an unsafe action."
            ),
            "signs": [
                "Unexpected requests for information.",
                "Messages that create pressure or fear.",
                "Unusual links or attachments.",
                "A sender address that does not match the claimed organization."
            ],
            "action": (
                "Pause before responding. Verify the message using a trusted "
                "website or contact method."
            )
        },
        "2. Credential Theft": {
            "overview": (
                "Credential theft attempts to obtain login details such as "
                "usernames and passwords."
            ),
            "signs": [
                "Requests to enter passwords through an email link.",
                "Unexpected account verification requests.",
                "Warnings that an account will be disabled.",
                "Login pages reached through unexpected messages."
            ],
            "action": (
                "Do not use unexpected login links. Open the official service "
                "independently."
            )
        },
        "3. Impersonation": {
            "overview": (
                "Impersonation occurs when a sender pretends to represent "
                "a company, school, coworker, or another trusted person."
            ),
            "signs": [
                "A company name is misspelled.",
                "Numbers replace letters in a familiar-looking domain.",
                "Extra hyphens or symbols appear in a company-like domain.",
                "The sender's address does not match the claimed identity."
            ],
            "action": (
                "Compare the complete domain with the organization's "
                "official domain. Do not trust a familiar-looking name alone."
            )
        },
        "4. Personal Email Addresses": {
            "overview": (
                "Personal email addresses often contain names, nicknames, "
                "underscores, periods, and numbers. These details are normal "
                "and do not automatically indicate phishing."
            ),
            "signs": [
                "A username may contain a birth year or other numbers.",
                "A personal address may include underscores or periods.",
                "A familiar name does not prove the sender's identity.",
                "The message context still matters."
            ],
            "action": (
                "Do not label an email as phishing just because it has numbers "
                "or symbols. Consider the sender, domain, message, and request together."
            )
        },
        "5. Urgency and Fear": {
            "overview": (
                "Some phishing messages try to make readers act quickly "
                "without checking whether the message is genuine."
            ),
            "signs": [
                "Immediate action is demanded.",
                "The message threatens account suspension.",
                "The message claims a reward will expire.",
                "The sender discourages independent verification."
            ],
            "action": (
                "Take time to verify the claim. A real warning should not "
                "prevent you from checking through a trusted channel."
            )
        },
        "6. Financial Scams": {
            "overview": (
                "Financial scams try to persuade people to send money, "
                "share payment information, or make unusual transactions."
            ),
            "signs": [
                "Unexpected payment requests.",
                "Requests for gift cards or unusual payment methods.",
                "Unexpected invoices.",
                "Promises of prizes or money that require payment."
            ],
            "action": (
                "Verify payment requests directly with the person or "
                "organization using known contact details."
            )
        },
        "7. Suspicious Links and Attachments": {
            "overview": (
                "Links and attachments can lead to deceptive websites or "
                "unsafe files."
            ),
            "signs": [
                "Unexpected files.",
                "Links that do not match the claimed organization.",
                "Unexpected requests to download something.",
                "Messages that use pressure to encourage opening a file."
            ],
            "action": (
                "Avoid opening unexpected attachments or links. If necessary, "
                "ask the sender through a separate trusted channel."
            )
        },
        "8. Fake Notifications": {
            "overview": (
                "Fake notifications imitate alerts from services such as "
                "delivery companies, online accounts, or subscription providers."
            ),
            "signs": [
                "Unexpected delivery problems.",
                "Unfamiliar subscription warnings.",
                "Account alerts from unusual sender addresses.",
                "Requests for extra personal information."
            ],
            "action": (
                "Check the notification through the official application "
                "or website rather than the message link."
            )
        },
        "9. Legitimate Emails": {
            "overview": (
                "Legitimate emails can contain links, numbers, attachments, "
                "and requests. These details are not automatically suspicious."
            ),
            "signs": [
                "The message matches something you expected.",
                "The sender's identity can be independently verified.",
                "The request makes sense in its context.",
                "The message does not pressure you to ignore normal checks."
            ],
            "action": (
                "Still use good judgment. A familiar-looking sender or "
                "professional writing style does not guarantee safety."
            )
        }
    }

    lesson_name = st.selectbox(
        "Choose a lesson",
        list(lessons.keys())
    )

    lesson = lessons[lesson_name]

    st.markdown(f"## {lesson_name}")

    st.markdown(
        f'<div class="section-card">{safe_text(lesson["overview"])}</div>',
        unsafe_allow_html=True
    )

    st.markdown("### What to Look For")

    for sign in lesson["signs"]:
        st.write("• " + sign)

    st.markdown("### What Should You Do?")

    st.info(lesson["action"])

    st.divider()

    st.markdown("### Quick Knowledge Check")

    knowledge_questions = {
        "1. Understanding Phishing": (
            "What is the main purpose of phishing?",
            [
                "To trick someone into revealing information or taking an unsafe action",
                "To organize an inbox",
                "To improve internet speed"
            ],
            0
        ),
        "2. Credential Theft": (
            "What should you do with an unexpected login link?",
            [
                "Enter your password immediately",
                "Visit the official website independently",
                "Forward it to everyone"
            ],
            1
        ),
        "3. Impersonation": (
            "What could make a company-like sender address suspicious?",
            [
                "A substituted letter in the domain",
                "A normal greeting",
                "A message with a subject"
            ],
            0
        ),
        "4. Personal Email Addresses": (
            "Does a personal email address containing numbers automatically mean phishing?",
            [
                "Yes, always",
                "No, numbers can be normal",
                "Only if it has an underscore"
            ],
            1
        ),
        "5. Urgency and Fear": (
            "What is a good response to an urgent unexpected warning?",
            [
                "Act without checking",
                "Verify it through a trusted channel",
                "Send your password"
            ],
            1
        ),
        "6. Financial Scams": (
            "What should you do with an unexpected payment request?",
            [
                "Verify it independently",
                "Pay immediately",
                "Ignore all financial messages forever"
            ],
            0
        ),
        "7. Suspicious Links and Attachments": (
            "What is the safer choice with an unexpected attachment?",
            [
                "Open it to see what happens",
                "Verify the sender and reason for the attachment",
                "Forward it to friends"
            ],
            1
        ),
        "8. Fake Notifications": (
            "How can you check an unexpected account notification?",
            [
                "Use the official app or website",
                "Follow the email link",
                "Reply with your password"
            ],
            0
        ),
        "9. Legitimate Emails": (
            "Which statement is true?",
            [
                "All emails containing numbers are phishing",
                "A professional-looking email is always safe",
                "Context and verification matter"
            ],
            2
        )
    }

    question, options, correct_index = knowledge_questions[lesson_name]

    selected_option = st.radio(
        question,
        options,
        key=f"lesson_{lesson_name}"
    )

    if st.button("Check My Answer", key=f"check_{lesson_name}"):
        if options.index(selected_option) == correct_index:
            st.success("Correct! You understood the main idea.")
        else:
            st.warning(
                "Not quite. Review the lesson and try to identify "
                "the safest choice."
            )


# ============================================================
# SAFETY CHECKLIST
# ============================================================

elif page == "Safety Checklist":

    page_header(
        "Safety Checklist",
        "Practice deciding how to handle a message before interacting with it."
    )

    st.markdown("""
    This is a guided decision tool. Instead of simply checking boxes, you
    review different parts of a message and receive suggested next steps.
    """)

    with st.form("safety_review"):

        st.markdown("### 1. Did you expect this message?")

        expected = st.radio(
            "Choose one:",
            [
                "Yes, I was expecting it",
                "No, it was unexpected",
                "I'm not sure"
            ],
            key="check_expected"
        )

        st.markdown("### 2. Can you verify the sender?")

        sender_status = st.radio(
            "Choose one:",
            [
                "I recognize and can verify the sender",
                "The address looks unfamiliar or unusual",
                "The address resembles a company but looks slightly different",
                "I'm not sure"
            ],
            key="check_sender"
        )

        st.markdown("### 3. What does the message ask you to do?")

        request = st.radio(
            "Choose one:",
            [
                "Nothing unusual",
                "Click a link or open an attachment",
                "Provide personal or account information",
                "Send money or make a payment",
                "I'm not sure"
            ],
            key="check_request"
        )

        st.markdown("### 4. Does the message pressure you?")

        pressure = st.radio(
            "Choose one:",
            [
                "No unusual pressure",
                "It says I must act immediately",
                "It threatens a penalty or account problem",
                "I'm not sure"
            ],
            key="check_pressure"
        )

        st.markdown("### 5. What is your next step?")

        action = st.radio(
            "Choose one:",
            [
                "Verify through an official website or trusted contact",
                "Report the message",
                "Ignore or delete it",
                "Follow the message instructions",
                "I'm not sure"
            ],
            key="check_action"
        )

        submitted = st.form_submit_button(
            "Review My Decisions",
            type="primary"
        )

    if submitted:

        warnings = []

        if expected == "No, it was unexpected":
            warnings.append("The message was unexpected.")

        if sender_status != "I recognize and can verify the sender":
            warnings.append("The sender has not been confidently verified.")

        if request in [
            "Provide personal or account information",
            "Send money or make a payment"
        ]:
            warnings.append("The message requests sensitive information or money.")

        if request == "Click a link or open an attachment":
            warnings.append("The message asks you to interact with a link or attachment.")

        if pressure != "No unusual pressure":
            warnings.append("The message may be using pressure or fear.")

        if action == "Follow the message instructions":
            warnings.append("Following unexpected instructions without verification is risky.")

        if action == "I'm not sure":
            warnings.append("You have not chosen a clear next step.")

        st.subheader("Your Review")

        if warnings:
            st.warning(
                f"{len(warnings)} item(s) deserve further attention."
            )

            for warning in warnings:
                st.write(" " + warning)
        else:
            st.info(
                "You did not identify obvious warning signs in your answers. "
                "That does not prove the message is legitimate."
            )

        st.markdown("### Recommended Next Steps")

        if action == "Follow the message instructions":
            st.error(
                "Pause. Do not follow unexpected instructions until "
                "you have independently verified the message."
            )

        st.write(
            "1. Check the complete sender address and domain."
        )
        st.write(
            "2. Contact the claimed organization through a trusted method."
        )
        st.write(
            "3. Avoid unexpected links, attachments, and requests for sensitive information."
        )
        st.write(
            "4. Report suspicious messages to the appropriate school, "
            "workplace, or email provider."
        )

        st.caption(
            "This checklist is a learning exercise, not a definitive "
            "phishing detector."
        )


# ============================================================
# DATASET EXPLORER
# ============================================================

elif page == "Dataset Explorer":

    page_header(
        "Dataset Explorer",
        "Explore the fictional examples used for PhishCoach training."
    )

    st.caption(
        "The dataset is used for educational practice. It does not "
        "represent real email accounts or actual organizations."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        type_filter = st.selectbox(
            "Email type",
            ["All", "Phishing", "Legitimate"]
        )

    with col2:
        category_filter = st.selectbox(
            "Category",
            ["All"] + sorted(dataset["category"].unique().tolist())
        )

    with col3:
        difficulty_filter = st.selectbox(
            "Difficulty",
            ["All"] + sorted(dataset["difficulty"].unique().tolist())
        )

    filtered = dataset.copy()

    if type_filter == "Phishing":
        filtered = filtered[filtered["is_phishing"] == 1]
    elif type_filter == "Legitimate":
        filtered = filtered[filtered["is_phishing"] == 0]

    if category_filter != "All":
        filtered = filtered[
            filtered["category"] == category_filter
        ]

    if difficulty_filter != "All":
        filtered = filtered[
            filtered["difficulty"] == difficulty_filter
        ]

    st.write(f"**Showing {len(filtered)} examples**")

    display = filtered.copy()
    display["Email Type"] = display["is_phishing"].map({
        1: "Phishing",
        0: "Legitimate"
    })

    st.dataframe(
        display[
            [
                "email_id",
                "subject",
                "sender",
                "category",
                "difficulty",
                "Email Type"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Inspect an Example")

    if not filtered.empty:
        chosen_id = st.selectbox(
            "Choose an email ID",
            filtered["email_id"].tolist()
        )

        selected_row = filtered[
            filtered["email_id"] == chosen_id
        ].iloc[0]

        st.markdown(
            f'<div class="section-card">'
            f'<b>Subject:</b> {safe_text(selected_row["subject"])}<br><br>'
            f'<b>Sender:</b> {safe_text(selected_row["sender"])}<br><br>'
            f'<b>Message:</b><br>{safe_text(selected_row["body"])}'
            f'<br><br><b>Category:</b> {safe_text(selected_row["category"])}'
            f'<br><b>Difficulty:</b> {safe_text(selected_row["difficulty"])}'
            f'</div>',
            unsafe_allow_html=True
        )

        with st.expander("Reveal the answer and explanation"):
            answer = (
                "Phishing" if selected_row["is_phishing"] == 1
                else "Legitimate"
            )

            st.write(f"**Classification:** {answer}")
            st.write(selected_row["explanation"])

    else:
        st.info("No examples match those filters.")


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Made with PhishCoach | Educational cybersecurity project | "
    "Analyzer results are indicators, not proof."
)
