"""Apple-inspired CSS design system with System / Light / Dark mode support."""

import streamlit as st

_LIGHT_VARS = """
    --apple-bg: #fbfbfd;
    --apple-surface: #ffffff;
    --apple-input: #f5f5f7;
    --apple-text: #1d1d1f;
    --apple-muted: #86868b;
    --apple-header: rgba(251, 251, 253, 0.8);
    --apple-border: rgba(0, 0, 0, 0.08);
    --apple-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
    --apple-shadow-hover: 0 8px 32px rgba(0, 0, 0, 0.09);
    --apple-sidebar: #f5f5f7;
    --apple-code-bg: #f5f5f7;
    --apple-df-filter: none;
"""

_DARK_VARS = """
    --apple-bg: #000000;
    --apple-surface: #1c1c1e;
    --apple-input: #2c2c2e;
    --apple-text: #f5f5f7;
    --apple-muted: #98989d;
    --apple-header: rgba(28, 28, 30, 0.8);
    --apple-border: rgba(255, 255, 255, 0.12);
    --apple-shadow: 0 4px 24px rgba(0, 0, 0, 0.45);
    --apple-shadow-hover: 0 8px 32px rgba(0, 0, 0, 0.65);
    --apple-sidebar: #111113;
    --apple-code-bg: #2c2c2e;
    --apple-df-filter: invert(0.91) hue-rotate(180deg);
"""


