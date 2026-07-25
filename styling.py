# ============================================================================
# STYLING — Serenelle Aksara design system (v3, premium)
#
# Palette: Black / Prussian Blue / Orange / Alabaster Grey / White
# ============================================================================

PALETTE = {
    "black": "#000000",
    "navy": "#14213D",
    "navy_deep": "#0C1730",
    "navy_light": "#243B60",
    "navy_soft": "#E9EBF1",
    "orange": "#FCA311",
    "orange_dark": "#DB8E0C",
    "orange_soft": "#FDEBCB",
    "cream": "#F3ECD9",
    "grey": "#E5E5E5",
    "grey_line": "#D2D2D2",
    "white": "#FFFFFF",
    "muted": "#5B5F66",
    "muted_light": "#8A8D93",
    "success": "#2E7D32",
    "success_soft": "#E8F5E9",
    "warning": "#E65100",
    "warning_soft": "#FFF3E0",
}


def get_custom_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --black: #000000;
    --navy: #14213D;
    --navy-deep: #0C1730;
    --navy-light: #243B60;
    --navy-soft: #E9EBF1;
    --orange: #FCA311;
    --orange-dark: #DB8E0C;
    --orange-soft: #FDEBCB;
    --cream: #F3ECD9;
    --grey: #E5E5E5;
    --grey-line: #D2D2D2;
    --white: #FFFFFF;
    --muted: #5B5F66;
    --muted-light: #8A8D93;
    --radius: 16px;
    --radius-sm: 10px;
    --shadow-sm: 0 1px 3px rgba(20, 33, 61, 0.06), 0 1px 2px rgba(20, 33, 61, 0.04);
    --shadow-md: 0 8px 30px rgba(20, 33, 61, 0.08), 0 2px 8px rgba(20, 33, 61, 0.05);
    --shadow-lg: 0 20px 50px rgba(20, 33, 61, 0.12), 0 6px 16px rgba(20, 33, 61, 0.06);
    --shadow-xl: 0 30px 60px rgba(20, 33, 61, 0.15), 0 10px 24px rgba(20, 33, 61, 0.08);
    --transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

/* ---------- Reset & Base ---------- */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--black);
    scroll-behavior: smooth;
}
h1, h2, h3, h4, .display-font {
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -0.02em;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
    background: var(--grey) !important;
    background-image: radial-gradient(ellipse at 20% 50%, rgba(20, 33, 61, 0.02) 0%, transparent 60%);
}
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 3rem !important;
    max-width: 1240px;
}

/* ---------- Animated Hero ---------- */
.serenelle-header {
    position: relative;
    background: linear-gradient(145deg, var(--navy) 0%, var(--navy-deep) 100%);
    padding: 2.4rem 2.8rem;
    border-radius: var(--radius);
    color: var(--white);
    margin-bottom: 2rem;
    box-shadow: var(--shadow-lg);
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.06);
}
.serenelle-header::before {
    content: "";
    position: absolute;
    top: -30%;
    right: -5%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(252, 163, 17, 0.25) 0%, rgba(252, 163, 17, 0) 70%);
    pointer-events: none;
}
.serenelle-header::after {
    content: "";
    position: absolute;
    bottom: -40%;
    left: -5%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(20, 33, 61, 0.4) 0%, transparent 70%);
    pointer-events: none;
}
.serenelle-header .kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(252, 163, 17, 0.12);
    border: 1px solid rgba(252, 163, 17, 0.3);
    color: var(--orange);
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.25rem 0.8rem;
    border-radius: 999px;
    margin-bottom: 0.6rem;
    position: relative;
    z-index: 1;
}
.serenelle-header .kicker .dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--orange);
    animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}
.serenelle-header h1 {
    color: var(--white);
    margin: 0;
    font-size: 2.4rem;
    font-weight: 700;
    position: relative;
    z-index: 1;
}
.serenelle-header h1 .accent {
    color: var(--orange);
}
.serenelle-header p {
    color: #AEB9D1;
    margin: 0.35rem 0 0 0;
    font-size: 1rem;
    position: relative;
    z-index: 1;
}

