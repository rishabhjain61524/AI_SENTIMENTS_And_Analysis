"""Apple-inspired light, airy, typographic CSS design system."""

import streamlit as st


def inject_css() -> None:
    """Inject global Apple-style CSS once at the top of each page."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        @keyframes appleFadeUp {
            from { opacity: 0; transform: translateY(20px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                transition-duration: 0.01ms !important;
            }
        }

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"],
        h1, h2, h3, h4, p, label, button, input, textarea, select {
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", "Inter", Arial, sans-serif !important;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }

        html, body, [class*="css"], .stApp {
            background-color: #fbfbfd;
            color: #1d1d1f;
            font-size: 17px;
            line-height: 1.47;
            letter-spacing: -0.015em;
        }

        code, pre, [data-testid="stCode"], code * {
            font-family: "SF Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
        }

        /* Sticky frosted-glass top bar (version-sensitive: data-testid="stHeader") */
        [data-testid="stHeader"] {
            background: rgba(251, 251, 253, 0.8) !important;
            backdrop-filter: saturate(180%) blur(20px) !important;
            -webkit-backdrop-filter: saturate(180%) blur(20px) !important;
            border-bottom: 1px solid rgba(0, 0, 0, 0.08) !important;
            height: 48px !important;
        }
        #MainMenu, footer, [data-testid="stDecoration"] { display: none !important; }

        /* Container spacing & page-load motion */
        .block-container {
            max-width: 1080px;
            padding: 3.5rem 2rem 5rem;
            animation: appleFadeUp 600ms cubic-bezier(0.28, 0.11, 0.32, 1) forwards;
        }

        /* Sidebar (#f5f5f7, no hard border) */
        [data-testid="stSidebar"] {
            background-color: #f5f5f7 !important;
            border-right: none !important;
        }

        /* Pill Buttons */
        .stButton > button,
        [data-testid="stDownloadButton"] > button {
            border-radius: 980px !important;
            padding: 0.55rem 1.35rem !important;
            font-weight: 500 !important;
            font-size: 0.95rem !important;
            transition: all 300ms cubic-bezier(0.28, 0.11, 0.32, 1) !important;
            box-shadow: none !important;
        }
        .stButton > button[kind="primary"],
        [data-testid="stDownloadButton"] > button {
            background-color: #0071e3 !important;
            color: #ffffff !important;
            border: 1px solid #0071e3 !important;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stDownloadButton"] > button:hover {
            background-color: #0077ed !important;
            transform: scale(1.02);
        }
        .stButton > button[kind="secondary"] {
            background-color: transparent !important;
            color: #0071e3 !important;
            border: 1px solid #0071e3 !important;
        }
        .stButton > button[kind="secondary"]:hover {
            transform: scale(1.02);
        }

        /* Inputs, Selects, Sliders (single clean focus ring, no black inner/outer borders) */
        [data-baseweb="base-input"],
        [data-baseweb="textarea"],
        [data-baseweb="input"],
        [data-baseweb="select"] > div {
            background-color: #f5f5f7 !important;
            color: #1d1d1f !important;
            border: 1.5px solid transparent !important;
            border-radius: 12px !important;
            box-shadow: none !important;
            outline: none !important;
            transition: border-color 200ms cubic-bezier(0.28, 0.11, 0.32, 1), background-color 200ms ease !important;
        }
        [data-baseweb="base-input"]:focus-within,
        [data-baseweb="textarea"]:focus-within,
        [data-baseweb="input"]:focus-within,
        [data-baseweb="select"] > div:focus-within {
            background-color: #ffffff !important;
            border: 1.5px solid #0071e3 !important;
            box-shadow: 0 0 0 3px rgba(0, 113, 227, 0.14) !important;
            outline: none !important;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input {
            background-color: transparent !important;
            color: #1d1d1f !important;
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }
        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus,
        [data-testid="stNumberInput"] input:focus {
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }
        [data-testid="stSlider"] [role="slider"] {
            background-color: #0071e3 !important;
        }

        /* Apple Segmented Control Tabs (version-sensitive BaseWeb selectors) */
        div[data-baseweb="tab-list"] {
            background-color: #f5f5f7 !important;
            border-radius: 980px !important;
            padding: 4px !important;
            gap: 4px !important;
            border-bottom: none !important;
            width: fit-content !important;
            margin: 0 auto 2rem auto !important;
        }
        button[data-baseweb="tab"] {
            border-radius: 980px !important;
            padding: 0.4rem 1.25rem !important;
            color: #86868b !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            background: transparent !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background-color: #ffffff !important;
            color: #1d1d1f !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
        }
        div[data-baseweb="tab-highlight"] { display: none !important; }

        /* Metrics */
        [data-testid="stMetric"] {
            background-color: #ffffff;
            border: none;
            border-radius: 20px;
            padding: 1.5rem 1.75rem;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.09);
        }
        [data-testid="stMetricLabel"] { color: #86868b !important; font-size: 0.85rem !important; }
        [data-testid="stMetricValue"] { color: #1d1d1f !important; font-size: 2.5rem !important; font-weight: 700 !important; letter-spacing: -0.02em; }

        /* Consistent breathing room between horizontal card/column rows */
        [data-testid="stHorizontalBlock"] {
            margin-bottom: 2.25rem !important;
            gap: 1.25rem !important;
            align-items: stretch !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div,
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] [data-testid="stMarkdownContainer"] {
            height: 100% !important;
        }

        /* Cards / Bordered Containers (version-sensitive: stVerticalBlockBorderWrapper) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #ffffff;
            border: none !important;
            border-radius: 20px !important;
            padding: 2rem !important;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06) !important;
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.09) !important;
        }

        /* Expanders, Dataframes, Alerts, File Uploader */
        [data-testid="stExpander"] {
            background-color: #ffffff;
            border: none !important;
            border-radius: 20px !important;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
        }
        [data-testid="stDataFrame"] {
            border-radius: 16px !important;
            overflow: hidden;
            box-shadow: 0 2px 16px rgba(0, 0, 0, 0.04);
        }
        [data-testid="stFileUploader"] section {
            background-color: #f5f5f7 !important;
            border: 1px dashed rgba(0, 0, 0, 0.15) !important;
            border-radius: 16px !important;
        }
        [data-testid="stAlert"] {
            border-radius: 16px !important;
            border: none !important;
        }

        /* Apple Custom HTML Component Classes */
        .apple-hero {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            width: 100%;
            padding: 3.5rem 1rem 3rem;
        }
        .apple-hero-eyebrow {
            font-size: 0.95rem;
            font-weight: 600;
            color: #0071e3;
            margin-bottom: 0.5rem;
            text-align: center;
        }
        .apple-hero-title {
            font-family: "SF Pro Display", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif !important;
            font-size: clamp(2.75rem, 5vw, 4.25rem);
            font-weight: 600;
            letter-spacing: -0.028em;
            line-height: 1.06;
            color: #1d1d1f;
            margin: 0 0 0.75rem 0;
            text-align: center;
        }
        .apple-hero-lead {
            font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif !important;
            font-size: 1.35rem;
            font-weight: 400;
            letter-spacing: -0.015em;
            color: #1d1d1f;
            opacity: 0.78;
            max-width: 680px;
            margin: 0 auto;
            text-align: center !important;
        }
        .apple-section {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            width: 100%;
            margin: 4rem auto 2rem;
        }
        .apple-section-title {
            font-size: clamp(1.85rem, 3.2vw, 2.75rem);
            font-weight: 600;
            letter-spacing: -0.02em;
            color: #1d1d1f;
            margin: 0 0 0.5rem 0;
            text-align: center;
        }
        .apple-section-sub {
            font-size: 1.1rem;
            color: #86868b;
            margin: 0 auto;
            text-align: center !important;
        }
        .apple-card {
            background: #ffffff;
            border-radius: 20px;
            padding: 0.75rem 1.25rem;
            min-height: 150px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
            transition: transform 350ms cubic-bezier(0.28, 0.11, 0.32, 1), box-shadow 350ms ease;
        }
        .apple-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.09);
        }
        .apple-stat-label {
            font-size: 0.85rem;
            font-weight: 500;
            color: #86868b;
            margin-bottom: 0.4rem;
        }
        .apple-stat-value {
            font-size: clamp(1.5rem, 2.1vw, 2.0rem);
            font-weight: 700;
            letter-spacing: -0.03em;
            color: #1d1d1f;
            line-height: 1.15;
            word-break: normal;
            overflow-wrap: break-word;
        }
        .apple-stat-value-compact {
            font-size: clamp(1.05rem, 1.35vw, 1.25rem);
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #1d1d1f;
            line-height: 1.25;
            word-break: normal;
            overflow-wrap: break-word;
        }
        .apple-stat-sub {
            font-size: 0.85rem;
            color: #0071e3;
            margin-top: 0.6rem;
            font-weight: 500;
        }
        .apple-dark-section {
            background: #1d1d1f;
            color: #f5f5f7;
            border-radius: 24px;
            padding: 3.5rem 2.5rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            margin: 4rem 0;
        }
        .apple-dark-section h2 {
            color: #f5f5f7 !important;
            font-size: 2.25rem;
            font-weight: 600;
            letter-spacing: -0.02em;
            margin-bottom: 0.75rem;
            text-align: center !important;
        }
        .apple-dark-section p {
            color: #a1a1a6;
            font-size: 1.1rem;
            max-width: 640px;
            margin: 0 auto;
            text-align: center !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