def inject_css(theme_mode: str = "System") -> None:
    """Inject global Apple-style CSS supporting System, Light, and Dark modes."""
    if theme_mode == "Dark":
        theme_css = f":root {{ {_DARK_VARS} color-scheme: dark; }}"
    elif theme_mode == "Light":
        theme_css = f":root {{ {_LIGHT_VARS} color-scheme: light; }}"
    else:
        theme_css = (
            f":root {{ {_LIGHT_VARS} color-scheme: light dark; }}\n"
            f"@media (prefers-color-scheme: dark) {{ :root {{ {_DARK_VARS} }} }}"
        )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        {theme_css}

        @keyframes appleFadeUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to   {{ opacity: 1; transform: translateY(0); }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                transition-duration: 0.01ms !important;
            }}
        }}

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"],
        h1, h2, h3, h4, p, label, button, input, textarea, select {{
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", "Inter", Arial, sans-serif !important;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }}

        html, body, [class*="css"], .stApp {{
            background-color: var(--apple-bg) !important;
            color: var(--apple-text) !important;
            font-size: 17px;
            line-height: 1.47;
            letter-spacing: -0.015em;
        }}

        h1, h2, h3, h4, p, span, label {{
            color: var(--apple-text);
        }}

        code, pre, [data-testid="stCode"], code * {{
            font-family: "SF Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
        }}
        p code, li code, label code, [data-testid="stMarkdownContainer"] code {{
            background-color: var(--apple-input) !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
            border-radius: 6px !important;
            padding: 1px 6px !important;
        }}
        [data-testid="stCode"] pre {{
            background-color: var(--apple-code-bg) !important;
            color: var(--apple-text) !important;
        }}

        /* Remove redundant top navbar / Streamlit chrome while preserving sidebar toggle */
        [data-testid="stHeader"] {{
            background: transparent !important;
            border-bottom: none !important;
            box-shadow: none !important;
            height: 0 !important;
            min-height: 0 !important;
            overflow: visible !important;
            pointer-events: none !important;
        }}
        [data-testid="stToolbar"],
        [data-testid="stToolbarActions"],
        [data-testid="stStatusWidget"],
        #MainMenu, footer, [data-testid="stDecoration"] {{ display: none !important; }}
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapseButton"],
        [data-testid="stHeader"] button {{
            pointer-events: auto !important;
            color: var(--apple-text) !important;
            background-color: transparent !important;
        }}
        [data-testid="stSidebarCollapsedControl"] svg,
        [data-testid="stExpandSidebarButton"] svg,
        [data-testid="stSidebarCollapseButton"] svg,
        [data-testid="stHeader"] button svg {{
            fill: var(--apple-text) !important;
            color: var(--apple-text) !important;
        }}

        /* Container spacing & page-load motion */
        .block-container {{
            max-width: 1080px;
            padding: 1.75rem 2rem 4.5rem !important;
            animation: appleFadeUp 600ms cubic-bezier(0.28, 0.11, 0.32, 1) forwards;
        }}

        /* Sidebar & navigation items */
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child {{
            background-color: var(--apple-sidebar) !important;
            border-right: 1px solid var(--apple-border) !important;
        }}
        [data-testid="stSidebar"] *,
        [data-testid="stSidebarNav"] a span {{
            color: var(--apple-text) !important;
        }}
        [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background-color: var(--apple-input) !important;
            border-radius: 10px !important;
        }}

        /* Pill Buttons */
        .stButton > button,
        [data-testid="stDownloadButton"] > button {{
            border-radius: 980px !important;
            padding: 0.55rem 1.35rem !important;
            font-weight: 500 !important;
            font-size: 0.95rem !important;
            transition: all 300ms cubic-bezier(0.28, 0.11, 0.32, 1) !important;
            box-shadow: none !important;
        }}
        .stButton > button[kind="primary"],
        [data-testid="stDownloadButton"] > button {{
            background-color: #0071e3 !important;
            color: #ffffff !important;
            border: 1px solid #0071e3 !important;
        }}
        .stButton > button[kind="primary"]:hover,
        [data-testid="stDownloadButton"] > button:hover {{
            background-color: #0077ed !important;
            transform: scale(1.02);
        }}
        .stButton > button[kind="secondary"] {{
            background-color: transparent !important;
            color: #0071e3 !important;
            border: 1px solid #0071e3 !important;
        }}
        .stButton > button[kind="secondary"]:hover {{
            transform: scale(1.02);
        }}

        /* Inputs, Selects, Sliders (override inner Emotion divs for crisp dark/light contrast) */
        html body #root .stApp [data-testid="stTextInputRootElement"],
        html body #root .stApp [data-testid="stTextInputRootElement"] > div,
        html body #root .stApp [data-testid="stTextAreaRootElement"],
        html body #root .stApp [data-testid="stTextAreaRootElement"] > div,
        html body #root .stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]),
        html body #root .stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) div,
        html body #root .stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]),
        html body #root .stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) div:not([data-baseweb="tag"]),
        html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]),
        html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) div,
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]),
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) div:not([data-baseweb="tag"]),
        .stApp [data-testid="stTextInput"] div[data-baseweb],
        .stApp [data-testid="stTextArea"] div[data-baseweb],
        .stApp [data-testid="stNumberInput"] div[data-baseweb],
        .stApp [data-baseweb="base-input"],
        .stApp [data-baseweb="base-input"] > div,
        .stApp [data-baseweb="textarea"],
        .stApp [data-baseweb="textarea"] > div,
        .stApp [data-baseweb="input"],
        .stApp [data-baseweb="input"] > div,
        .stApp [data-baseweb="select"],
        .stApp [data-baseweb="select"] > div,
        .stApp [data-baseweb="select"] > div > div {{
            background: var(--apple-input) !important;
            background-color: var(--apple-input) !important;
            color: var(--apple-text) !important;
            border-radius: 12px !important;
            box-shadow: none !important;
            outline: none !important;
        }}
        html body #root .stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) *,
        html body #root .stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) *:not([data-baseweb="tag"]):not([data-baseweb="tag"] *),
        html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) *,
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) *:not([data-baseweb="tag"]):not([data-baseweb="tag"] *) {{
            color: var(--apple-text) !important;
            -webkit-text-fill-color: var(--apple-text) !important;
        }}
        html body #root .stApp [data-testid="stSelectbox"] svg,
        html body #root .stApp [data-testid="stMultiSelect"] svg,
        html body .stApp.stApp.stApp [data-testid="stSelectbox"] svg,
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] svg {{
            background: transparent !important;
            background-color: transparent !important;
            fill: var(--apple-text) !important;
            color: var(--apple-text) !important;
        }}
        html body #root .stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) > div:first-child,
        html body #root .stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) > div:first-child,
        html body .stApp.stApp.stApp [data-testid="stSelectbox"] > div:not([data-testid="stWidgetLabel"]) > div:first-child,
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] > div:not([data-testid="stWidgetLabel"]) > div:first-child {{
            border: 1.5px solid var(--apple-border) !important;
            border-radius: 12px !important;
        }}
        .stApp [data-testid="InputInstructions"],
        .stApp [data-testid="InputInstructions"] * {{
            background: transparent !important;
            background-color: transparent !important;
            color: var(--apple-muted) !important;
        }}
        .stApp [data-baseweb="base-input"],
        .stApp [data-baseweb="textarea"],
        .stApp [data-baseweb="input"],
        .stApp [data-baseweb="select"] > div {{
            border: 1.5px solid var(--apple-border) !important;
            transition: border-color 200ms cubic-bezier(0.28, 0.11, 0.32, 1), background-color 200ms ease !important;
        }}
        .stApp [data-baseweb="base-input"]:focus-within,
        .stApp [data-baseweb="textarea"]:focus-within,
        .stApp [data-baseweb="input"]:focus-within,
        .stApp [data-baseweb="select"] > div:focus-within {{
            background-color: var(--apple-input) !important;
            border: 1.5px solid #0071e3 !important;
            box-shadow: 0 0 0 3px rgba(0, 113, 227, 0.22) !important;
            outline: none !important;
        }}
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stTextArea"] textarea,
        .stApp [data-testid="stNumberInput"] input,
        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] input {{
            background-color: transparent !important;
            color: var(--apple-text) !important;
            -webkit-text-fill-color: var(--apple-text) !important;
            caret-color: var(--apple-text) !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }}
        .stApp [data-testid="stTextInput"] input::placeholder,
        .stApp [data-testid="stTextArea"] textarea::placeholder {{
            color: var(--apple-muted) !important;
            -webkit-text-fill-color: var(--apple-muted) !important;
            opacity: 1 !important;
        }}
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="menu"],
        [role="listbox"],
        [role="listbox"] ul {{
            background-color: var(--apple-surface) !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
        }}
        [role="option"] {{
            background-color: transparent !important;
            color: var(--apple-text) !important;
        }}
        [role="option"]:hover,
        [role="option"][aria-selected="true"] {{
            background-color: var(--apple-input) !important;
        }}
        html body #root .stApp [data-testid="stMultiSelect"] [data-baseweb="tag"],
        html body .stApp.stApp.stApp [data-testid="stMultiSelect"] [data-baseweb="tag"],
        .stApp [data-baseweb="tag"] {{
            background: #0071e3 !important;
            background-color: #0071e3 !important;
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
        }}
        html body #root .stApp [data-baseweb="tag"] span,
        html body #root .stApp [data-baseweb="tag"] svg,
        html body .stApp.stApp.stApp [data-baseweb="tag"] span,
        html body .stApp.stApp.stApp [data-baseweb="tag"] svg,
        .stApp [data-baseweb="tag"] span,
        .stApp [data-baseweb="tag"] svg {{
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            fill: #ffffff !important;
        }}
        [data-testid="stSidebar"] svg,
        [data-baseweb="select"] svg,
        [data-testid="stFileUploader"] svg,
        [data-testid="stExpander"] summary svg {{
            fill: var(--apple-text) !important;
            color: var(--apple-text) !important;
        }}
        [data-testid="stSpinner"],
        [data-testid="stSpinner"] > div,
        [data-testid="stSpinner"] * {{
            background: transparent !important;
            background-color: transparent !important;
            color: var(--apple-text) !important;
        }}
        [data-testid="stSpinner"] i,
        [data-testid="stSpinner"] svg {{
            border-top-color: #0071e3 !important;
            color: #0071e3 !important;
        }}
        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus,
        [data-testid="stNumberInput"] input:focus {{
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }}
        [data-testid="stSlider"] [role="slider"] {{
            background-color: #0071e3 !important;
        }}
        [data-testid="stPlotlyChart"],
        [data-testid="stPlotlyChart"] > div,
        .js-plotly-plot .plotly .main-svg {{
            background: transparent !important;
            background-color: transparent !important;
        }}

        /* Apple Segmented Control Tabs (version-sensitive BaseWeb selectors) */
        div[data-baseweb="tab-list"] {{
            background-color: var(--apple-input) !important;
            border-radius: 980px !important;
            padding: 4px !important;
            gap: 4px !important;
            border-bottom: none !important;
            width: fit-content !important;
            margin: 0 auto 2rem auto !important;
        }}
        button[data-baseweb="tab"] {{
            border-radius: 980px !important;
            padding: 0.4rem 1.25rem !important;
            color: var(--apple-muted) !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            background: transparent !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            background-color: var(--apple-surface) !important;
            color: var(--apple-text) !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12) !important;
        }}
        div[data-baseweb="tab-highlight"] {{ display: none !important; }}

        /* Metrics */
        [data-testid="stMetric"] {{
            background-color: var(--apple-surface);
            border: 1px solid var(--apple-border);
            border-radius: 20px;
            padding: 1.5rem 1.75rem;
            box-shadow: var(--apple-shadow);
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }}
        [data-testid="stMetric"]:hover {{
            transform: translateY(-2px);
            box-shadow: var(--apple-shadow-hover);
        }}
        [data-testid="stMetricLabel"] {{ color: var(--apple-muted) !important; font-size: 0.85rem !important; }}
        [data-testid="stMetricValue"] {{ color: var(--apple-text) !important; font-size: 2.5rem !important; font-weight: 700 !important; letter-spacing: -0.02em; }}

        /* Consistent breathing room between horizontal card/column rows */
        [data-testid="stHorizontalBlock"] {{
            margin-bottom: 2.25rem !important;
            gap: 1.25rem !important;
            align-items: stretch !important;
        }}
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div,
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] [data-testid="stMarkdownContainer"] {{
            height: 100% !important;
        }}

        /* Cards / Bordered Containers (version-sensitive: stVerticalBlockBorderWrapper) */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: var(--apple-surface);
            border: 1px solid var(--apple-border) !important;
            border-radius: 20px !important;
            padding: 2rem !important;
            box-shadow: var(--apple-shadow) !important;
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            transform: translateY(-2px);
            box-shadow: var(--apple-shadow-hover) !important;
        }}

        /* Expanders, Dataframes, Alerts, File Uploader */
        [data-testid="stExpander"],
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary {{
            background-color: var(--apple-surface) !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
            border-radius: 20px !important;
            box-shadow: var(--apple-shadow);
        }}
        [data-testid="stDataFrame"] {{
            background-color: var(--apple-surface) !important;
            border: 1px solid var(--apple-border) !important;
            border-radius: 16px !important;
            overflow: hidden;
            box-shadow: var(--apple-shadow);
        }}
        [data-testid="stDataFrame"] > div {{
            filter: var(--apple-df-filter) !important;
        }}
        [data-testid="stToastContainer"] [data-testid="stToast"],
        [data-testid="stToast"] {{
            background-color: var(--apple-surface) !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
            border-radius: 16px !important;
            box-shadow: var(--apple-shadow-hover) !important;
        }}
        [data-testid="stToast"] * {{
            color: var(--apple-text) !important;
        }}
        [data-testid="stToast"] button svg {{
            fill: var(--apple-muted) !important;
            color: var(--apple-muted) !important;
        }}
        [data-testid="stSkeleton"] {{
            background-color: var(--apple-input) !important;
        }}
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {{
            background-color: var(--apple-input) !important;
            color: var(--apple-text) !important;
            border: 1px dashed var(--apple-border) !important;
            border-radius: 16px !important;
        }}
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] div,
        [data-testid="stFileUploaderFile"],
        [data-testid="stFileUploaderFile"] * {{
            color: var(--apple-text) !important;
        }}
        [data-testid="stFileUploader"] button,
        [data-testid="stFileUploaderDropzone"] button {{
            background-color: #0071e3 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 980px !important;
            padding: 0.4rem 1.1rem !important;
            font-weight: 500 !important;
        }}
        [data-testid="stFileUploader"] button *,
        [data-testid="stFileUploaderDropzone"] button svg {{
            color: #ffffff !important;
            fill: #ffffff !important;
        }}
        [data-testid="stAlert"] {{
            background-color: var(--apple-surface) !important;
            color: var(--apple-text) !important;
            border: 1px solid var(--apple-border) !important;
            border-radius: 16px !important;
        }}
        [data-testid="stAlert"] * {{
            color: var(--apple-text) !important;
        }}

        /* Apple Custom HTML Component Classes */
        .apple-hero {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            width: 100%;
            padding: 3.5rem 1rem 3rem;
        }}
        .apple-hero-eyebrow {{
            font-size: 0.95rem;
            font-weight: 600;
            color: #0071e3;
            margin-bottom: 0.5rem;
            text-align: center;
        }}
        .apple-hero-title {{
            font-family: "SF Pro Display", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif !important;
            font-size: clamp(2.75rem, 5vw, 4.25rem);
            font-weight: 600;
            letter-spacing: -0.028em;
            line-height: 1.06;
            color: var(--apple-text);
            margin: 0 0 0.75rem 0;
            text-align: center;
        }}
        .apple-hero-lead {{
            font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif !important;
            font-size: 1.35rem;
            font-weight: 400;
            letter-spacing: -0.015em;
            color: var(--apple-muted);
            max-width: 680px;
            margin: 0 auto;
            text-align: center !important;
        }}
        .apple-section {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            width: 100%;
            margin: 4rem auto 2rem;
        }}
        .apple-section-title {{
            font-size: clamp(1.85rem, 3.2vw, 2.75rem);
            font-weight: 600;
            letter-spacing: -0.02em;
            color: var(--apple-text);
            margin: 0 0 0.5rem 0;
            text-align: center;
        }}
        .apple-section-sub {{
            font-size: 1.1rem;
            color: var(--apple-muted);
            margin: 0 auto;
            text-align: center !important;
        }}
        .apple-card {{
            background: var(--apple-surface);
            border: 1px solid var(--apple-border);
            border-radius: 20px;
            padding: 0.75rem 1.25rem;
            min-height: 150px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: var(--apple-shadow);
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }}
        .apple-card:hover {{
            transform: translateY(-2px);
            box-shadow: var(--apple-shadow-hover);
        }}
        .apple-stat-label {{
            font-size: 0.85rem;
            font-weight: 500;
            color: var(--apple-muted);
            margin-bottom: 0.4rem;
        }}
        .apple-stat-value {{
            font-size: clamp(1.5rem, 2.1vw, 2.0rem);
            font-weight: 700;
            letter-spacing: -0.03em;
            color: var(--apple-text);
            line-height: 1.15;
            word-break: normal;
            overflow-wrap: break-word;
        }}
        .apple-stat-value-compact {{
            font-size: clamp(1.05rem, 1.35vw, 1.25rem);
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--apple-text);
            line-height: 1.25;
            word-break: normal;
            overflow-wrap: break-word;
        }}
        .apple-stat-sub {{
            font-size: 0.85rem;
            color: #0071e3;
            margin-top: 0.6rem;
            font-weight: 500;
        }}
        .apple-dark-section {{
            background: #1d1d1f;
            color: #f5f5f7;
            border: 1px solid var(--apple-border);
            border-radius: 24px;
            padding: 3.5rem 2.5rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            margin: 4rem 0;
        }}
        .apple-dark-section h2 {{
            color: #f5f5f7 !important;
            font-size: 2.25rem;
            font-weight: 600;
            letter-spacing: -0.02em;
            margin-bottom: 0.75rem;
            text-align: center !important;
        }}
        .apple-dark-section p {{
            color: #a1a1a6;
            font-size: 1.1rem;
            max-width: 640px;
            margin: 0 auto;
            text-align: center !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
