# ============================================================================
# SERENELLE AKSARA — Pantun Theme Classification System (v3 Enhanced)
# Using matplotlib instead of plotly for lighter dependencies
# ============================================================================

import streamlit as st
import torch
import os
import re
import io
import warnings
import contextlib
import textwrap
import pandas as pd
import numpy as np
from datetime import datetime
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import matplotlib.pyplot as plt
from collections import Counter

from styling import get_custom_css

warnings.filterwarnings("ignore")

# ----------------------------------------------------------------------------
# 1. PROJECT CONSTANTS
# ----------------------------------------------------------------------------

APP_TITLE = "Serenelle Aksara"
APP_TAGLINE = "Intelligent Pantun Theme Classification System"
APP_VERSION = "v3.1 Enhanced"

# Model paths
XLMR_MODEL_PATH = r"C:\Users\Lenovo\Desktop\PantunTheme\xlmr-pantun-90-10"
MALAYBERT_MODEL_PATH = r"C:\Users\Lenovo\Desktop\PantunTheme\malaybert-pantun-90-10"

CLASS_NAMES = [
    "Agama & Spiritual",
    "Budi & Adab",
    "Cinta & Kasih Sayang",
    "Jenaka",
    "Nasihat & Moral",
    "Peribahasa & Kiasan",
]

THEME_META = {
    "Agama & Spiritual": {
        "icon": "🕌",
        "color": "#14213D",
        "desc": "Pantun that carry religious devotion, spirituality, and moral guidance rooted in faith.",
        "keywords": ["tuhan", "allah", "syukur", "solat", "iman", "ibadat", "doa", "amal", "akhirat", "taqwa"],
        "emoji": "🙏"
    },
    "Nasihat & Moral": {
        "icon": "📖",
        "color": "#243B60",
        "desc": "Pantun that give advice, moral lessons, or life guidance.",
        "keywords": ["nasihat", "jangan", "elok", "baik", "ingat", "amanat", "pesan", "petua", "sedar"],
        "emoji": "💡"
    },
    "Budi & Adab": {
        "icon": "🤝",
        "color": "#3D5A85",
        "desc": "Pantun about courtesy, manners, respect, and noble character in daily conduct.",
        "keywords": ["budi", "bahasa", "adab", "sopan", "hormat", "santun", "mulia", "murni", "kasih", "hormati"],
        "emoji": "🌟"
    },
    "Peribahasa & Kiasan": {
        "icon": "🗣️",
        "color": "#000000",
        "desc": "Pantun built on proverbs, metaphor, and figurative comparison (kiasan).",
        "keywords": ["bagai", "umpama", "seperti", "ibarat", "laksana", "bak"],
        "emoji": "🔮"
    },
    "Cinta & Kasih Sayang": {
        "icon": "💞",
        "color": "#FCA311",
        "desc": "Pantun expressing romantic love, affection, and longing between two people.",
        "keywords": ["cinta", "kasih", "sayang", "rindu", "hati", "kekasih", "cintai", "sayangi", "asmara"],
        "emoji": "❤️"
    },
    "Jenaka": {
        "icon": "😄",
        "color": "#FFB74D",
        "desc": "Pantun designed to amuse, tease, or bring light-hearted humour.",
        "keywords": ["jenaka", "gelak", "ketawa", "lawak", "kelakar", "lucu", "gurau"],
        "emoji": "😂"
    },
}

SAMPLE_PANTUNS = [
    ("Nasihat & Moral", "Kain pelikat kepala dua\nJahit dengan benang masturi\nSudah berpakat kita berdua\nCakap orang jangan peduli"),
    ("Agama & Spiritual", "Anak ayam turun sebelas\nSatu mati disambar helang\nKalau hidup hendak selamat\nJangan mengikut resmi puyuh"),
    ("Budi & Adab", "Pucuk manis pucuk pauh\nDari hutan ke kota\nBudi bahasa amalan mulia\nHidup bersama sentiasa sejahtera"),
    ("Jenaka", "Halia ini tanam-tanaman\nJangan tanam di tengah laman\nKalau tuan suka akan jenaka\nMari kita ketawa bersama"),
    ("Cinta & Kasih Sayang", "Pergi ke pasar membeli sayur\nSayur dibeli si ekor kuda\nHati siapa tidaklah hancur\nDitinggal kasih tidak berjumpa"),
    ("Peribahasa & Kiasan", "Berakit-rakit ke hulu\nBerenang-renang ke tepian\nBersakit-sakit dahulu\nBersenang-senang kemudian"),
]

# ----------------------------------------------------------------------------
# 2. PAGE CONFIG + STYLING
# ----------------------------------------------------------------------------

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# 3. HTML RENDER HELPER
# ----------------------------------------------------------------------------
# IMPORTANT: every multi-line HTML string below is written as an indented
# f-string (because it sits inside functions / `with` blocks / if-branches).
# If that indentation is sent to st.markdown() as-is, Markdown treats lines
# indented 4+ spaces as an INDENTED CODE BLOCK instead of raw HTML — which is
# exactly why the Compare page was showing literal "<div ...>" text instead
# of rendering it. render_html() strips the common leading whitespace first
# so the HTML always starts at column 0 and renders properly.