/* ---------- Glassmorphism Cards ---------- */
.card {
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.6);
    border-radius: var(--radius);
    padding: 1.5rem 1.6rem;
    margin-bottom: 1.2rem;
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
}
.card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
    background: rgba(255,255,255,0.95);
}

/* ---------- Premium Stat Cards ---------- */
.stat-card {
    background: var(--white);
    border: 1px solid var(--grey-line);
    border-radius: var(--radius);
    padding: 1.4rem 1.5rem;
    box-shadow: var(--shadow-sm);
    height: 100%;
    transition: var(--transition);
    position: relative;
    overflow: hidden;
}
.stat-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--orange), var(--navy));
    opacity: 0;
    transition: var(--transition);
}
.stat-card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-3px);
}
.stat-card:hover::before {
    opacity: 1;
}
.stat-card .stat-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: var(--navy-soft);
    font-size: 1.2rem;
    margin-bottom: 0.7rem;
    transition: var(--transition);
}
.stat-card:hover .stat-icon {
    background: var(--orange-soft);
    transform: scale(1.05);
}
.stat-card .stat-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: var(--navy);
    line-height: 1.1;
}
.stat-card .stat-label {
    color: var(--muted);
    font-size: 0.85rem;
    margin-top: 0.25rem;
    font-weight: 500;
}
.stat-card .stat-change {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 0.15rem 0.6rem;
    border-radius: 999px;
    margin-top: 0.3rem;
}
.stat-card .stat-change.positive {
    color: var(--success);
    background: var(--success_soft);
}
.stat-card .stat-change.negative {
    color: var(--warning);
    background: var(--warning_soft);
}

/* ---------- Hero Grid ---------- */
.hero-grid {
    display: grid;
    grid-template-columns: 1.5fr 1fr;
    gap: 1.2rem;
    margin-bottom: 1.8rem;
}
@media (max-width: 900px) {
    .hero-grid { grid-template-columns: 1fr; }
}
.hero-stat-card {
    position: relative;
    background: linear-gradient(145deg, var(--navy) 0%, var(--navy-deep) 100%);
    border-radius: var(--radius);
    padding: 1.8rem 2rem;
    color: var(--white);
    box-shadow: var(--shadow-lg);
    overflow: hidden;
    min-height: 200px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border: 1px solid rgba(255,255,255,0.06);
}
.hero-stat-card::after {
    content: "";
    position: absolute;
    top: -40%;
    right: -8%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(252,163,17,0.20) 0%, rgba(252,163,17,0) 70%);
    pointer-events: none;
}
.hero-stat-card .hero-label {
    font-size: 0.8rem;
    color: #B9C1D6;
    position: relative;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    font-weight: 500;
}
.hero-stat-card .hero-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.2rem;
    font-weight: 700;
    line-height: 1.05;
    margin: 0.2rem 0 1rem 0;
    position: relative;
}
.hero-stat-card .hero-chips {
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
    position: relative;
}
.hero-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 999px;
    padding: 0.3rem 0.8rem;
    font-size: 0.78rem;
    color: var(--white);
    font-weight: 500;
    transition: var(--transition);
}
.hero-chip:hover {
    background: rgba(255,255,255,0.15);
    transform: translateY(-1px);
}

