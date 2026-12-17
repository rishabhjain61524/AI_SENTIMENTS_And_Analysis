"""Apple-style Plotly template and chart rendering helper."""

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

APPLE_PALETTE = ["#0071e3", "#30d158", "#ff9f0a", "#ff453a", "#bf5af2", "#64d2ff"]

APPLE_SENTIMENT_COLORS = {
    "Positive": "#30d158",
    "Mixed / Neutral": "#ff9f0a",
    "Negative": "#ff453a",
}

apple_template = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family='-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", sans-serif',
            color="#98989d",
            size=13,
        ),
        colorway=APPLE_PALETTE,
        bargap=0.35,
        margin=dict(l=0, r=0, t=36, b=0),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showline=False,
            tickfont=dict(color="#98989d", size=12),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(142,142,147,0.16)",
            zeroline=False,
            showline=False,
            tickfont=dict(color="#98989d", size=12),
        ),
        hoverlabel=dict(
            bgcolor="#1c1c1e",
            bordercolor="rgba(255,255,255,0.14)",
            font=dict(color="#f5f5f7", size=13),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#98989d", size=12),
        ),
    )
)

pio.templates["apple"] = apple_template
pio.templates.default = "apple"


def render_chart(fig, title: str = "", caption: str = "") -> None:
    """Render a Plotly figure inside a soft rounded card with transparent canvas and no modebar."""
    mode = st.session_state.get("theme_mode", "System")
    fig.update_layout(
        template="apple",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    if mode == "Light":
        fig.update_layout(
            hoverlabel=dict(bgcolor="#ffffff", bordercolor="rgba(0,0,0,0.08)", font=dict(color="#1d1d1f", size=13)),
            yaxis=dict(gridcolor="rgba(0,0,0,0.06)"),
        )
        if fig.layout.annotations:
            for ann in fig.layout.annotations:
                ann.font.color = "#1d1d1f"
    else:
        # Neutral/light legible center text for Dark and System-Dark
        if fig.layout.annotations:
            for ann in fig.layout.annotations:
                ann.font.color = "#0071e3" if mode == "System" else "#f5f5f7"

    with st.container(border=True):
        if title:
            st.markdown(f"**{title}**")
        if caption:
            st.caption(caption)
        # theme=None disables Streamlit's white theme override so paper_bgcolor stays transparent
        st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False})
