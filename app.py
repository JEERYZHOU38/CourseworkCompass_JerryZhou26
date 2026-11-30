import html
import math
import streamlit as st
from agent import analyse_assignment


# ============================================================
# 1. Page configuration
# ============================================================

st.set_page_config(
    page_title="Coursework Compass | Academic Intelligence",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# 2. Visual system
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
        --cc-bg: #07111f;
        --cc-panel: rgba(13, 30, 50, .88);
        --cc-line: rgba(120, 180, 220, .19);
        --cc-text: #eaf4ff;
        --cc-muted: #9bb1c8;
        --cc-blue: #65c8ff;
        --cc-cyan: #69e4df;
        --cc-violet: #9a8cff;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Base background plus slow-moving colour fields */
    .stApp {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        background:
            radial-gradient(ellipse at 12% 4%, rgba(27, 104, 173, .20), transparent 35%),
            radial-gradient(ellipse at 88% 18%, rgba(32, 166, 190, .13), transparent 32%),
            radial-gradient(ellipse at 48% 92%, rgba(105, 91, 202, .10), transparent 34%),
            linear-gradient(145deg, #07111f 0%, #091729 48%, #07111f 100%);
        background-size: 150% 150%;
        animation: cc-background-drift 28s ease-in-out infinite alternate;
        color: var(--cc-text);
    }

    .stApp::before,
    .stApp::after {
        content: "";
        position: fixed;
        inset: -32%;
        z-index: 0;
        pointer-events: none;
        border-radius: 50%;
        filter: blur(42px);
        will-change: transform, opacity;
    }

    .stApp::before {
        background:
            radial-gradient(ellipse at 22% 33%, rgba(35, 143, 224, .18) 0%, transparent 36%),
            radial-gradient(ellipse at 72% 58%, rgba(44, 205, 196, .14) 0%, transparent 35%),
            radial-gradient(ellipse at 52% 18%, rgba(127, 104, 230, .10) 0%, transparent 31%);
        animation: cc-wave-one 27s ease-in-out infinite alternate;
    }

    .stApp::after {
        background:
            radial-gradient(ellipse at 72% 28%, rgba(35, 178, 210, .14) 0%, transparent 34%),
            radial-gradient(ellipse at 27% 73%, rgba(73, 111, 220, .15) 0%, transparent 38%);
        animation: cc-wave-two 34s ease-in-out infinite alternate;
        opacity: .82;
    }

    @keyframes cc-background-drift {
        0% { background-position: 0% 35%; }
        100% { background-position: 100% 65%; }
    }

    @keyframes cc-wave-one {
        0%   { transform: translate3d(-4%, -2%, 0) scale(.94) rotate(0deg); }
        50%  { transform: translate3d(3%, 3%, 0) scale(1.06) rotate(8deg); }
        100% { transform: translate3d(7%, -3%, 0) scale(1.12) rotate(-5deg); }
    }

    @keyframes cc-wave-two {
        0%   { transform: translate3d(5%, 4%, 0) scale(1.08) rotate(0deg); }
        50%  { transform: translate3d(-4%, -2%, 0) scale(.96) rotate(-9deg); }
        100% { transform: translate3d(-7%, 3%, 0) scale(1.10) rotate(6deg); }
    }

    [data-testid="stHeader"] {
        background: rgba(7, 17, 31, .60);
        backdrop-filter: blur(14px);
        position: relative;
        z-index: 2;
    }

    [data-testid="stMain"] {
        position: relative;
        z-index: 1;
    }

    [data-testid="stMain"] .block-container {
        max-width: 1480px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Manrope', 'Space Grotesk', sans-serif !important;
        color: #eff7ff !important;
        letter-spacing: -.035em;
        font-weight: 750 !important;
    }

    h1 { letter-spacing: -.045em !important; }

    p, label, li, .stMarkdown {
        color: #d7e5f3;
    }

    .cc-eyebrow {
        color: #83d4ff;
        font-size: .70rem;
        font-weight: 800;
        letter-spacing: .19em;
        text-transform: uppercase;
    }

    .cc-hero {
        position: relative;
        overflow: hidden;
        padding: 2.25rem 2.3rem 2rem;
        border: 1px solid rgba(100, 190, 240, .24);
        border-radius: 25px;
        background:
            linear-gradient(115deg, rgba(18, 48, 78, .94), rgba(10, 27, 47, .91) 58%, rgba(12, 39, 57, .88));
        box-shadow: 0 22px 70px rgba(0, 0, 0, .24), inset 0 1px 0 rgba(255,255,255,.05);
        margin-bottom: 1.6rem;
    }

    .cc-hero:after {
        content: "";
        position: absolute;
        width: 390px;
        height: 390px;
        right: -100px;
        top: -190px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(65, 177, 255, .22), rgba(87, 220, 218, .06) 42%, transparent 70%);
        pointer-events: none;
        animation: cc-hero-orbit 14s ease-in-out infinite alternate;
    }

    @keyframes cc-hero-orbit {
        from { transform: translate3d(0, 0, 0) scale(.92); opacity: .65; }
        to   { transform: translate3d(-30px, 24px, 0) scale(1.12); opacity: 1; }
    }

    .cc-brand {
        display: flex;
        align-items: center;
        gap: 13px;
        margin-bottom: 1.25rem;
        position: relative;
        z-index: 1;
    }

    .cc-brand-mark {
        width: 44px;
        height: 44px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        color: #a7edff;
        font-size: 1.4rem;
        background: linear-gradient(145deg, rgba(56, 149, 218, .28), rgba(34, 88, 128, .14));
        border: 1px solid rgba(107, 203, 255, .38);
        box-shadow: 0 0 28px rgba(57, 174, 255, .16);
    }

    .cc-brand-name {
        font: 800 .92rem 'Space Grotesk', sans-serif;
        letter-spacing: .17em;
        color: #e4f3ff;
    }

    .cc-brand-caption {
        color: #91abc4;
        font-size: .67rem;
        letter-spacing: .13em;
        margin-top: 3px;
    }

    .cc-hero h1 {
        font-size: clamp(2.15rem, 4.4vw, 3.55rem) !important;
        margin: 0 0 .55rem 0 !important;
        line-height: 1.07;
        position: relative;
        z-index: 1;
    }

    .cc-hero-copy {
        max-width: 790px;
        color: #b3c8dc;
        font-size: 1rem;
        line-height: 1.75;
        position: relative;
        z-index: 1;
    }

    .cc-chip-row {
        display: flex;
        gap: 9px;
        flex-wrap: wrap;
        margin-top: 1.25rem;
        position: relative;
        z-index: 1;
    }

    .cc-chip {
        border: 1px solid rgba(112, 188, 239, .23);
        background: rgba(49, 112, 158, .15);
        border-radius: 999px;
        padding: 6px 12px;
        color: #c5e4fa;
        font-size: .72rem;
        letter-spacing: .025em;
        backdrop-filter: blur(8px);
    }

    .cc-panel {
        position: relative;
        isolation: isolate;
        border-radius: 18px;
        padding: 1.25rem 1.3rem;
        background: linear-gradient(145deg, rgba(17, 37, 60, .94), rgba(10, 25, 43, .97));
        border: 1px solid rgba(111, 166, 207, .18);
        box-shadow: 0 15px 40px rgba(0,0,0,.16), inset 0 1px 0 rgba(255,255,255,.03);
        margin-bottom: 1rem;
    }

    /* A slightly thicker rotating multicolour border */
    .cc-glow-panel {
        border: 3px solid transparent;
        background:
            linear-gradient(145deg, rgba(17, 37, 60, .98), rgba(10, 25, 43, .99)) padding-box,
            conic-gradient(from var(--angle, 0deg),
                rgba(37, 100, 161, .42),
                rgba(71, 190, 255, 1),
                rgba(142, 126, 255, .70),
                rgba(90, 224, 229, 1),
                rgba(37, 100, 161, .42)) border-box;
        animation: cc-border-turn 13s linear infinite;
        box-shadow: 0 0 30px rgba(39, 150, 220, .12), 0 18px 45px rgba(0,0,0,.18);
    }

    @property --angle {
        syntax: '<angle>';
        initial-value: 0deg;
        inherits: false;
    }

    @keyframes cc-border-turn {
        to { --angle: 360deg; }
    }

    .cc-section-head {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: .25rem 0 1rem;
    }

    .cc-section-num {
        color: #76d0ff;
        font: 700 .74rem 'Space Grotesk', sans-serif;
        letter-spacing: .13em;
    }

    .cc-section-title {
        color: #eff7ff;
        font: 700 1.2rem 'Manrope', sans-serif;
    }

    .cc-section-sub {
        color: #9ab1c8;
        font-size: .84rem;
        margin: .2rem 0 1rem;
        line-height: 1.6;
    }

    .stTextArea textarea {
        background: rgba(5, 17, 31, .80) !important;
        color: #eaf4ff !important;
        border: 1px solid rgba(112, 166, 207, .23) !important;
        border-radius: 13px !important;
        line-height: 1.65 !important;
        font-family: 'DM Sans', sans-serif !important;
    }

    .stTextArea textarea:focus {
        border-color: rgba(80, 190, 255, .78) !important;
        box-shadow: 0 0 0 1px rgba(80, 190, 255, .27), 0 0 24px rgba(57, 160, 226, .12) !important;
    }

    .stTextArea label, .stTextInput label {
        color: #bfd2e4 !important;
        font-weight: 600 !important;
    }

    .stButton > button {
        min-height: 3.2rem;
        border-radius: 12px !important;
        border: 1px solid rgba(116, 211, 255, .52) !important;
        color: #f4fbff !important;
        font-weight: 700 !important;
        letter-spacing: .025em;
        background: linear-gradient(105deg, #1766a4, #168db4 55%, #1766a4) !important;
        box-shadow: 0 8px 28px rgba(22, 133, 194, .22), inset 0 1px 0 rgba(255,255,255,.17);
        transition: all .25s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: rgba(144, 230, 255, .85) !important;
        box-shadow: 0 10px 32px rgba(35, 164, 220, .34), 0 0 22px rgba(54, 183, 239, .17);
    }

    /* The action row receives the same animated colour treatment */
    [data-testid="stHorizontalBlock"]:has(.stButton) {
        border: 3px solid transparent;
        border-radius: 19px;
        padding: 1rem 1.1rem;
        background:
            linear-gradient(145deg, rgba(17, 37, 60, .97), rgba(10, 25, 43, .98)) padding-box,
            conic-gradient(from var(--angle, 0deg), rgba(37, 100, 161, .42), rgba(71, 190, 255, 1), rgba(142, 126, 255, .70), rgba(90, 224, 229, 1), rgba(37, 100, 161, .42)) border-box;
        animation: cc-border-turn 13s linear infinite;
        box-shadow: 0 0 26px rgba(39, 150, 220, .10), 0 16px 38px rgba(0,0,0,.15);
    }

    [data-testid="stMetric"] {
        background: rgba(16, 39, 63, .76);
        border: 1px solid rgba(108, 167, 211, .18);
        border-radius: 14px;
        padding: 14px 16px;
    }

    [data-testid="stMetricLabel"] { color: #91abc4 !important; }
    [data-testid="stMetricValue"] { color: #e9f6ff !important; }

    [data-testid="stExpander"] {
        background: rgba(13, 29, 48, .78);
        border: 1px solid rgba(112, 166, 207, .18);
        border-radius: 13px;
        margin-bottom: .55rem;
    }

    [data-testid="stExpander"] summary {
        color: #e2effb !important;
        font-weight: 600;
    }

    [data-testid="stProgress"] > div > div {
        background: linear-gradient(90deg, #287fc1, #57c9f5, #69e4df) !important;
        border-radius: 999px;
    }

    .cc-dimension-card {
        border: 1px solid rgba(105, 164, 207, .18);
        background: linear-gradient(145deg, rgba(16, 37, 60, .89), rgba(10, 25, 43, .91));
        border-radius: 15px;
        padding: 1rem 1.1rem;
        min-height: 125px;
        margin-bottom: .65rem;
    }

    .cc-dim-index {
        color: #68c7ff;
        font: 700 .72rem 'Space Grotesk', sans-serif;
        letter-spacing: .14em;
    }

    .cc-dim-name {
        color: #e7f2fc;
        font-weight: 700;
        font-size: .93rem;
        margin: .35rem 0 .65rem;
        min-height: 2.5em;
    }

    .cc-status {
        display: inline-block;
        border-radius: 999px;
        padding: 4px 9px;
        font-size: .69rem;
        font-weight: 700;
        letter-spacing: .04em;
    }

    .cc-status-strong { color: #8ce6c0; background: rgba(54, 172, 127, .13); border: 1px solid rgba(85, 210, 157, .25); }
    .cc-status-developing { color: #f2d28a; background: rgba(201, 151, 57, .13); border: 1px solid rgba(222, 177, 85, .25); }
    .cc-status-needs_revision { color: #ffaaa7; background: rgba(206, 82, 82, .13); border: 1px solid rgba(233, 110, 110, .25); }
    .cc-status-not_assessable { color: #a9bdd1; background: rgba(119, 145, 169, .13); border: 1px solid rgba(150, 174, 197, .22); }

    .cc-callout {
        border-left: 2px solid #4ebaff;
        background: rgba(42, 118, 168, .10);
        padding: .75rem .9rem;
        border-radius: 0 10px 10px 0;
        color: #c5d9ea;
        line-height: 1.7;
        margin: .45rem 0 .8rem;
    }

    .cc-footer {
        color: #7891aa;
        text-align: center;
        font-size: .75rem;
        letter-spacing: .05em;
        padding: 2rem 0 .5rem;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(13, 29, 48, .60);
        border-color: rgba(112, 166, 207, .18) !important;
        border-radius: 15px !important;
    }

    @media (max-width: 800px) {
        [data-testid="stMain"] .block-container { padding: 1.1rem 1rem 3rem; }
        .cc-hero { padding: 1.6rem 1.35rem; }
        .cc-hero h1 { font-size: 2.15rem !important; }
        [data-testid="stHorizontalBlock"]:has(.stButton) { padding: .8rem; }
    }

    @media (prefers-reduced-motion: reduce) {
        .stApp, .stApp::before, .stApp::after, .cc-hero:after,
        .cc-glow-panel, [data-testid="stHorizontalBlock"]:has(.stButton) {
            animation: none !important;
        }
        .stButton > button { transition: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. Helpers
# ============================================================

STATUS_LABELS = {
    "strong": "Strong",
    "developing": "Developing",
    "needs_revision": "Needs Revision",
    "not_assessable": "Not Assessable",
}

STATUS_SCORES = {
    "strong": 90,
    "developing": 65,
    "needs_revision": 35,
    "not_assessable": 0,
}


def safe_text(value):
    """Escape model-generated text before inserting it into custom HTML."""
    if value is None:
        return ""
    return html.escape(str(value)).replace("\n", "<br>")


def status_label(status):
    return STATUS_LABELS.get(status, "Not Assessed")


def status_badge(status):
    safe_status = status if status in STATUS_LABELS else "not_assessable"
    return (
        f'<span class="cc-status cc-status-{safe_status}">'
        f'{status_label(status)}</span>'
    )


def normalise_items(items):
    if items is None:
        return []
    if isinstance(items, list):
        return items
    return [items]


def render_items(items, empty_message="No information provided."):
    items = normalise_items(items)
    if not items:
        st.caption(empty_message)
        return

    for item in items:
        if isinstance(item, dict):
            heading = item.get("action") or item.get("label") or item.get("point")
            detail = item.get("reason") or item.get("explanation") or item.get("detail")
            if heading:
                st.markdown(f"**{heading}**")
            if detail:
                st.write(detail)
            if not heading and not detail:
                st.write(item)
        else:
            st.markdown(f"- {item}")


def score_for_dimension(dimension):
    if not isinstance(dimension, dict):
        return 0
    status = dimension.get("status", "not_assessable")
    return STATUS_SCORES.get(status, 0)


def make_radar_svg(dimensions):
    """Build a lightweight six-axis radar chart using inline SVG."""
    labels = [
        "Compliance", "Academic style", "References",
        "Argumentation", "Coherence", "Cohesion"
    ]
    values = [
        score_for_dimension(dimensions[i]) if i < len(dimensions) else 0
        for i in range(6)
    ]

    cx, cy, radius = 180, 158, 108
    angles = [-90 + i * 60 for i in range(6)]

    def point(value, angle):
        r = radius * value / 100
        rad = math.radians(angle)
        return cx + r * math.cos(rad), cy + r * math.sin(rad)

    rings = []
    for level in (25, 50, 75, 100):
        pts = [point(level, angle) for angle in angles]
        point_string = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        rings.append(
            f'<polygon points="{point_string}" fill="none" '
            f'stroke="rgba(145,180,210,.20)" stroke-width="1"/>'
        )

    axes = []
    for angle in angles:
        x, y = point(100, angle)
        axes.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" '
            f'stroke="rgba(145,180,210,.22)" stroke-width="1"/>'
        )

    value_points = [point(value, angle) for value, angle in zip(values, angles)]
    value_string = " ".join(f"{x:.1f},{y:.1f}" for x, y in value_points)
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="#75d7ff" '
        f'stroke="#0a1b2d" stroke-width="2"/>'
        for x, y in value_points
    )

    label_positions = []
    for label, angle in zip(labels, angles):
        x, y = point(122, angle)
        anchor = "middle"
        if x < cx - 12:
            anchor = "end"
        elif x > cx + 12:
            anchor = "start"
        label_positions.append(
            f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="{anchor}" '
            f'font-size="10.5" fill="#9eb6cc">{html.escape(label)}</text>'
        )

    return f"""
    <svg viewBox="0 0 360 320" role="img" aria-label="Six dimension status radar chart"
         style="width:100%;max-width:440px;height:auto;display:block;margin:auto">
      <defs>
        <linearGradient id="radarFill" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#45b9ff" stop-opacity=".38"/>
          <stop offset="100%" stop-color="#58e0dc" stop-opacity=".12"/>
        </linearGradient>
      </defs>
      {''.join(rings)}
      {''.join(axes)}
      <polygon points="{value_string}" fill="url(#radarFill)"
               stroke="#63cfff" stroke-width="2.2" stroke-linejoin="round"/>
      {dots}
      {''.join(label_positions)}
    </svg>
    """


def make_status_ring(dimensions):
    counts = {
        "strong": 0,
        "developing": 0,
        "needs_revision": 0,
        "not_assessable": 0,
    }
    for dimension in dimensions:
        if not isinstance(dimension, dict):
            continue
        status = dimension.get("status", "not_assessable")
        if status not in counts:
            status = "not_assessable"
        counts[status] += 1

    total = max(len(dimensions), 1)
    colors = {
        "strong": "#55d5a4",
        "developing": "#e8bd68",
        "needs_revision": "#ed817d",
        "not_assessable": "#71869c",
    }
    segments = []
    start = 0.0
    for key in ("strong", "developing", "needs_revision", "not_assessable"):
        extent = counts[key] / total * 360
        end = start + extent
        segments.append(f"{colors[key]} {start:.1f}deg {end:.1f}deg")
        start = end

    gradient = ", ".join(segments)
    return f"""
    <div style="display:flex;justify-content:center;align-items:center;padding:12px 0 18px">
      <div style="width:154px;height:154px;border-radius:50%;
          background:conic-gradient({gradient});display:grid;place-items:center;
          box-shadow:0 0 28px rgba(63,166,219,.10)">
        <div style="width:116px;height:116px;border-radius:50%;
            background:#10243a;display:flex;flex-direction:column;
            justify-content:center;align-items:center;border:1px solid rgba(140,185,220,.15)">
          <div style="font:700 2rem 'Space Grotesk',sans-serif;color:#edf7ff">{len(dimensions)}</div>
          <div style="font-size:.65rem;letter-spacing:.13em;color:#91abc4">DIMENSIONS</div>
        </div>
      </div>
    </div>
    """


def render_legend(dimensions):
    counts = {
        "strong": 0,
        "developing": 0,
        "needs_revision": 0,
        "not_assessable": 0,
    }
    for dimension in dimensions:
        if not isinstance(dimension, dict):
            continue
        status = dimension.get("status", "not_assessable")
        if status not in counts:
            status = "not_assessable"
        counts[status] += 1

    colors = {
        "strong": "#55d5a4",
        "developing": "#e8bd68",
        "needs_revision": "#ed817d",
        "not_assessable": "#71869c",
    }
    for key in ("strong", "developing", "needs_revision", "not_assessable"):
        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:center;
                        padding:5px 2px;color:#afc2d5;font-size:.83rem">
              <span><span style="display:inline-block;width:8px;height:8px;
                    border-radius:50%;background:{colors[key]};margin-right:9px"></span>
                    {status_label(key)}</span>
              <strong style="color:#e8f2fc">{counts[key]}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_dimension_detail(dimension, index):
    if not isinstance(dimension, dict):
        st.warning(f"Dimension {index + 1} has an unexpected data format.")
        return

    name = dimension.get("name", f"Dimension {index + 1}")
    status = dimension.get("status", "not_assessable")

    with st.expander(
        f"{index + 1:02d}  ·  {name}  ·  {status_label(status)}",
        expanded=(index == 0),
    ):
        st.markdown(status_badge(status), unsafe_allow_html=True)

        left, right = st.columns(2)
        with left:
            st.markdown("**Strengths**")
            render_items(dimension.get("strengths", []))
            st.markdown("**Identified Issues**")
            render_items(dimension.get("identified_issues", []))
        with right:
            st.markdown("**Evidence from Your Draft**")
            render_items(
                dimension.get("draft_evidence", []),
                "No specific draft evidence provided.",
            )
            st.markdown("**Recommendations**")
            render_items(dimension.get("recommendations", []))

        st.markdown("**Why It Matters**")
        st.markdown(
            f'<div class="cc-callout">{safe_text(dimension.get("why_it_matters", "No explanation provided."))}</div>',
            unsafe_allow_html=True,
        )


def render_revision_plan(plan):
    plan = normalise_items(plan)
    if not plan:
        st.info("No revision plan was generated.")
        return

    for index, item in enumerate(plan):
        if isinstance(item, dict):
            priority = item.get("priority", index + 1)
            action = item.get("action", "Improvement task")
            reason = item.get("reason", "")
        else:
            priority, action, reason = index + 1, str(item), ""

        st.markdown(
            f"""
            <div class="cc-panel" style="display:flex;gap:15px;align-items:flex-start">
              <div style="min-width:34px;height:34px;border-radius:10px;
                  display:grid;place-items:center;background:rgba(56,153,215,.16);
                  border:1px solid rgba(93,190,245,.24);color:#8bdcff;
                  font:700 .9rem 'Space Grotesk',sans-serif">{safe_text(priority)}</div>
              <div>
                <div style="font-weight:700;color:#eaf5ff;margin-bottom:5px">{safe_text(action)}</div>
                <div style="color:#9fb5ca;font-size:.87rem;line-height:1.6">{safe_text(reason)}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_reliability(reliability):
    reliability = reliability if isinstance(reliability, dict) else {}
    sections = [
        ("Python Verified", "python_verified"),
        ("Model Assessed", "model_assessed"),
        ("Not Verified", "not_verified"),
    ]
    cols = st.columns(3)
    for col, (title, key) in zip(cols, sections):
        with col:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                render_items(reliability.get(key, []), "None listed.")


# ============================================================
# 4. Header
# ============================================================

st.markdown(
    """
    <div class="cc-hero">
      <div class="cc-brand">
        <div class="cc-brand-mark">⌖</div>
        <div>
          <div class="cc-brand-name">COURSEWORK COMPASS</div>
          <div class="cc-brand-caption">ACADEMIC INTELLIGENCE PLATFORM</div>
        </div>
      </div>
      <div class="cc-eyebrow">Think clearly · Write confidently</div>
      <h1>Academic Intelligence.</h1>
      <div class="cc-hero-copy">
        Go beyond surface-level proofreading. Understand your assignment,
        examine your reasoning, and turn structured feedback into a focused
        revision strategy.
      </div>
      <div class="cc-chip-row">
        <span class="cc-chip">AI-powered assessment</span>
        <span class="cc-chip">Six-dimensional analysis</span>
        <span class="cc-chip">Evidence-led feedback</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 5. Input workspace
# ============================================================

st.markdown(
    '<div class="cc-section-head"><span class="cc-section-num">01 / INPUT</span>'
    '<span class="cc-section-title">Assignment workspace</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="cc-section-sub">Provide the original assignment requirements and your complete draft to begin.</div>',
    unsafe_allow_html=True,
)

brief_col, draft_col = st.columns([0.9, 1.1], gap="large")

with brief_col:
    st.markdown('<div class="cc-eyebrow">01 — THE REQUIREMENTS</div>', unsafe_allow_html=True)
    st.markdown("### Assignment Brief")
    brief = st.text_area(
        "Assignment instructions",
        height=260,
        placeholder="Paste the original assignment brief, including the task, word limit and assessment requirements...",
        key="assignment_brief",
        label_visibility="collapsed",
    )
    st.caption("Tip: Include the full task description and marking criteria where available.")

with draft_col:
    st.markdown('<div class="cc-eyebrow">02 — YOUR WORK</div>', unsafe_allow_html=True)
    st.markdown("### Academic Draft")
    draft = st.text_area(
        "Your academic draft",
        height=260,
        placeholder="Paste your complete draft here, including in-text citations and reference list...",
        key="academic_draft",
        label_visibility="collapsed",
    )
    st.caption("Your draft is assessed against the requirements you provide above.")

button_col, note_col = st.columns([1, 2], vertical_alignment="center")
with button_col:
    analyse_button = st.button(
        "✦  Analyse My Coursework",
        type="primary",
        use_container_width=True,
    )
with note_col:
    st.markdown(
        '<div style="color:#a7bfd4;font-size:.84rem;line-height:1.65">'
        'The agent checks measurable requirements with Python tools and evaluates '
        'academic qualities using its language model. Results distinguish verified '
        'checks from model-based judgement.</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# 6. Agent execution with live progress
# ============================================================

if analyse_button:
    if not brief.strip() or not draft.strip():
        st.warning("Please provide both the Assignment Brief and your Draft.")
    else:
        # Avoid displaying an old report if this new analysis fails.
        st.session_state.pop("analysis_report", None)
        st.session_state.pop("analysis_logs", None)

        try:
            with st.status(
                "Coursework Compass is analysing your work...",
                expanded=True,
            ) as status_box:
                progress_bar = st.progress(0)
                progress_text = st.empty()

                def update_progress(percent, message):
                    """Receive progress events emitted by the backend Agent."""
                    safe_percent = max(0, min(int(percent), 100))
                    progress_bar.progress(safe_percent)
                    progress_text.markdown(
                        f"**{safe_percent}%**  ·  {message}"
                    )

                result = analyse_assignment(
                    brief=brief,
                    draft=draft,
                    progress_callback=update_progress,
                )

                if result.get("status") == "completed":
                    st.session_state["analysis_report"] = result["final_answer"]
                    st.session_state["analysis_logs"] = result.get("tool_logs", [])
                    status_box.update(
                        label="Analysis completed",
                        state="complete",
                        expanded=False,
                    )
                else:
                    error_message = result.get(
                        "error",
                        result.get("final_answer", "The Agent could not complete the analysis."),
                    )
                    status_box.update(
                        label="Analysis could not be completed",
                        state="error",
                        expanded=True,
                    )
                    st.error(str(error_message))

                    if result.get("error_context"):
                        with st.expander("Technical error context"):
                            st.code(result["error_context"])
                    if result.get("raw_answer"):
                        with st.expander("View raw model response"):
                            st.text(result["raw_answer"])

        except Exception as error:
            st.error("An unexpected error occurred while analysing your coursework.")
            st.exception(error)


# ============================================================
# 7. Results dashboard
# ============================================================

if "analysis_report" in st.session_state:
    report = st.session_state["analysis_report"]
    dimensions = report.get("dimensions", [])
    dimensions = dimensions if isinstance(dimensions, list) else []

    st.markdown("---")
    st.markdown(
        '<div class="cc-section-head"><span class="cc-section-num">02 / INSIGHTS</span>'
        '<span class="cc-section-title">Your assessment dashboard</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="cc-eyebrow">{safe_text(report.get("subtitle", "PERSONALISED ACADEMIC ASSESSMENT"))}</div>',
        unsafe_allow_html=True,
    )
    st.title(report.get("title", "Six-Dimensional Analysis"))

    with st.container(border=True):
        st.markdown('<div class="cc-eyebrow">EXECUTIVE OVERVIEW</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="font-size:1.02rem;line-height:1.8;color:#d3e3f1">'
            f'{safe_text(report.get("overall_assessment", "No overall assessment available."))}</div>',
            unsafe_allow_html=True,
        )

    if len(dimensions) != 6:
        st.warning(
            "The report does not contain exactly six dimensions. "
            "Visual indicators reflect the dimensions returned."
        )

    radar_col, ring_col = st.columns([1.35, 0.85], gap="large")

    with radar_col:
        with st.container(border=True):
            st.markdown('<div class="cc-eyebrow">PROFILE / SIX DIMENSIONS</div>', unsafe_allow_html=True)
            st.markdown("### Academic performance profile")
            st.markdown(make_radar_svg(dimensions), unsafe_allow_html=True)
            st.caption(
                "Indicative status index derived from the Agent's categorical assessments; "
                "not a measured academic grade."
            )

    with ring_col:
        with st.container(border=True):
            st.markdown('<div class="cc-eyebrow">DISTRIBUTION / STATUS</div>', unsafe_allow_html=True)
            st.markdown("### Assessment overview")
            st.markdown(make_status_ring(dimensions), unsafe_allow_html=True)
            render_legend(dimensions)

    st.markdown("### Dimension-by-dimension review")
    st.markdown(
        '<div class="cc-section-sub">Open each dimension to inspect the evidence, issues and recommended improvements.</div>',
        unsafe_allow_html=True,
    )

    for index, dimension in enumerate(dimensions):
        if not isinstance(dimension, dict):
            st.warning(f"Dimension {index + 1} has an unexpected data format.")
            continue

        name = dimension.get("name", f"Dimension {index + 1}")
        status = dimension.get("status", "not_assessable")
        score = score_for_dimension(dimension)
        st.markdown(
            f"""
            <div class="cc-dimension-card">
              <div class="cc-dim-index">DIMENSION {index + 1:02d}</div>
              <div class="cc-dim-name">{safe_text(name)}</div>
              {status_badge(status)}
              <div style="margin-top:12px;height:3px;border-radius:5px;background:rgba(130,165,195,.13);overflow:hidden">
                <div style="height:100%;width:{score}%;background:linear-gradient(90deg,#287fc1,#63d8e4);border-radius:5px"></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_dimension_detail(dimension, index)

    st.markdown("---")
    st.markdown(
        '<div class="cc-section-head"><span class="cc-section-num">03 / ACTION</span>'
        '<span class="cc-section-title">Prioritised revision plan</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="cc-section-sub">Turn the assessment into a practical sequence of next steps.</div>',
        unsafe_allow_html=True,
    )
    render_revision_plan(report.get("revision_plan", []))

    st.markdown("---")
    st.markdown("### Reliability & verification")
    st.markdown(
        '<div class="cc-section-sub">Understand which findings were checked by code, assessed by the model, or remain unverified.</div>',
        unsafe_allow_html=True,
    )
    render_reliability(report.get("reliability_notes", {}))

    st.markdown("### Final summary")
    st.markdown(
        f'<div class="cc-panel cc-glow-panel" style="line-height:1.8;color:#d9e8f5">'
        f'{safe_text(report.get("summary", "No final summary available."))}</div>',
        unsafe_allow_html=True,
    )

    with st.expander("Technical execution logs"):
        st.json(st.session_state.get("analysis_logs", []))

    st.markdown(
        '<div class="cc-footer">COURSEWORK COMPASS · ACADEMIC INTELLIGENCE PLATFORM</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div style="margin-top:2rem;padding:1.2rem 1.4rem;border-radius:15px;
                    border:1px solid rgba(108,166,207,.16);
                    background:rgba(13,29,48,.56);text-align:center">
          <div style="color:#83d4ff;font:700 .72rem 'Space Grotesk',sans-serif;
                      letter-spacing:.16em">READY WHEN YOU ARE</div>
          <div style="color:#a7bfd4;font-size:.88rem;margin-top:7px">
            Your six-dimensional assessment will appear here after analysis.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