.tint-card {
    background: var(--orange-soft);
    border: 1px solid #F2D9A0;
    border-radius: var(--radius);
    padding: 1.6rem 1.8rem;
    box-shadow: var(--shadow-sm);
    min-height: 200px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: var(--transition);
}
.tint-card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
}
.tint-card .tint-title {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.1rem;
    color: var(--navy);
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.4rem;
}
.tint-card p {
    color: #6B5109;
    font-size: 0.9rem;
    line-height: 1.6;
}
.tint-card .tint-stats {
    display: flex;
    gap: 1.5rem;
    margin-top: 0.5rem;
}
.tint-card .tint-stats .stat-item {
    display: flex;
    flex-direction: column;
}
.tint-card .tint-stats .stat-item .num {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.3rem;
    color: var(--navy);
}
.tint-card .tint-stats .stat-item .lbl {
    font-size: 0.7rem;
    color: #8A7A40;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

/* ---------- Feature Chips (Premium) ---------- */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 0.7rem;
}
.feature-chip {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    border-radius: var(--radius-sm);
    padding: 0.7rem 0.9rem;
    font-size: 0.85rem;
    font-weight: 500;
    transition: var(--transition);
    cursor: default;
}
.feature-chip:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-sm);
}
.feature-chip .fc-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 8px;
    font-size: 0.9rem;
    flex-shrink: 0;
}
.feature-chip.fc-navy { background: var(--navy-soft); color: var(--navy); }
.feature-chip.fc-navy .fc-icon { background: var(--navy); color: var(--white); }
.feature-chip.fc-orange { background: var(--orange-soft); color: #7A4A00; }
.feature-chip.fc-orange .fc-icon { background: var(--orange); color: var(--black); }
.feature-chip.fc-black { background: #EDEDED; color: var(--black); }
.feature-chip.fc-black .fc-icon { background: var(--black); color: var(--white); }
.feature-chip.fc-grey { background: var(--grey); color: var(--navy); border: 1px solid var(--grey-line); }
.feature-chip.fc-grey .fc-icon { background: var(--navy-light); color: var(--white); }

/* ---------- Theme Badge (Premium) ---------- */
.theme-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.6rem 1.2rem;
    border-radius: 999px;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1.1rem;
    color: var(--white);
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
}
.theme-badge:hover {
    transform: scale(1.02);
    box-shadow: var(--shadow-md);
}

/* ---------- Evidence Chips ---------- */
.evidence-chip {
    display: inline-block;
    background: var(--navy-soft);
    border: 1px solid #DCE3F0;
    border-radius: 999px;
    padding: 0.2rem 0.8rem;
    margin: 0.15rem 0.3rem 0.15rem 0;
    font-size: 0.8rem;
    color: var(--navy);
    font-weight: 500;
    transition: var(--transition);
}
.evidence-chip:hover {
    background: var(--navy-light);
    color: var(--white);
    transform: translateY(-1px);
}

/* ---------- Keyword Evidence: in-context highlighting ---------- */
.kw-context {
    background: var(--grey);
    border: 1px solid var(--grey-line);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1.1rem;
    font-size: 0.92rem;
    line-height: 1.9;
    color: var(--black);
}
.kw-mark {
    background: var(--orange);
    color: var(--black);
    padding: 0.05rem 0.35rem;
    border-radius: 5px;
    font-weight: 700;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
}

/* ---------- Literary Analysis grid ---------- */
.analysis-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.8rem;
    margin-bottom: 1.1rem;
}
@media (max-width: 768px) {
    .analysis-grid { grid-template-columns: repeat(2, 1fr); }
}
.analysis-tile {
    background: var(--white);
    border: 1px solid var(--grey-line);
    border-radius: var(--radius-sm);
    padding: 0.85rem 1rem;
}
.analysis-tile-label {
    font-size: 0.72rem;
    color: var(--muted-light);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}
.analysis-tile-value {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.4rem;
    color: var(--navy);
    line-height: 1.1;
}
.analysis-tile-sub {
    font-size: 0.75rem;
    margin-top: 0.3rem;
    font-weight: 600;
}
.analysis-tile-sub.ok { color: var(--success); }
.analysis-tile-sub.bad { color: var(--warning); }
.analysis-tile-sub:not(.ok):not(.bad) { color: var(--muted); font-weight: 500; }

/* ---------- Pembayang / Maksud split ---------- */
.pantun-split {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.8rem;
}
@media (max-width: 768px) {
    .pantun-split { grid-template-columns: 1fr; }
}
.pantun-split-block {
    background: var(--navy-soft);
    border-radius: var(--radius-sm);
    padding: 0.8rem 1rem;
}
.pantun-split-label {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--navy);
    margin-bottom: 0.35rem;
}
.pantun-split-label span {
    font-weight: 400;
    color: var(--muted);
    text-transform: none;
}
.pantun-split-text {
    font-size: 0.9rem;
    color: var(--black);
    line-height: 1.6;
}