def render_html(html_str: str):
    st.markdown(textwrap.dedent(html_str).strip(), unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# 4. SESSION STATE INITIALIZATION
# ----------------------------------------------------------------------------

def init_session_state():
    defaults = {
        "page": "Dashboard",
        "history": [],
        "user_input": "",
        "batch_results": [],
        "favorites": [],
        "analytics_cache": {},
        "model_loaded": False,
        "theme_filter": None,
        "date_filter": None,
        "dark_mode": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()

# ----------------------------------------------------------------------------
# 5. MODEL LOADING
# ----------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def load_local_models():
    models = {}
    for key, path in (("xlmr", XLMR_MODEL_PATH), ("malaybert", MALAYBERT_MODEL_PATH)):
        exists = os.path.exists(path) and os.path.exists(os.path.join(path, "config.json"))
        if not exists:
            models[key] = None
            continue
        try:
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForSequenceClassification.from_pretrained(path)
            model.eval()
            models[key] = {"tokenizer": tokenizer, "model": model}
        except Exception as e:
            st.session_state.setdefault("load_errors", []).append(f"{key}: {e}")
            models[key] = None
    st.session_state.model_loaded = True
    return models

# ----------------------------------------------------------------------------
# 6. PREPROCESSING
# ----------------------------------------------------------------------------

def split_lines(raw_text: str):
    if "[SEP]" in raw_text:
        parts = [p.strip() for p in raw_text.split("[SEP]")]
    else:
        parts = [p.strip() for p in raw_text.splitlines()]
    return [p for p in parts if p]

def validate_input(raw_text: str):
    if not raw_text or not raw_text.strip():
        return False, "Please enter a pantun before classifying."
    lines = split_lines(raw_text)
    if len(lines) < 4:
        return False, f"A pantun needs 4 lines; only {len(lines)} detected."
    if len(lines) > 4:
        return True, f"Note: {len(lines)} lines detected — only the first 4 will be classified."
    return True, ""

def preprocess_text(raw_text: str) -> str:
    text = re.sub(r"\s+", " ", raw_text.replace("[SEP]", " ")).strip()
    return text

def parse_batch_file(uploaded_file):
    name = uploaded_file.name.lower()
    pantuns = []
    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
        col = "pantun" if "pantun" in df.columns else df.columns[0]
        for cell in df[col].dropna():
            pantuns.append(str(cell))
    else:
        raw = uploaded_file.read().decode("utf-8", errors="ignore")
        blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
        pantuns = blocks
    return pantuns

# ----------------------------------------------------------------------------
# 7. LITERARY ANALYSIS
# ----------------------------------------------------------------------------

def check_structure(lines):
    n = len(lines)
    return f"{min(n,4)}/4", n == 4

def detect_rhyme_pattern(lines):
    if len(lines) < 4:
        return "Insufficient lines", []
    endings = []
    for line in lines[:4]:
        words = re.findall(r"[A-Za-z]+", line)
        endings.append(words[-1][-3:].lower() if words else "")
    a_match = endings[0] == endings[2] or endings[0][-2:] == endings[2][-2:]
    b_match = endings[1] == endings[3] or endings[1][-2:] == endings[3][-2:]
    pattern = ["A", "B", "A" if a_match else "C", "B" if b_match else "D"]
    label = "A-B-A-B" if a_match and b_match else f"A-B-{pattern[2]}-{pattern[3]}"
    return label, pattern

def find_keyword_evidence(text: str, theme: str):
    text_lower = text.lower()
    keywords = THEME_META.get(theme, {}).get("keywords", [])
    return [kw for kw in keywords if kw in text_lower]

def highlight_keywords_in_text(raw_text: str, keywords: list) -> str:
    """
    Returns raw_text as HTML with every matched keyword wrapped in a <mark>
    so the evidence is visible in context, not just as a floating word list.
    Line breaks become <br> since this goes straight into unsafe_allow_html.
    """
    import html as _html
    escaped = _html.escape(raw_text)
    if keywords:
        pattern = re.compile(
            r"(" + "|".join(re.escape(kw) for kw in sorted(keywords, key=len, reverse=True)) + r")",
            re.IGNORECASE,
        )
        escaped = pattern.sub(r'<mark class="kw-mark">\1</mark>', escaped)
    return escaped.replace("\n", "<br>")

def get_theme_color(theme: str) -> str:
    return THEME_META.get(theme, {}).get("color", "#14213D")

def get_theme_icon(theme: str) -> str:
    return THEME_META.get(theme, {}).get("icon", "📄")

# ----------------------------------------------------------------------------
# 8. PREDICTION
# ----------------------------------------------------------------------------
# NOTE: the model still produces a softmax confidence score internally (kept
# here because Dashboard / Analytics / History still track it), but the
# per-prediction result cards (Classify + Compare) deliberately do NOT show
# it anymore. A raw softmax number is hard to defend in a viva/Q&A ("why is
# it 99.9% and not 95%?"), so the result cards now justify a prediction with
# things that ARE explainable: the theme description and the literal
# keyword evidence found in the text.

def predict_pantun(text: str, model_data):
    if model_data is None:
        return None, None, None
    tokenizer, model = model_data["tokenizer"], model_data["model"]
    try:
        inputs = tokenizer(text, truncation=True, max_length=80, padding="max_length", return_tensors="pt")
        with torch.no_grad():
            logits = model(**inputs).logits
            probs = torch.softmax(logits, dim=1)
            idx = torch.argmax(probs, dim=1).item()
            confidence = probs[0][idx].item()
        all_probs = {CLASS_NAMES[i]: float(probs[0][i].item()) for i in range(len(CLASS_NAMES))}
        return CLASS_NAMES[idx], confidence, all_probs
    except Exception as e:
        st.error(f"Prediction error: {e}")
        return None, None, None

# ----------------------------------------------------------------------------
# 9. UI COMPONENTS
# ----------------------------------------------------------------------------

def render_header():
    render_html(f"""
        <div class="serenelle-header fade-in">
            <span class="kicker">
                <span class="dot"></span>
                CSC575 · Group CDCS2306B2 · {APP_VERSION}
            </span>
            <h1>{APP_TITLE} <span class="accent">✦</span></h1>
            <p>{APP_TAGLINE}</p>
        </div>
    """)

def render_stat_card(icon, value, label, change=None, col=None):
    change_html = ""
    if change is not None:
        cls = "positive" if change >= 0 else "negative"
        arrow = "↑" if change >= 0 else "↓"
        change_html = f'<div class="stat-change {cls}">{arrow} {abs(change):.1%}</div>'

    html = f"""
        <div class="stat-card">
            <div class="stat-icon">{icon}</div>
            <div class="stat-value">{value}</div>
            <div class="stat-label">{label}</div>
            {change_html}
        </div>
    """
    if col:
        col.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)
    else:
        render_html(html)

def render_result_panel(pred_class, lines, raw_text, col=None):
    """
    Renders one model's prediction as an explainable card: theme badge +
    description, then the literal keyword evidence found in the pantun.
    No confidence score is shown (see note on predict_pantun).

    `col` may be a real Streamlit column/container, or None if the caller is
    already inside its own `with col:` block (e.g. page_compare).
    """
    ctx = col if col is not None else contextlib.nullcontext()
    with ctx:
        meta = THEME_META.get(pred_class, {})
        color = meta.get("color", "#333")
        icon = meta.get("icon", "📄")
        emoji = meta.get("emoji", "")
        desc = meta.get("desc", "")

        render_html(f"""
            <div class="card fade-in">
                <span class="theme-badge" style="background:{color};">{icon} {pred_class} {emoji}</span>
                <p style="margin-top:0.9rem; margin-bottom:0; color:var(--muted); font-size:0.92rem; line-height:1.65;">
                    {desc}
                </p>
            </div>
        """)

        evidence = find_keyword_evidence(raw_text, pred_class)
        if evidence:
            chips = "".join(f'<span class="evidence-chip">{w}</span>' for w in evidence)
            highlighted = highlight_keywords_in_text(raw_text, evidence)
            coverage_lines = sum(
                1 for ln in lines[:4]
                if any(kw in ln.lower() for kw in evidence)
            )
            render_html(f"""
                <div class="card fade-in">
                    <div style="font-size:0.75rem; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; color:var(--muted-light); margin-bottom:0.6rem;">
                        🔍 Keyword Evidence &nbsp;·&nbsp; {len(evidence)} match{"es" if len(evidence) != 1 else ""} in {coverage_lines}/{min(len(lines),4)} lines
                    </div>
                    <div class="kw-context">{highlighted}</div>
                    <div style="margin-top:0.7rem;">{chips}</div>
                </div>
            """)
        else:
            render_html(f"""
                <div class="card fade-in">
                    <div style="font-size:0.75rem; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; color:var(--muted-light); margin-bottom:0.4rem;">
                        🔍 Keyword Evidence
                    </div>
                    <div style="font-size:0.88rem; color:var(--muted); line-height:1.6;">
                        No reference keywords matched directly — the model's prediction relies on
                        contextual meaning beyond individual words.
                    </div>
                </div>
            """)

def render_analysis_panel(lines, raw_text):
    """
    Single self-contained HTML card. Previously this opened a <div class="card">
    in one render_html() call and closed it in another, with st.metric() calls
    in between — Streamlit renders each call as an isolated DOM node, so the
    wrapper never actually contained anything. That produced an empty styled
    box floating above the real content. Building the whole card as one HTML
    string fixes that, and folds in the pembayang/maksud split so the panel
    says something about the pantun's structure, not just raw counts.
    """
    struct_label, is_complete = check_structure(lines)
    rhyme_label, _ = detect_rhyme_pattern(lines)
    word_count = len(re.findall(r"\w+", raw_text))
    syllable_count = sum(len(re.findall(r"[aeiou]", line.lower())) for line in lines[:4])

    pembayang = " / ".join(lines[:2]) if len(lines) >= 2 else "—"
    maksud = " / ".join(lines[2:4]) if len(lines) >= 4 else "—"
    rhyme_note = "Classic a-b-a-b scheme" if rhyme_label == "A-B-A-B" else "Ending sounds don't follow a-b-a-b"

    render_html(f"""
        <div class="card fade-in">
            <div style="font-size:0.75rem; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; color:var(--muted-light); margin-bottom:0.9rem;">
                📐 Literary Analysis
            </div>
            <div class="analysis-grid">
                <div class="analysis-tile">
                    <div class="analysis-tile-label">Structure</div>
                    <div class="analysis-tile-value">{struct_label}</div>
                    <div class="analysis-tile-sub {'ok' if is_complete else 'bad'}">{'✓ Complete' if is_complete else '✗ Incomplete'}</div>
                </div>
                <div class="analysis-tile">
                    <div class="analysis-tile-label">Rhyme Pattern</div>
                    <div class="analysis-tile-value">{rhyme_label}</div>
                    <div class="analysis-tile-sub">{rhyme_note}</div>
                </div>
                <div class="analysis-tile">
                    <div class="analysis-tile-label">Word Count</div>
                    <div class="analysis-tile-value">{word_count}</div>
                </div>
                <div class="analysis-tile">
                    <div class="analysis-tile-label">Syllables (est.)</div>
                    <div class="analysis-tile-value">{syllable_count}</div>
                </div>
            </div>
            <div class="pantun-split">
                <div class="pantun-split-block">
                    <div class="pantun-split-label">🌸 Pembayang <span>(lines 1–2)</span></div>
                    <div class="pantun-split-text">{pembayang}</div>
                </div>
                <div class="pantun-split-block">
                    <div class="pantun-split-label">🎯 Maksud <span>(lines 3–4)</span></div>
                    <div class="pantun-split-text">{maksud}</div>
                </div>
            </div>
        </div>
    """)

def render_sample_buttons():
    st.markdown("**🎯 Quick Samples**")
    cols = st.columns(len(SAMPLE_PANTUNS))
    for col, (theme, text) in zip(cols, SAMPLE_PANTUNS):
        icon = THEME_META[theme]["icon"]
        if col.button(f"{icon} {theme}", use_container_width=True, key=f"sample_{theme}"):
            st.session_state.user_input = text
            st.rerun()

# ----------------------------------------------------------------------------
# 10. PAGE FUNCTIONS
# ----------------------------------------------------------------------------

def page_dashboard(models):
    render_header()

    history = st.session_state.get("history", [])
    analysed = len(history)

    if analysed > 0:
        avg_conf = sum(h["confidence"] for h in history if h.get("confidence")) / analysed
        themes = [h["theme"] for h in history if h.get("theme")]
        theme_counts = Counter(themes)
        most_common = theme_counts.most_common(1)[0][0] if theme_counts else "N/A"
    else:
        avg_conf = 0
        most_common = "N/A"

    render_html(f"""
        <div class="hero-grid fade-in">
            <div class="hero-stat-card">
                <div>
                    <div class="hero-label">📊 Total Pantun Classified</div>
                    <div class="hero-number">{analysed}</div>
                    <div class="hero-chips">
                        <span class="hero-chip">🏷️ {most_common}</span>
                        <span class="hero-chip">📚 {len(CLASS_NAMES)} themes</span>
                    </div>
                </div>
            </div>
            <div class="tint-card">
                <div>
                    <div class="tint-title">✨ Smart Pantun Analysis</div>
                    <p>AI-powered classification for Malay pantun using transformer models. Built for researchers, educators, and cultural institutions.</p>
                    <div class="tint-stats">
                        <div class="stat-item">
                            <span class="num">{len([m for m in models.values() if m is not None])}/2</span>
                            <span class="lbl">Models Active</span>
                        </div>
                        <div class="stat-item">
                            <span class="num">{len(st.session_state.favorites)}</span>
                            <span class="lbl">Favorites</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    """)

    c1, c2, c3, c4 = st.columns([1,1,1,1])
    if c1.button("🎯 Classify", type="primary", use_container_width=True):
        st.session_state.page = "Classify"
        st.rerun()
    if c2.button("📊 Compare", use_container_width=True):
        st.session_state.page = "Compare"
        st.rerun()
    if c3.button("📈 Analytics", use_container_width=True):
        st.session_state.page = "Analytics"
        st.rerun()
    if c4.button("📚 Themes", use_container_width=True):
        st.session_state.page = "Themes"
        st.rerun()

    st.markdown("### 📊 Session Statistics")
    stat_cols = st.columns(4)
    render_stat_card("📝", analysed, "Total Classified", col=stat_cols[0])
    render_stat_card("🏷️", most_common, "Most Frequent Theme", col=stat_cols[1])
    render_stat_card("🤖", len([m for m in models.values() if m is not None]), "Active Models", col=stat_cols[2])
    render_stat_card("⭐", len(st.session_state.favorites), "Favorites Saved", col=stat_cols[3])

    st.markdown("### 🏆 Model Performance (90:10 Split)")
    perf_col1, perf_col2 = st.columns(2)
    with perf_col1:
        render_html("""
            <div class="model-card fade-in">
                <div class="model-name">🌍 XLM-R</div>
                <div class="big-metrics">
                    <div class="big-metric">
                        <div class="big-metric-value">94.16%</div>
                        <div class="big-metric-label">Accuracy</div>
                    </div>
                    <div class="big-metric">
                        <div class="big-metric-value">0.8811</div>
                        <div class="big-metric-label">F1 Macro</div>
                    </div>
                    <div class="big-metric">
                        <div class="big-metric-value">0.9664</div>
                        <div class="big-metric-label">AUC</div>
                    </div>
                </div>
                <span class="model-status ready" style="margin-top:0.8rem; display:inline-flex;">✅ Ready</span>
            </div>
        """)
    with perf_col2:
        render_html("""
            <div class="model-card orange-accent fade-in">
                <div class="model-name">🇲🇾 MelayuBERT</div>
                <div class="big-metrics">
                    <div class="big-metric">
                        <div class="big-metric-value">90.44%</div>
                        <div class="big-metric-label">Accuracy</div>
                    </div>
                    <div class="big-metric">
                        <div class="big-metric-value">0.8365</div>
                        <div class="big-metric-label">F1 Macro</div>
                    </div>
                    <div class="big-metric">
                        <div class="big-metric-value">0.9719</div>
                        <div class="big-metric-label">AUC</div>
                    </div>
                </div>
                <span class="model-status ready" style="margin-top:0.8rem; display:inline-flex;">✅ Ready</span>
            </div>
        """)

    st.markdown("### 🛠️ System Features")
    render_html("""
        <div class="card fade-in">
            <div class="feature-grid">
                <div class="feature-chip fc-navy"><span class="fc-icon">🔮</span> Theme Prediction</div>
                <div class="feature-chip fc-orange"><span class="fc-icon">⚖️</span> Model Comparison</div>
                <div class="feature-chip fc-black"><span class="fc-icon">🔍</span> Keyword Evidence</div>
                <div class="feature-chip fc-grey"><span class="fc-icon">📐</span> Structure Analysis</div>
                <div class="feature-chip fc-navy"><span class="fc-icon">🎵</span> Rhyme Detection</div>
                <div class="feature-chip fc-orange"><span class="fc-icon">📊</span> Analytics Dashboard</div>
                <div class="feature-chip fc-black"><span class="fc-icon">📤</span> Export Reports</div>
                <div class="feature-chip fc-grey"><span class="fc-icon">⭐</span> Favorites</div>
            </div>
        </div>
    """)

    if history:
        st.markdown("### 📋 Recent Classifications")
        df = pd.DataFrame(history[-5:])
        df_display = df[["time", "theme", "model"]].copy()
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    if models.get("xlmr") is None and models.get("malaybert") is None:
        st.warning("⚠️ No model checkpoints found. The Classify and Compare pages need valid model paths.")

def page_classify(models):
    render_header()
    st.markdown("### 🎯 Classify a Pantun")

    render_sample_buttons()

    left, right = st.columns([3, 2])
    with left:
        raw_text = st.text_area(
            "**📝 Enter your pantun**",
            value=st.session_state.get("user_input", ""),
            height=160,
            placeholder="Pisang emas dibawa belayar\nMasak sebiji di atas peti\n...",
            help="Enter one line per row, or use [SEP] as separator."
        )

        model_choice = st.radio(
            "**🤖 Select Model**",
            ["MelayuBERT", "XLM-R", "Compare Both"],
            horizontal=True,
            help="Compare Both runs both models side by side"
        )

        col_btn1, col_btn2 = st.columns([1, 1])
        with col_btn1:
            classify_clicked = st.button("🔮 Classify", type="primary", use_container_width=True)
        with col_btn2:
            if st.button("⭐ Add to Favorites", use_container_width=True):
                if raw_text.strip():
                    if raw_text not in st.session_state.favorites:
                        st.session_state.favorites.append(raw_text)
                        st.success("Added to favorites!")
                    else:
                        st.info("Already in favorites.")

    if classify_clicked:
        valid, message = validate_input(raw_text)
        if not valid:
            render_html(f'<div class="warn-box"><span class="warn-icon">⚠️</span>{message}</div>')
            return
        elif message:
            st.info(message)

        lines = split_lines(raw_text)
        clean_text = preprocess_text(raw_text)

        mb_result = (None, None, None)
        xr_result = (None, None, None)

        with st.spinner("🧠 Classifying..."):
            if model_choice in ("MelayuBERT", "Compare Both"):
                mb_result = predict_pantun(clean_text, models.get("malaybert"))
            if model_choice in ("XLM-R", "Compare Both"):
                xr_result = predict_pantun(clean_text, models.get("xlmr"))

        st.divider()

        result_for_history = None
        result_for_history_model = None

        if model_choice == "Compare Both":
            if xr_result[0] and mb_result[0]:
                if xr_result[0] == mb_result[0]:
                    render_html(f"""
                        <div class="card fade-in" style="border-left:4px solid var(--success); background:var(--success_soft);">
                            <strong style="color:var(--success);">✅ Both models agree:</strong>
                            <span style="font-weight:600; color:var(--navy);"> {get_theme_icon(xr_result[0])} {xr_result[0]}</span>
                        </div>
                    """)
                else:
                    render_html(f"""
                        <div class="card fade-in" style="border-left:4px solid var(--orange-dark); background:var(--orange-soft);">
                            <strong style="color:#7A4A00;">⚖️ Models disagree:</strong>
                            <span style="font-weight:600;"> XLM-R → {get_theme_icon(xr_result[0])} {xr_result[0]} &nbsp;|&nbsp; MelayuBERT → {get_theme_icon(mb_result[0])} {mb_result[0]}</span>
                        </div>
                    """)

            col1, col2 = st.columns(2)
            if xr_result[0] is not None:
                render_result_panel(xr_result[0], lines, raw_text, col1)
                result_for_history = xr_result
                result_for_history_model = "XLM-R"
            else:
                col1.error("❌ XLM-R model not available.")

            if mb_result[0] is not None:
                render_result_panel(mb_result[0], lines, raw_text, col2)
                if result_for_history is None:
                    result_for_history = mb_result
                    result_for_history_model = "MelayuBERT"
            else:
                col2.error("❌ MelayuBERT model not available.")
        else:
            result = mb_result if model_choice == "MelayuBERT" else xr_result
            col, _ = st.columns([3, 1])
            if result[0] is not None:
                render_result_panel(result[0], lines, raw_text, col)
                result_for_history = result
                result_for_history_model = model_choice
            else:
                col.error(f"❌ {model_choice} model not available.")

        render_analysis_panel(lines, raw_text)

        if result_for_history and result_for_history[0] is not None:
            st.session_state.setdefault("history", []).append({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "model": result_for_history_model,
                "text": raw_text,
                "theme": result_for_history[0],
                "confidence": result_for_history[1],
            })

    st.divider()
    with st.expander("📤 Batch Processing", expanded=False):
        st.markdown("**Upload multiple pantun for batch classification**")
        st.caption("Upload a .txt file with pantuns separated by blank lines, or a .csv with a 'pantun' column.")

        batch_model = st.selectbox("Model for batch", ["MelayuBERT", "XLM-R"], key="batch_model_select")
        uploaded_file = st.file_uploader("Choose file", type=["txt", "csv"], key="batch_upload")

        if uploaded_file and st.button("🚀 Run Batch Classification", type="primary"):
            pantuns = parse_batch_file(uploaded_file)
            if not pantuns:
                st.warning("No pantun could be read from this file.")
            else:
                model_data = models.get("malaybert") if batch_model == "MelayuBERT" else models.get("xlmr")
                if model_data is None:
                    st.error(f"{batch_model} model not available.")
                else:
                    rows = []
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    for i, pantun_text in enumerate(pantuns):
                        status_text.text(f"Processing {i+1}/{len(pantuns)}...")
                        clean = preprocess_text(pantun_text)
                        theme, confidence, all_probs = predict_pantun(clean, model_data)
                        rows.append({
                            "pantun": pantun_text.replace("\n", " / ")[:100] + ("..." if len(pantun_text) > 100 else ""),
                            "predicted_theme": theme or "N/A",
                        })
                        if theme is not None:
                            st.session_state.setdefault("history", []).append({
                                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "model": batch_model,
                                "text": pantun_text,
                                "theme": theme,
                                "confidence": confidence,
                            })
                        progress_bar.progress((i + 1) / len(pantuns))

                    status_text.text(f"✅ Completed! Processed {len(pantuns)} pantuns.")
                    results_df = pd.DataFrame(rows)
                    st.session_state.batch_results = results_df
                    st.success(f"✅ Classified {len(pantuns)} pantun using {batch_model}.")
                    st.dataframe(results_df, use_container_width=True)

                    csv_bytes = results_df.to_csv(index=False).encode("utf-8")
                    st.download_button("📥 Download Results CSV", data=csv_bytes,
                                      file_name="serenelle_batch_results.csv", mime="text/csv")

def page_compare(models):
    render_header()
    st.markdown("### ⚖️ Compare XLM-R vs MelayuBERT")
    st.caption("Run the same pantun through both models side by side to see their predictions.")

    raw_text = st.text_area(
        "**📝 Enter pantun**",
        value=st.session_state.get("user_input", ""),
        height=140,
        placeholder="Enter a pantun to compare..."
    )

    if st.button("⚖️ Run Comparison", type="primary"):
        valid, message = validate_input(raw_text)
        if not valid:
            render_html(f'<div class="warn-box"><span class="warn-icon">⚠️</span>{message}</div>')
            return

        clean_text = preprocess_text(raw_text)
        lines = split_lines(raw_text)

        with st.spinner("🧠 Running both models..."):
            xr_result = predict_pantun(clean_text, models.get("xlmr"))
            mb_result = predict_pantun(clean_text, models.get("malaybert"))

        st.divider()

        # --- Verdict banner -------------------------------------------------
        if xr_result[0] and mb_result[0]:
            if xr_result[0] == mb_result[0]:
                render_html(f"""
                    <div class="card fade-in" style="border-left:4px solid var(--success); background:var(--success_soft); margin-bottom:1.4rem;">
                        <strong style="color:var(--success); font-size:1rem;">✅ Both models agree</strong>
                        <div style="margin-top:0.35rem; font-size:1.25rem; font-weight:700; font-family:'Space Grotesk',sans-serif; color:var(--navy);">
                            {get_theme_icon(xr_result[0])} {xr_result[0]}
                        </div>
                    </div>
                """)
            else:
                render_html(f"""
                    <div class="card fade-in" style="border-left:4px solid var(--orange-dark); background:var(--orange-soft); margin-bottom:1.4rem;">
                        <strong style="color:#7A4A00; font-size:1rem;">⚖️ The models disagree</strong>
                        <div style="margin-top:0.5rem; display:flex; gap:2rem; flex-wrap:wrap;">
                            <div>
                                <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; color:#8A7A40;">🌍 XLM-R</div>
                                <div style="font-weight:700; font-size:1.05rem; color:var(--navy);">{get_theme_icon(xr_result[0])} {xr_result[0]}</div>
                            </div>
                            <div>
                                <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; color:#8A7A40;">🇲🇾 MelayuBERT</div>
                                <div style="font-weight:700; font-size:1.05rem; color:var(--navy);">{get_theme_icon(mb_result[0])} {mb_result[0]}</div>
                            </div>
                        </div>
                    </div>
                """)

        st.markdown("### 📊 Comparison Results")

        col1, col2 = st.columns(2)

        with col1:
            xr_color = get_theme_color(xr_result[0]) if xr_result[0] else "#333"
            render_html(f"""
                <div class="model-card fade-in" style="border-left-color:{xr_color};">
                    <div class="model-name">🌍 XLM-R</div>
                    <div class="big-metrics">
                        <div class="big-metric">
                            <div class="big-metric-value">94.16%</div>
                            <div class="big-metric-label">Accuracy</div>
                        </div>
                        <div class="big-metric">
                            <div class="big-metric-value">0.8811</div>
                            <div class="big-metric-label">F1 Macro</div>
                        </div>
                    </div>
                </div>
            """)
            if xr_result[0] is not None:
                render_result_panel(xr_result[0], lines, raw_text, None)
            else:
                st.error("Model not available.")

        with col2:
            mb_color = get_theme_color(mb_result[0]) if mb_result[0] else "#333"
            render_html(f"""
                <div class="model-card orange-accent fade-in" style="border-left-color:{mb_color};">
                    <div class="model-name">🇲🇾 MelayuBERT</div>
                    <div class="big-metrics">
                        <div class="big-metric">
                            <div class="big-metric-value">90.44%</div>
                            <div class="big-metric-label">Accuracy</div>
                        </div>
                        <div class="big-metric">
                            <div class="big-metric-value">0.8365</div>
                            <div class="big-metric-label">F1 Macro</div>
                        </div>
                    </div>
                </div>
            """)
            if mb_result[0] is not None:
                render_result_panel(mb_result[0], lines, raw_text, None)
            else:
                st.error("Model not available.")

        # --- Shared literary analysis (same text, so one copy is enough) ---
        render_analysis_panel(lines, raw_text)

        if xr_result[0] is not None:
            st.session_state.setdefault("history", []).append({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "model": "XLM-R",
                "text": raw_text,
                "theme": xr_result[0],
                "confidence": xr_result[1],
            })
        if mb_result[0] is not None:
            st.session_state.setdefault("history", []).append({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "model": "MelayuBERT",
                "text": raw_text,
                "theme": mb_result[0],
                "confidence": mb_result[1],
            })

    with st.expander("📊 Evaluation Metrics (test set, 90:10 split)", expanded=True):
        render_html("""
            <div style="background:var(--white); border-radius:var(--radius); padding:1.2rem; box-shadow:var(--shadow-sm);">
                <table class="compare-table">
                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th>XLM-R</th>
                            <th>MelayuBERT</th>
                            <th>Winner</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Accuracy</td>
                            <td>94.16%</td>
                            <td>90.44%</td>
                            <td class="winner">🏆 XLM-R</td>
                        </tr>
                        <tr>
                            <td>F1 Macro</td>
                            <td>0.8811</td>
                            <td>0.8365</td>
                            <td class="winner">🏆 XLM-R</td>
                        </tr>
                        <tr>
                            <td>Macro AUC</td>
                            <td>0.9664</td>
                            <td>0.9719</td>
                            <td class="winner">🏆 MelayuBERT</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        """)
        st.caption("These are fixed, dataset-level evaluation metrics computed once on the held-out test set — not a per-prediction confidence score.")

def page_themes():
    render_header()
    st.markdown("### 📚 Pantun Theme Categories")
    st.caption("The system is trained to recognize six distinct pantun themes.")

    cols = st.columns(3)
    for i, theme in enumerate(CLASS_NAMES):
        meta = THEME_META[theme]
        col = cols[i % 3]
        with col:
            render_html(f"""
                <div class="card fade-in" style="border-top: 4px solid {meta['color']};">
                    <div style="display:flex; align-items:center; gap:0.8rem; margin-bottom:0.5rem;">
                        <span style="font-size:2rem;">{meta['icon']}</span>
                        <h4 style="font-family:'Space Grotesk',sans-serif; margin:0; color:{meta['color']};">{theme}</h4>
                    </div>
                    <p style="font-size:0.9rem; color:var(--muted);">{meta['desc']}</p>
                    <div style="margin-top:0.5rem;">
                        <span style="font-size:0.75rem; color:var(--muted-light);">Keywords:</span>
                        <div style="display:flex; flex-wrap:wrap; gap:0.3rem; margin-top:0.2rem;">
                            {''.join(f'<span class="evidence-chip">{kw}</span>' for kw in meta['keywords'][:5])}
                        </div>
                    </div>
                    <div style="margin-top:0.5rem; padding-top:0.5rem; border-top:1px solid var(--grey-line);">
                        <span style="font-size:0.7rem; color:var(--muted-light);">📊 {len(meta['keywords'])} reference keywords</span>
                    </div>
                </div>
            """)

    st.divider()
    st.markdown("### 📖 Sample Pantuns by Theme")

    sample_data = []
    for theme, text in SAMPLE_PANTUNS:
        sample_data.append({"Theme": theme, "Pantun": text.replace("\n", " / ")})
    st.dataframe(pd.DataFrame(sample_data), use_container_width=True, hide_index=True)

def page_analytics(models):
    render_header()
    st.markdown("### 📈 Analytics Dashboard")
    st.caption("Track classification patterns and model usage over time.")

    history = st.session_state.get("history", [])

    if not history:
        st.info("No classification data available yet. Start classifying pantuns to see analytics.")
        return

    df = pd.DataFrame(history)

    st.markdown("### 📊 Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Classifications", len(df))
    col2.metric("Unique Themes", df["theme"].nunique())
    col3.metric("Models Used", df["model"].nunique())

    # Theme Distribution - using matplotlib
    st.markdown("### 🏷️ Theme Distribution")

    theme_counts = df["theme"].value_counts()

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    colors = [get_theme_color(t) for t in theme_counts.index]
    bars = ax.bar(theme_counts.index, theme_counts.values, color=colors, edgecolor='white', linewidth=2, width=0.6)

    for bar, val in zip(bars, theme_counts.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                str(val), ha='center', va='bottom', fontweight='bold', color="#14213D", fontsize=11)

    ax.set_xlabel('Theme', fontsize=11, color="#5B5F66", labelpad=10)
    ax.set_ylabel('Count', fontsize=11, color="#5B5F66", labelpad=10)
    ax.set_title('Distribution of Predicted Themes', fontsize=15, fontweight='bold', color="#14213D", pad=16)
    ax.tick_params(colors="#5B5F66", labelsize=9.5)
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color("#D2D2D2")
    ax.spines['bottom'].set_color("#D2D2D2")
    ax.grid(axis='y', color="#E5E5E5", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    plt.xticks(rotation=15, ha='right')
    plt.tight_layout()

    st.pyplot(fig)
    plt.close()

    # Model usage
    st.markdown("### 🤖 Model Usage")
    model_stats = df.groupby("model").agg({
        "theme": ["count", lambda x: x.mode().iloc[0] if len(x) > 0 else "N/A"]
    })
    model_stats.columns = ["Count", "Most Common Theme"]
    st.dataframe(model_stats, use_container_width=True)

    # Activity over time
    if len(df) > 1:
        st.markdown("### 📈 Activity Over Time")
        df["date"] = pd.to_datetime(df["time"]).dt.date
        daily_counts = df.groupby("date").size().reset_index(name="count")

        fig3, ax3 = plt.subplots(figsize=(10, 3.5))
        fig3.patch.set_facecolor("#FFFFFF")
        ax3.set_facecolor("#FFFFFF")
        ax3.plot(daily_counts["date"], daily_counts["count"], marker='o', linewidth=2.4,
                 color="#FCA311", markerfacecolor="#14213D", markeredgecolor="#FFFFFF", markersize=7, zorder=3)
        ax3.fill_between(daily_counts["date"], daily_counts["count"], color="#FCA311", alpha=0.08, zorder=1)
        ax3.set_xlabel('Date', fontsize=11, color="#5B5F66", labelpad=10)
        ax3.set_ylabel('Classifications', fontsize=11, color="#5B5F66", labelpad=10)
        ax3.set_title('Classification Activity Over Time', fontsize=15, fontweight='bold', color="#14213D", pad=16)
        ax3.tick_params(colors="#5B5F66", labelsize=9.5)
        ax3.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
        ax3.spines['top'].set_visible(False)
        ax3.spines['right'].set_visible(False)
        ax3.spines['left'].set_color("#D2D2D2")
        ax3.spines['bottom'].set_color("#D2D2D2")
        ax3.grid(axis='y', color="#E5E5E5", linewidth=0.8, zorder=0)
        ax3.set_axisbelow(True)
        plt.xticks(rotation=15)
        plt.tight_layout()

        st.pyplot(fig3)
        plt.close()

    st.divider()
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("📥 Export Analytics Report", type="primary", use_container_width=True):
            report = {
                "Generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Total Classifications": len(df),
                "Unique Themes": df["theme"].nunique(),
                "Most Common Theme": df["theme"].mode().iloc[0] if len(df) > 0 else "N/A",
                "Models Used": ", ".join(df["model"].unique()),
            }
            report_df = pd.DataFrame([report])
            csv_bytes = report_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Report CSV", data=csv_bytes,
                              file_name="serenelle_analytics_report.csv", mime="text/csv")

    with col2:
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()

def page_history():
    render_header()
    st.markdown("### 📋 Classification History")
    st.caption("All classifications made during this session.")

    history = st.session_state.get("history", [])

    if not history:
        st.info("No classifications yet. Start classifying pantuns to build your history.")
        return

    col1, col2 = st.columns([1, 1])
    with col1:
        theme_filter = st.selectbox("Filter by Theme", ["All"] + CLASS_NAMES)
    with col2:
        model_filter = st.selectbox("Filter by Model", ["All"] + list(set(h.get("model", "Unknown") for h in history)))

    filtered = history
    if theme_filter != "All":
        filtered = [h for h in filtered if h.get("theme") == theme_filter]
    if model_filter != "All":
        filtered = [h for h in filtered if h.get("model") == model_filter]

    st.caption(f"Showing {len(filtered)} of {len(history)} records")

    if filtered:
        df = pd.DataFrame(filtered)
        df["theme_icon"] = df["theme"].apply(lambda x: get_theme_icon(x) if x else "❓")

        display_cols = ["time", "theme_icon", "theme", "model", "text"]
        df_display = df[[c for c in display_cols if c in df.columns]].copy()
        df_display.columns = ["Time", " ", "Theme", "Model", "Pantun Text"]

        st.dataframe(df_display, use_container_width=True, height=400)

        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download History CSV", data=csv_bytes,
                              file_name="serenelle_history.csv", mime="text/csv")
        with col2:
            if st.button("📊 Generate Report", use_container_width=True):
                st.session_state.page = "Analytics"
                st.rerun()
        with col3:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.history = []
                st.rerun()
    else:
        st.info("No records match the selected filters.")

