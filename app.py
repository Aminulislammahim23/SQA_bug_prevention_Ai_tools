import streamlit as st
import time
import csv
import io
import html
import re
from pathlib import Path

st.set_page_config(
    page_title="Low-Cost AI SQT Assistant",
    page_icon="QA",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(
    """
    <style>
        :root {
            --bg: #070b14;
            --panel: rgba(17, 24, 39, 0.86);
            --panel-strong: #111827;
            --panel-soft: #172033;
            --text: #edf4ff;
            --muted: #9aa8bd;
            --line: rgba(148, 163, 184, 0.22);
            --accent: #2dd4bf;
            --accent-2: #60a5fa;
            --warn: #f59e0b;
            --danger: #fb7185;
            --ok: #34d399;
        }

        @keyframes fade-up {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes pulse-ring {
            0% {
                box-shadow: 0 0 0 0 rgba(45, 212, 191, 0.22);
            }
            70% {
                box-shadow: 0 0 0 10px rgba(45, 212, 191, 0);
            }
            100% {
                box-shadow: 0 0 0 0 rgba(45, 212, 191, 0);
            }
        }

        .stApp {
            background:
                radial-gradient(circle at 15% 0%, rgba(45, 212, 191, 0.16), transparent 30rem),
                radial-gradient(circle at 90% 8%, rgba(96, 165, 250, 0.18), transparent 32rem),
                linear-gradient(180deg, var(--bg) 0%, #0b1020 50%, #0f172a 100%);
            color: var(--text);
        }

        header[data-testid="stHeader"],
        div[data-testid="stToolbar"],
        div[data-testid="stDecoration"],
        div[data-testid="stStatusWidget"] {
            display: none;
        }

        .block-container {
            max-width: 100%;
            padding-left: clamp(1rem, 2vw, 2rem);
            padding-right: clamp(1rem, 2vw, 2rem);
            padding-top: 0.9rem;
            padding-bottom: 2.5rem;
        }

        .hero {
            animation: fade-up 0.5s ease-out both;
            background:
                linear-gradient(135deg, rgba(17, 24, 39, 0.94), rgba(13, 58, 66, 0.9) 54%, rgba(28, 38, 78, 0.9));
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.38);
            margin-bottom: 0.35rem;
            padding: 1.35rem;
        }

        .hero + div[data-testid="stHorizontalBlock"] {
            margin-top: 0;
        }

        div[data-testid="stVerticalBlock"] {
            gap: 0.55rem;
        }

        .hero-grid {
            align-items: center;
            display: grid;
            gap: 1rem;
            grid-template-columns: minmax(0, 1fr) auto;
        }

        .brand-row {
            align-items: center;
            display: flex;
            gap: 0.85rem;
            margin-bottom: 0.75rem;
        }

        .brand-mark {
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            border-radius: 8px;
            box-shadow: 0 14px 30px rgba(45, 212, 191, 0.18);
            color: #061321;
            display: grid;
            font-size: 0.9rem;
            font-weight: 850;
            height: 46px;
            place-items: center;
            width: 46px;
        }

        .eyebrow {
            color: var(--accent);
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            margin: 0 0 0.12rem;
            text-transform: uppercase;
        }

        .title {
            color: var(--text);
            font-size: clamp(1.95rem, 4vw, 3.15rem);
            font-weight: 850;
            letter-spacing: 0;
            line-height: 1.02;
            margin: 0;
        }

        .subtitle {
            color: var(--muted);
            font-size: 1.02rem;
            line-height: 1.6;
            margin: 0.75rem 0 0;
            max-width: 760px;
        }

        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
            justify-content: flex-end;
            max-width: 320px;
        }

        .pill {
            background: rgba(15, 23, 42, 0.72);
            border: 1px solid var(--line);
            border-radius: 999px;
            color: var(--text);
            font-size: 0.8rem;
            font-weight: 750;
            padding: 0.42rem 0.72rem;
            white-space: nowrap;
        }

        .panel,
        .card {
            animation: fade-up 0.42s ease-out both;
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: 0 18px 44px rgba(0, 0, 0, 0.23);
        }

        .panel {
            padding: 1.05rem;
        }

        .card {
            margin-top: 0.85rem;
            padding: 1rem;
        }

        .section-title {
            color: var(--text);
            font-size: 1rem;
            font-weight: 800;
            margin: 0;
        }

        .section-copy {
            color: var(--muted);
            font-size: 0.92rem;
            line-height: 1.5;
            margin: 0.28rem 0 0;
        }

        .list-item {
            background: var(--panel-soft);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-left: 4px solid var(--accent);
            border-radius: 6px;
            color: var(--text);
            margin: 0.48rem 0;
            padding: 0.72rem 0.85rem;
        }

        .list-item.warn {
            background: rgba(245, 158, 11, 0.12);
            border-left-color: var(--warn);
        }

        .list-item.danger {
            background: rgba(251, 113, 133, 0.12);
            border-left-color: var(--danger);
        }

        .chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.65rem;
        }

        .chip {
            background: rgba(45, 212, 191, 0.13);
            border: 1px solid rgba(45, 212, 191, 0.3);
            border-radius: 999px;
            color: #9df7ec;
            font-size: 0.82rem;
            font-weight: 700;
            padding: 0.32rem 0.68rem;
        }

        .summary-grid {
            display: grid;
            gap: 0.75rem;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            margin-top: 0.9rem;
        }

        .mini-stat {
            background: var(--panel-strong);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 0.85rem;
        }

        .mini-label {
            color: var(--muted);
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }

        .mini-value {
            color: var(--text);
            font-size: 1.18rem;
            font-weight: 850;
            margin-top: 0.25rem;
            overflow-wrap: anywhere;
        }

        .module-metric {
            animation: fade-up 0.36s ease-out both;
            background: var(--panel-strong);
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.22);
            min-height: 100%;
            padding: 0.9rem;
        }

        .module-metric-label {
            color: var(--text);
            font-size: 0.95rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }

        .module-metric-value {
            color: var(--text);
            font-size: clamp(1.35rem, 2.2vw, 2.35rem);
            line-height: 1.12;
            margin-bottom: 0.45rem;
        }

        .module-metric-names {
            color: var(--muted);
            font-size: 0.9rem;
            font-weight: 650;
            line-height: 1.35;
            overflow-wrap: anywhere;
            white-space: normal;
        }

        .typing-hint {
            align-items: center;
            color: #9df7ec;
            display: flex;
            font-size: 0.82rem;
            font-weight: 750;
            gap: 0.45rem;
            margin: 0.55rem 0 0.75rem;
        }

        .typing-dot {
            animation: pulse-ring 1.45s ease-out infinite;
            background: var(--accent);
            border-radius: 999px;
            display: inline-block;
            height: 8px;
            width: 8px;
        }

        .stTextArea textarea {
            background: #0b1220;
            border-color: rgba(148, 163, 184, 0.28);
            border-radius: 8px;
            box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.28);
            color: var(--text);
            min-height: 230px;
            transition: border-color 180ms ease, box-shadow 180ms ease, transform 180ms ease;
        }

        .stTextArea textarea:focus {
            animation: pulse-ring 1.7s ease-out infinite;
            background: #0d1627;
            border-color: var(--accent);
            box-shadow: 0 0 0 4px rgba(45, 212, 191, 0.13);
            transform: translateY(-1px);
        }

        .stTextArea textarea::placeholder {
            color: #64748b;
            opacity: 1;
        }

        .stButton > button,
        .stDownloadButton > button {
            background: linear-gradient(135deg, var(--accent), var(--accent-2));
            border: 0;
            border-radius: 8px;
            box-shadow: 0 12px 28px rgba(45, 212, 191, 0.2);
            color: #061321;
            font-weight: 850;
            min-height: 2.85rem;
            width: 100%;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
            background: linear-gradient(135deg, #67e8f9, #93c5fd);
            border: 0;
            color: #061321;
        }

        div[data-testid="stMetric"] {
            animation: fade-up 0.36s ease-out both;
            background: var(--panel-strong);
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: 0 14px 36px rgba(0, 0, 0, 0.22);
            padding: 0.9rem;
            min-width: 0;
            overflow: hidden;
        }

        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricDelta"] {
            color: var(--muted);
        }

        div[data-testid="stMetricValue"],
        div[data-testid="stMarkdownContainer"],
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] p,
        label,
        h1,
        h2,
        h3 {
            color: var(--text);
        }

        div[data-testid="stMetricValue"] {
            font-size: clamp(1.35rem, 2.2vw, 2.35rem);
            line-height: 1.12;
            overflow-wrap: anywhere;
            white-space: normal;
        }

        div[data-testid="stMetricLabel"] {
            overflow-wrap: anywhere;
            white-space: normal;
        }

        div[data-testid="stExpander"] {
            background: rgba(17, 24, 39, 0.78);
            border: 1px solid var(--line);
            border-radius: 8px;
        }

        div[data-testid="stAlert"] {
            background: rgba(245, 158, 11, 0.12);
            border: 1px solid rgba(245, 158, 11, 0.26);
            color: var(--text);
        }

        div[data-testid="stProgress"] > div > div {
            background-color: rgba(148, 163, 184, 0.18);
        }

        @media (max-width: 1180px) {
            div[data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
                gap: 0.75rem;
            }

            div[data-testid="stHorizontalBlock"] > div {
                min-width: min(100%, 360px);
            }

            .summary-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        @media (max-width: 900px) {
            .hero-grid,
            .summary-grid {
                grid-template-columns: 1fr;
            }

            .pill-row {
                justify-content: flex-start;
                max-width: none;
            }
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <section class="hero">
        <div class="hero-grid">
            <div>
                <div class="brand-row">
                    <div class="brand-mark">QA</div>
                    <div>
                        <p class="eyebrow">Software Quality Testing Assistant</p>
                        <h1 class="title">Requirement Intelligence Dashboard</h1>
                    </div>
                </div>
                <p class="subtitle">
                    Analyze requirements, predict defects, generate test cases, detect ambiguity, and estimate review savings in one focused workspace.
                </p>
            </div>
            <div class="pill-row">
                <span class="pill">Bug prediction</span>
                <span class="pill">Test cases</span>
                <span class="pill">Cost saving</span>
                <span class="pill">CSV export</span>
            </div>
        </div>
    </section>
    """,
    unsafe_allow_html=True
)

ambiguous_words = {
    "fast": "Define exact response time, e.g., system response must be under 2 seconds.",
    "secure": "Mention exact security method, e.g., password hashing, OTP, or role-based access.",
    "easy": "Define usability requirement clearly.",
    "user-friendly": "Mention measurable usability criteria.",
    "efficient": "Mention expected performance value.",
    "proper": "Define what proper means in measurable terms.",
    "quick": "Define exact time limit.",
    "reliable": "Mention uptime or failure rate requirement."
}

REQUIREMENT_WORDS = {"should", "must", "can"}
ERROR_WORDS = {"error", "invalid", "failed", "failure"}
ACTOR_WORDS = {"admin", "user", "customer", "seller"}
RISK_PRIORITY = {"Low": 1, "Medium": 2, "High": 3}
BUG_RULES_CSV = Path(__file__).parent / "data" / "bug_rules.csv"
GENERAL_RULE_KEYWORD = "__general__"
BUG_RULE_FIELDS = {"keyword", "risk", "message_type", "message"}
BUG_RULE_MESSAGE_TYPES = {
    "bug": "bugs",
    "test_case": "test_cases"
}
CSV_HEADERS = [
    "Requirement No",
    "Requirement",
    "Detected Module",
    "Risk Level",
    "Clarity Score",
    "Ambiguity",
    "Suggestions",
    "Predicted Bugs",
    "Generated Test Cases",
    "Manual Review Time",
    "AI Review Time",
    "Time Saved",
    "Saving Percentage",
    "Processing Time"
]

REQUIREMENT_SPLIT_PATTERN = re.compile(
    r"(?:^|\n)\s*(?:REQ[-_\s]?\d+|R\d+|\d+[\).:-])\s+",
    re.IGNORECASE
)


@st.cache_data(show_spinner=False)
def load_bug_rules(csv_path):
    rules = {}

    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_fields = BUG_RULE_FIELDS.difference(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"Bug rules CSV is missing required columns: {missing}")

        for line_number, row in enumerate(reader, start=2):
            keyword = row["keyword"].strip().lower()
            risk = row["risk"].strip()
            message_type = row["message_type"].strip().lower()
            message = row["message"].strip()

            if not keyword or not risk or not message_type or not message:
                raise ValueError(f"Bug rules CSV has an empty value on line {line_number}.")

            if risk not in RISK_PRIORITY:
                raise ValueError(f"Bug rules CSV has invalid risk '{risk}' on line {line_number}.")

            if message_type not in BUG_RULE_MESSAGE_TYPES:
                raise ValueError(
                    f"Bug rules CSV has invalid message_type '{message_type}' on line {line_number}."
                )

            rule = rules.setdefault(keyword, {"risk": risk, "bugs": [], "test_cases": []})
            if RISK_PRIORITY[risk] > RISK_PRIORITY[rule["risk"]]:
                rule["risk"] = risk
            rule[BUG_RULE_MESSAGE_TYPES[message_type]].append(message)

    if GENERAL_RULE_KEYWORD not in rules:
        raise ValueError(f"Bug rules CSV must include '{GENERAL_RULE_KEYWORD}' fallback rows.")

    incomplete_keywords = [
        keyword
        for keyword, rule in rules.items()
        if not rule["bugs"] or not rule["test_cases"]
    ]
    if incomplete_keywords:
        missing = ", ".join(sorted(incomplete_keywords))
        raise ValueError(f"Bug rules CSV has incomplete bug/test-case data for: {missing}")

    return rules


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def has_term(term, token_set):
    term_tokens = tokenize(term)
    return all(token in token_set for token in term_tokens)


def unique(items):
    return list(dict.fromkeys(items))


def highest_risk(risk_levels):
    return max(risk_levels, key=lambda risk: RISK_PRIORITY[risk])


try:
    bug_rules = load_bug_rules(BUG_RULES_CSV)
except (OSError, ValueError) as error:
    st.error(f"Could not load bug rules from CSV: {error}")
    st.stop()


def analyze_requirement(requirement):
    tokens = tokenize(requirement)
    token_set = set(tokens)

    detected_modules = []
    possible_bugs = []
    test_cases = []
    risk_levels = ["Low"]
    suggestions = []
    ambiguity_found = []
    clarity_score = 100

    for keyword, data in bug_rules.items():
        if keyword == GENERAL_RULE_KEYWORD:
            continue

        if keyword in token_set:
            detected_modules.append(keyword.capitalize())
            possible_bugs.extend(data["bugs"])
            test_cases.extend(data["test_cases"])
            risk_levels.append(data["risk"])

    for word, suggestion in ambiguous_words.items():
        if has_term(word, token_set):
            ambiguity_found.append(f"Ambiguous word found: '{word}'")
            suggestions.append(suggestion)
            clarity_score -= 10

    if len(tokens) < 8:
        suggestions.append("Requirement is too short. Add more details.")
        clarity_score -= 20

    if token_set.isdisjoint(REQUIREMENT_WORDS):
        suggestions.append("Use clear words like should, must, or can.")
        clarity_score -= 15

    if token_set.isdisjoint(ERROR_WORDS):
        suggestions.append("Add error or failure handling condition.")
        clarity_score -= 15

    if token_set.isdisjoint(ACTOR_WORDS):
        suggestions.append("Mention the actor, such as user, admin, customer, or seller.")
        clarity_score -= 15

    if not detected_modules:
        general_rule = bug_rules[GENERAL_RULE_KEYWORD]
        detected_modules.append("General")
        possible_bugs.extend(general_rule["bugs"])
        test_cases.extend(general_rule["test_cases"])
        risk_levels.append(general_rule["risk"])

    if not suggestions:
        suggestions.append("Requirement is clear enough.")

    if not ambiguity_found:
        ambiguity_found.append("No major ambiguity found.")

    return {
        "modules": detected_modules,
        "bugs": unique(possible_bugs),
        "test_cases": unique(test_cases),
        "risk": highest_risk(risk_levels),
        "suggestions": unique(suggestions),
        "ambiguity": unique(ambiguity_found),
        "clarity_score": max(0, clarity_score)
    }


def estimate_cost_saving(test_case_count):
    manual_review_time = test_case_count * 5
    ai_review_time = test_case_count
    time_saved = manual_review_time - ai_review_time
    saving_percentage = (
        round((time_saved / manual_review_time) * 100, 2)
        if manual_review_time
        else 0
    )

    return manual_review_time, ai_review_time, time_saved, saving_percentage


def split_requirements(raw_input):
    cleaned_input = raw_input.strip()
    if not cleaned_input:
        return []

    marked_parts = [
        part.strip(" \n-")
        for part in REQUIREMENT_SPLIT_PATTERN.split(cleaned_input)
        if part.strip(" \n-")
    ]
    if len(marked_parts) > 1:
        return marked_parts

    line_parts = [
        line.strip(" -")
        for line in cleaned_input.splitlines()
        if line.strip(" -")
    ]
    if len(line_parts) > 1:
        return line_parts

    return [cleaned_input]


def render_list(items, class_name="list-item", prefix=None):
    return "".join(
        (
            f'<div class="{class_name}">'
            f'{html.escape((f"{prefix}-{index:02d}: " if prefix else "") + item)}'
            "</div>"
        )
        for index, item in enumerate(items, start=1)
    )


def build_csv_data(reports):
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(CSV_HEADERS)
    for report in reports:
        result = report["result"]
        manual_time, ai_time, saved_time, saving_percent = report["cost_data"]
        writer.writerow([
            report["index"],
            report["requirement"],
            ", ".join(result["modules"]),
            result["risk"],
            result["clarity_score"],
            " | ".join(result["ambiguity"]),
            " | ".join(result["suggestions"]),
            " | ".join(result["bugs"]),
            " | ".join(result["test_cases"]),
            manual_time,
            ai_time,
            saved_time,
            saving_percent,
            report["processing_time"]
        ])

    return output.getvalue().encode("utf-8")


def analyze_report(requirement, index):
    start_time = time.time()
    result = analyze_requirement(requirement)
    processing_time = round(time.time() - start_time, 4)
    cost_data = estimate_cost_saving(len(result["test_cases"]))

    return {
        "index": index,
        "requirement": requirement,
        "result": result,
        "processing_time": processing_time,
        "cost_data": cost_data
    }


def render_report(report):
    result = report["result"]
    manual_time, ai_time, saved_time, saving_percent = report["cost_data"]
    detected_module_names = ", ".join(result["modules"])

    st.markdown(
        f"""
        <section class="card">
            <p class="section-title">Requirement {report["index"]} Report</p>
            <p class="section-copy">{html.escape(report["requirement"])}</p>
        </section>
        """,
        unsafe_allow_html=True
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    metric_col1.markdown(
        f"""
        <div class="module-metric">
            <div class="module-metric-label">Detected Modules</div>
            <div class="module-metric-value">{len(result["modules"])}</div>
            <div class="module-metric-names">{html.escape(detected_module_names)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    metric_col2.metric("Risk Level", result["risk"])
    metric_col3.metric("Clarity", f"{result['clarity_score']}%")
    metric_col4.metric("Time Saved", f"{saving_percent}%")

    st.progress(result["clarity_score"] / 100)

    module_chips = "".join(
        f'<span class="chip">{html.escape(module)}</span>'
        for module in result["modules"]
    )

    st.markdown(
        f"""
        <section class="card">
            <p class="section-title">Requirement Analysis</p>
            <p class="section-copy">{html.escape(report["requirement"])}</p>
            <div class="chip-row">{module_chips}</div>
            <div class="summary-grid">
                <div class="mini-stat">
                    <div class="mini-label">Risk Level</div>
                    <div class="mini-value">{html.escape(result["risk"])}</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">Clarity Score</div>
                    <div class="mini-value">{result["clarity_score"]}%</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">Test Cases</div>
                    <div class="mini-value">{len(result["test_cases"])}</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">Processing</div>
                    <div class="mini-value">{report["processing_time"]}s</div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <section class="card">
            <p class="section-title">Ambiguity Detection</p>
            {render_list(result["ambiguity"], "list-item warn")}
        </section>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <section class="card">
            <p class="section-title">Requirement Improvement Suggestions</p>
            {render_list(result["suggestions"])}
        </section>
        """,
        unsafe_allow_html=True
    )

    result_col1, result_col2 = st.columns(2, gap="large")

    with result_col1:
        st.markdown(
            f"""
            <section class="card">
                <p class="section-title">Bug Prediction</p>
                {render_list(result["bugs"], "list-item danger", "Bug")}
            </section>
            """,
            unsafe_allow_html=True
        )

    with result_col2:
        st.markdown(
            f"""
            <section class="card">
                <p class="section-title">Auto Generated Test Cases</p>
                {render_list(result["test_cases"], "list-item", "TC")}
            </section>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        f"""
        <section class="card">
            <p class="section-title">Cost Saving Estimation</p>
            <div class="summary-grid">
                <div class="mini-stat">
                    <div class="mini-label">Manual Review</div>
                    <div class="mini-value">{manual_time} min</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">AI Review</div>
                    <div class="mini-value">{ai_time} min</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">Time Saved</div>
                    <div class="mini-value">{saved_time} min</div>
                </div>
                <div class="mini-stat">
                    <div class="mini-label">Saving</div>
                    <div class="mini-value">{saving_percent}%</div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True
    )


left_col, right_col = st.columns([0.9, 1.1], gap="large")

with left_col:
    st.markdown(
        """
        <section class="panel">
            <p class="section-title">Requirement Input</p>
            <p class="section-copy">
                Paste one or more software requirements. Put each requirement on a new line, or number them as 1., 2., 3.
            </p>
        </section>
        """,
        unsafe_allow_html=True
    )

    requirement = st.text_area(
        "Enter Software Requirements",
        label_visibility="collapsed",
        placeholder=(
            "1. User can login using email and password. Invalid login should show error message.\n"
            "2. Customer must complete payment securely. Failed payment should not create duplicate orders.\n"
            "3. Admin should search users by email, and no result should display a clear message."
        ),
        height=230
    )

    if requirement.strip():
        st.markdown(
            f"""
            <div class="typing-hint">
                <span class="typing-dot"></span>
                Reading {len(split_requirements(requirement))} requirement(s) for QA signals
            </div>
            """,
            unsafe_allow_html=True
        )

    analyze_clicked = st.button("Analyze Requirements", use_container_width=True)

    with st.expander("Sample requirements"):
        st.write("User can login using email and password. Invalid login should show error message.")
        st.write("Customer must complete payment securely. Failed payment should not create duplicate orders.")
        st.write("Admin should search users by email, and no result should display a clear message.")

with right_col:
    if not analyze_clicked:
        st.markdown(
            """
            <section class="panel">
                <p class="section-title">Analysis Preview</p>
                <p class="section-copy">
                    Each requirement will get its own risk level, clarity score, predicted bugs, generated test cases, and saving estimate.
                </p>
                <div class="summary-grid">
                    <div class="mini-stat">
                        <div class="mini-label">Risk</div>
                        <div class="mini-value">Awaiting input</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Clarity</div>
                        <div class="mini-value">--</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Tests</div>
                        <div class="mini-value">--</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Saving</div>
                        <div class="mini-value">--</div>
                    </div>
                </div>
            </section>
            """,
            unsafe_allow_html=True
        )
    elif requirement.strip() == "":
        st.warning("Please enter a requirement first.")
    else:
        requirements = split_requirements(requirement)
        reports = [
            analyze_report(item, index)
            for index, item in enumerate(requirements, start=1)
        ]

        total_tests = sum(len(report["result"]["test_cases"]) for report in reports)
        average_clarity = round(
            sum(report["result"]["clarity_score"] for report in reports) / len(reports),
            2
        )
        highest_report_risk = highest_risk([
            report["result"]["risk"]
            for report in reports
        ])
        total_saved_time = sum(report["cost_data"][2] for report in reports)

        st.markdown(
            f"""
            <section class="card">
                <p class="section-title">Batch Summary</p>
                <p class="section-copy">Analyzed {len(reports)} individual requirement(s).</p>
                <div class="summary-grid">
                    <div class="mini-stat">
                        <div class="mini-label">Requirements</div>
                        <div class="mini-value">{len(reports)}</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Highest Risk</div>
                        <div class="mini-value">{highest_report_risk}</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Avg Clarity</div>
                        <div class="mini-value">{average_clarity}%</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-label">Total Tests</div>
                        <div class="mini-value">{total_tests}</div>
                    </div>
                </div>
            </section>
            """,
            unsafe_allow_html=True
        )

        for report in reports:
            render_report(report)

        csv_data = build_csv_data(reports)

        st.download_button(
            "Download All Reports CSV",
            csv_data,
            "ai_sqt_batch_result.csv",
            "text/csv",
            use_container_width=True
        )