/* ---------- Warning Box ---------- */
.warn-box {
    background: var(--orange-soft);
    border: 1px solid #F3CE87;
    border-left: 4px solid var(--orange-dark);
    color: #7A4A00;
    border-radius: var(--radius-sm);
    padding: 0.8rem 1.1rem;
    font-size: 0.9rem;
    box-shadow: var(--shadow-sm);
    display: flex;
    align-items: flex-start;
    gap: 0.6rem;
}
.warn-box .warn-icon {
    font-size: 1.2rem;
    flex-shrink: 0;
    margin-top: 0.1rem;
}

/* ---------- Model Cards ---------- */
.model-card {
    background: var(--white);
    border: 1px solid var(--grey-line);
    border-left: 4px solid var(--navy);
    border-radius: var(--radius-sm);
    padding: 1.2rem 1.4rem;
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
}
.model-card:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
}
.model-card.orange-accent { border-left-color: var(--orange); }
.model-card .model-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.05rem;
    color: var(--navy);
    margin-bottom: 0.35rem;
}
.model-card .model-metrics {
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.8;
}
.model-card .model-metrics .metric-highlight {
    font-weight: 600;
    color: var(--navy);
}
.model-card .big-metrics {
    display: flex;
    gap: 0.9rem;
    margin-top: 0.6rem;
}
.model-card .big-metric {
    flex: 1;
    background: var(--grey);
    border-radius: var(--radius-sm);
    padding: 0.75rem 0.9rem;
    text-align: center;
}
.model-card .big-metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.65rem;
    color: var(--navy);
    line-height: 1.1;
}
.model-card.orange-accent .big-metric-value {
    color: var(--orange-dark);
}
.model-card .big-metric-label {
    font-size: 0.72rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-top: 0.25rem;
    font-weight: 600;
}
.model-card .model-status {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.15rem 0.7rem;
    border-radius: 999px;
    margin-top: 0.5rem;
}
.model-card .model-status.ready {
    background: var(--success_soft);
    color: var(--success);
}
.model-card .model-status.loading {
    background: var(--warning_soft);
    color: var(--warning);
}

/* ---------- Confidence Meter ---------- */
.confidence-meter {
    background: var(--grey);
    border-radius: 999px;
    margin-top: 0.5rem;
    overflow: hidden;
    height: 10px;
    position: relative;
}
.confidence-meter .fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
}
.confidence-meter .fill::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    animation: shimmer 2s infinite;
}
@keyframes shimmer {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}

/* ---------- Comparison Table ---------- */
.compare-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    border-radius: var(--radius-sm);
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}
.compare-table th {
    background: var(--navy);
    color: var(--white);
    padding: 0.8rem 1rem;
    text-align: left;
    font-weight: 600;
    font-size: 0.85rem;
}
.compare-table td {
    background: var(--white);
    padding: 0.7rem 1rem;
    border-bottom: 1px solid var(--grey-line);
    font-size: 0.9rem;
}
.compare-table tr:last-child td {
    border-bottom: none;
}
.compare-table .winner {
    background: var(--orange-soft);
}
.compare-table .winner td:first-child::before {
    content: "🏆 ";
}

/* ---------- Progress Bar (Custom) ---------- */
.custom-progress {
    background: var(--grey);
    border-radius: 999px;
    height: 8px;
    overflow: hidden;
    margin: 0.5rem 0;
}
.custom-progress .progress-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--orange), var(--orange-dark));
    transition: width 0.5s ease;
}

/* ---------- Native Elements Override ---------- */
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * ,
[data-testid="stTable"], [data-testid="stTable"] * ,
[data-testid="stDataFrame"], [data-testid="stDataFrame"] * ,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] p,
[data-testid="stMetricValue"],
[data-testid="stMetricLabel"],
[data-testid="stMetricDelta"],
[data-testid="stRadio"] label,
[data-testid="stTextArea"] label,
[data-testid="stSelectbox"] label,
[data-testid="stFileUploader"] label {
    color: var(--black) !important;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: var(--muted) !important;
}
[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-weight: 700 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}
[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid var(--grey-line);
    border-radius: var(--radius-sm);
    padding: 0.9rem 1rem;
    box-shadow: var(--shadow-sm);
}

