"""Apple-style HTML component helpers rendered via st.markdown."""

import streamlit as st


def hero(title: str, lead: str, eyebrow: str = "") -> None:
    eyebrow_html = f'<div class="apple-hero-eyebrow">{eyebrow}</div>' if eyebrow else ""
    st.markdown(
        f"""
        <div class="apple-hero">
            {eyebrow_html}
            <h1 class="apple-hero-title">{title}</h1>
            <p class="apple-hero-lead">{lead}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = "") -> None:
    sub_html = f'<p class="apple-section-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="apple-section">
            <h2 class="apple-section-title">{title}</h2>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def feature_card(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="apple-card">
            <h3 style="margin:0 0 0.5rem 0;font-size:1.25rem;font-weight:600;color:#1d1d1f;">{title}</h3>
            <p style="margin:0;color:#86868b;font-size:0.98rem;">{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def dark_section(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="apple-dark-section">
            <h2>{title}</h2>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def stat(label: str, value: str, sublabel: str = "") -> None:
    sub_html = f'<div class="apple-stat-sub">{sublabel}</div>' if sublabel else ""
    val_cls = "apple-stat-value-compact" if len(str(value)) > 11 else "apple-stat-value"
    st.markdown(
        f"""
        <div class="apple-card">
            <div>
                <div class="apple-stat-label">{label}</div>
                <div class="{val_cls}">{value}</div>
            </div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
