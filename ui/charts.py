"""Apple-style Plotly template and chart rendering helper."""

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

APPLE_PALETTE = ["#0071e3", "#34c759", "#ff9f0a", "#ff375f", "#af52de", "#5ac8fa"]

APPLE_SENTIMENT_COLORS = {
    "Positive": "#34c759",
    "Mixed / Neutral": "#ff9f0a",
    "Negative": "#ff375f",
}

apple_template = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family='-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", sans-serif',
            color="#86868b",
            size=13,
        ),
        colorway=APPLE_PALETTE,
        bargap=0.35,
        margin=dict(l=0, r=0, t=36, b=0),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showline=False,
            tickfont=dict(color="#86868b", size=12),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(0,0,0,0.05)",
            zeroline=False,
            showline=False,
            tickfont=dict(color="#86868b", size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="rgba(0,0,0,0.08)",
            font=dict(color="#1d1d1f", size=13),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#86868b", size=12),
        ),
    )
)

pio.templates["apple"] = apple_template
pio.templates.default = "apple"


def render_chart(fig, title: str = "", caption: str = "") -> None:
    """Render a Plotly figure inside a soft white rounded card with no modebar."""
    fig.update_layout(template="apple")
    with st.container(border=True):
        if title:
            st.markdown(f"**{title}**")
        if caption:
            st.caption(caption)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