/* ---------- Chart frame (matplotlib figures were floating bare on the grey page) ---------- */
[data-testid="stImage"] {
    background: var(--white);
    border: 1px solid var(--grey-line);
    border-radius: var(--radius);
    box-shadow: var(--shadow-sm);
    padding: 1rem 1.1rem;
    margin-bottom: 1.2rem;
}
[data-testid="stImage"] img {
    border-radius: calc(var(--radius) - 8px);
}

/* ---------- Dataframe / table framing ---------- */
[data-testid="stDataFrame"] {
    border: 1px solid var(--grey-line) !important;
    border-radius: var(--radius-sm) !important;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
    margin-bottom: 0.6rem;
}
table thead th {
    color: var(--white) !important;
    background: var(--navy) !important;
    font-weight: 600 !important;
}
table td {
    background: var(--white) !important;
    color: var(--black) !important;
}
table {
    border-radius: var(--radius-sm);
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}

h2, h3 {
    margin-top: 0.4rem !important;
}
h3 {
    font-size: 1.25rem !important;
}

hr, [data-testid="stDivider"] {
    border-color: var(--grey-line) !important;
    margin: 1.6rem 0 !important;
}

/* ---------- Sidebar (Premium) ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--navy) 0%, var(--navy-deep) 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * {
    color: var(--white) !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.1) !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
    color: #9DA9C4 !important;
}
section[data-testid="stSidebar"] .sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.5rem 0 1rem 0;
}
section[data-testid="stSidebar"] .sidebar-brand .brand-icon {
    font-size: 2rem;
}
section[data-testid="stSidebar"] .sidebar-brand .brand-text {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.1rem;
}
section[data-testid="stSidebar"] .sidebar-brand .brand-sub {
    font-size: 0.65rem;
    color: #9DA9C4;
    letter-spacing: 0.04em;
}

/* ---------- Buttons (Premium) ---------- */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    transition: var(--transition) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--orange) 0%, var(--orange-dark) 100%) !important;
    border: none !important;
    color: var(--black) !important;
    font-weight: 600;
    box-shadow: 0 4px 16px rgba(252, 163, 17, 0.4) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(219, 142, 12, 0.5) !important;
}
.stButton > button[kind="primary"]:active {
    transform: translateY(0) !important;
}
.stButton > button[kind="secondary"] {
    background: var(--white) !important;
    border: 1.5px solid var(--grey-line) !important;
    color: var(--navy) !important;
}
.stButton > button[kind="secondary"]:hover {
    background: var(--navy-soft) !important;
    border-color: var(--navy) !important;
    transform: translateY(-2px) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* Sidebar Nav */
section[data-testid="stSidebar"] .stButton > button {
    text-align: left !important;
    justify-content: flex-start !important;
    padding-left: 1rem !important;
    font-weight: 500 !important;
    border-radius: var(--radius-sm) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #C7D0E4 !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255,255,255,0.08) !important;
    border-color: rgba(255,255,255,0.12) !important;
    color: var(--white) !important;
    transform: translateX(4px) !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: rgba(252, 163, 17, 0.16) !important;
    border: 1px solid var(--orange) !important;
    color: var(--orange) !important;
    box-shadow: none !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: rgba(252, 163, 17, 0.25) !important;
    transform: translateX(4px) !important;
}

/* ---------- Form Elements ---------- */
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    background: var(--white) !important;
    color: var(--black) !important;
    border: 1.5px solid var(--grey-line) !important;
    border-radius: var(--radius-sm) !important;
    transition: var(--transition) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {
    border-color: var(--orange) !important;
    box-shadow: 0 0 0 4px rgba(252, 163, 17, 0.12) !important;
}
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--muted-light) !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: var(--white) !important;
    color: var(--black) !important;
    border-color: var(--grey-line) !important;
    border-radius: var(--radius-sm) !important;
}
[data-testid="stFileUploaderDropzone"] {
    background: var(--white) !important;
    border: 2px dashed #C2BFB2 !important;
    border-radius: var(--radius-sm) !important;
    transition: var(--transition) !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--orange) !important;
    background: var(--orange-soft) !important;
}
[data-testid="stFileUploaderDropzone"] * {
    color: var(--black) !important;
}