# ----------------------------------------------------------------------------
# 11. MAIN NAVIGATION
# ----------------------------------------------------------------------------

def main():
    models = load_local_models()

    with st.sidebar:
        render_html("""
            <div class="sidebar-brand">
                <span class="brand-icon">📜</span>
                <div>
                    <div class="brand-text">Serenelle</div>
                    <div class="brand-sub">Aksara</div>
                </div>
            </div>
        """)
        st.divider()

        nav_items = [
            ("Dashboard", "📊"),
            ("Classify", "🎯"),
            ("Compare", "⚖️"),
            ("Themes", "📚"),
            ("Analytics", "📈"),
            ("History", "📋"),
        ]

        for label, icon in nav_items:
            is_active = st.session_state.page == label
            if st.button(
                f"{icon}  {label}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
                key=f"nav_{label}"
            ):
                st.session_state.page = label
                st.rerun()

        st.divider()

        history = st.session_state.get("history", [])
        st.caption(f"📝 Total: {len(history)} classifications")

        st.divider()
        st.caption("📌 **Team CDCS2306B2**")
        st.caption(f"Version {APP_VERSION}")

    page = st.session_state.page

    if page == "Dashboard":
        page_dashboard(models)
    elif page == "Classify":
        page_classify(models)
    elif page == "Compare":
        page_compare(models)
    elif page == "Themes":
        page_themes()
    elif page == "Analytics":
        page_analytics(models)
    elif page == "History":
        page_history()

if __name__ == "__main__":
    main()