[data-testid="stRadio"] label span {
    color: var(--black) !important;
}
[data-testid="stRadio"] > div {
    gap: 0.5rem;
}

/* ---------- Expander ---------- */
[data-testid="stExpander"] {
    background: var(--white);
    border: 1px solid var(--grey-line) !important;
    border-radius: var(--radius-sm) !important;
    box-shadow: var(--shadow-sm);
}
[data-testid="stExpander"]:hover {
    box-shadow: var(--shadow-md);
}

/* ---------- Animations ---------- */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
.fade-in {
    animation: fadeInUp 0.5s ease forwards;
}

/* ---------- Responsive ---------- */
@media (max-width: 768px) {
    .serenelle-header {
        padding: 1.5rem 1.2rem;
    }
    .serenelle-header h1 {
        font-size: 1.6rem;
    }
    .stat-card .stat-value {
        font-size: 1.6rem;
    }
    .hero-stat-card .hero-number {
        font-size: 2.4rem;
    }
    .feature-grid {
        grid-template-columns: 1fr 1fr;
    }
    .tint-card .tint-stats {
        flex-direction: column;
        gap: 0.5rem;
    }
}

@media (max-width: 480px) {
    .feature-grid {
        grid-template-columns: 1fr;
    }
    .hero-grid {
        grid-template-columns: 1fr;
    }
}

/* ============================================================================
   DARK-BACKGROUND TEXT FIX
   The block above (~line 470, "Native Elements Override") forces every
   h1-h4/p/span/li/label inside stAppViewContainer AND every descendant of
   stMarkdownContainer to pure black with !important. That's correct for
   text sitting on the light grey page, but it also silently blacked out
   every element that's actually meant to sit on a dark/navy background:
   the hero header, the dashboard hero card, and theme badges. Black text
   on navy is nearly invisible — that's the "header text disappeared" bug.
   These rules are deliberately placed at the very end of the stylesheet:
   with equal specificity, the later rule wins the cascade, so this is what
   actually overrides the earlier black-text block instead of just adding
   more competing !important declarations that could go either way.
   ============================================================================ */
[data-testid="stMarkdownContainer"] .serenelle-header h1,
[data-testid="stAppViewContainer"] .serenelle-header h1,
[data-testid="stMarkdownContainer"] .serenelle-header p,
[data-testid="stAppViewContainer"] .serenelle-header p,
[data-testid="stMarkdownContainer"] .serenelle-header .kicker,
[data-testid="stAppViewContainer"] .serenelle-header .kicker {
    color: var(--cream) !important;
}
[data-testid="stMarkdownContainer"] .serenelle-header h1 .accent,
[data-testid="stAppViewContainer"] .serenelle-header h1 .accent {
    color: var(--orange) !important;
}
[data-testid="stMarkdownContainer"] .hero-stat-card .hero-label,
[data-testid="stAppViewContainer"] .hero-stat-card .hero-label,
[data-testid="stMarkdownContainer"] .hero-stat-card .hero-number,
[data-testid="stAppViewContainer"] .hero-stat-card .hero-number,
[data-testid="stMarkdownContainer"] .hero-stat-card .hero-chip,
[data-testid="stAppViewContainer"] .hero-stat-card .hero-chip {
    color: var(--cream) !important;
}
[data-testid="stMarkdownContainer"] .theme-badge,
[data-testid="stAppViewContainer"] .theme-badge {
    color: var(--cream) !important;
}
[data-testid="stMarkdownContainer"] .evidence-chip:hover,
[data-testid="stAppViewContainer"] .evidence-chip:hover {
    color: var(--cream) !important;
}
section[data-testid="stSidebar"] .brand-text,
section[data-testid="stSidebar"] .brand-sub,
section[data-testid="stSidebar"] .stButton > button {
    color: var(--cream) !important;
}

</style>
"""