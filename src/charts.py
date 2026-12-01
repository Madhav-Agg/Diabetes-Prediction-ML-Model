"""Consistent Plotly styling. Charts consume pre-aggregated data only."""

from __future__ import annotations

import plotly.graph_objects as go

INK = "#172B4D"
INK2 = "#4A5D73"
LINE = "#E3EAF2"
ACCENT = "#246BCE"
TEAL = "#0E8A7C"
DANGER = "#C13B3B"
WARN = "#B56F10"
MUTED = "#8AA0B8"
PALETTE = [ACCENT, TEAL, WARN, DANGER, "#5B4B8A", MUTED]


def apply_layout(fig: go.Figure, title: str | None = None, height: int = 360) -> go.Figure:
    fig.update_layout(
        title=dict(text=title or "", font=dict(size=15, color=INK, family="Source Sans 3"), x=0, xanchor="left"),
        font=dict(color=INK, family="Source Sans 3", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=48, r=16, t=48 if title else 24, b=48),
        legend=dict(orientation="h", yanchor="bottom" , y=1.02, x=0, font=dict(color=INK)),
        hoverlabel=dict(bgcolor="#FFFFFF", font_color=INK, bordercolor=LINE),
    )
    fig.update_xaxes(showgrid=True, gridcolor=LINE, linecolor=LINE, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK))
    fig.update_yaxes(showgrid=True, gridcolor=LINE, linecolor=LINE, zeroline=False, tickfont=dict(color=INK2), title_font=dict(color=INK))
    return fig


def bar(x, y, title, y_title="", highlight=None, text=None) -> go.Figure:
    colors = [ACCENT if (highlight is None or item == highlight) else MUTED for item in x]
    fig = go.Figure(
        go.Bar(
            x=list(x),
            y=list(y),
            marker_color=colors,
            text=text,
            textposition="outside",
            textfont=dict(color=INK),
            hovertemplate="%{x}<br>%{y}<extra></extra>",
        )
    )
    fig.update_yaxes(title_text=y_title)
    return apply_layout(fig, title)


def grouped_bars(categories, series: dict[str, list], title, y_title="") -> go.Figure:
    fig = go.Figure()
    for i, (name, values) in enumerate(series.items()):
        fig.add_trace(
            go.Bar(
                name=name,
                x=list(categories),
                y=list(values),
                marker_color=PALETTE[i % len(PALETTE)],
                hovertemplate=f"{name}: %{{y:.2f}}<extra></extra>",
            )
        )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text=y_title)
    return apply_layout(fig, title, height=400)


def heatmap(z, x, y, title, zmid=None, colorscale="Blues", text=None) -> go.Figure:
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=x,
            y=y,
            colorscale=colorscale,
            zmid=zmid,
            text=text if text is not None else z,
            texttemplate="%{text}",
            textfont=dict(color=INK, size=12),
            hovertemplate="%{y} / %{x}: %{z}<extra></extra>",
            colorbar=dict(title=dict(text="", font=dict(color=INK)), tickfont=dict(color=INK2)),
        )
    )
    return apply_layout(fig, title, height=420)


def line_xy(x, y, title, x_title, y_title, name, color=ACCENT) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=list(x),
            y=list(y),
            mode="lines",
            name=name,
            line=dict(color=color, width=2.5),
            hovertemplate="%{x:.3f}, %{y:.3f}<extra></extra>",
        )
    )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    return apply_layout(fig, title)


def overlay_lines(series: list[dict], title, x_title, y_title, diagonal=False) -> go.Figure:
    fig = go.Figure()
    for i, item in enumerate(series):
        fig.add_trace(
            go.Scatter(
                x=item["x"],
                y=item["y"],
                mode="lines",
                name=item["name"],
                line=dict(color=PALETTE[i % len(PALETTE)], width=2),
                hovertemplate="%{x:.3f}, %{y:.3f}<extra></extra>",
            )
        )
    if diagonal:
        fig.add_trace(
            go.Scatter(
                x=[0, 1],
                y=[0, 1],
                mode="lines",
                name="Chance",
                line=dict(color=MUTED, width=1, dash="dash"),
                hoverinfo="skip",
            )
        )
    fig.update_xaxes(title_text=x_title, range=[-0.02, 1.02])
    fig.update_yaxes(title_text=y_title, range=[-0.02, 1.02])
    return apply_layout(fig, title, height=400)


def donut(labels, values, title) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=list(labels),
            values=list(values),
            hole=0.58,
            marker=dict(colors=[TEAL, DANGER], line=dict(color="#F4F7FB", width=2)),
            textfont=dict(color=INK),
            hovertemplate="%{label}: %{value:,}<br>%{percent}<extra></extra>",
        )
    )
    return apply_layout(fig, title, height=320)


def histogram_from_bins(centers, counts_a, counts_b, name_a, name_b, title, x_title) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(x=centers, y=counts_a, name=name_a, marker_color=TEAL, opacity=0.75, hovertemplate="%{x}: %{y}<extra></extra>")
    )
    fig.add_trace(
        go.Bar(x=centers, y=counts_b, name=name_b, marker_color=DANGER, opacity=0.7, hovertemplate="%{x}: %{y}<extra></extra>")
    )
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text="Count")
    return apply_layout(fig, title)


def hbar(labels, values, title, x_title) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=list(values),
            y=list(labels),
            orientation="h",
            marker_color=ACCENT,
            text=[f"{v:.1f}%" for v in values],
            textposition="outside",
            textfont=dict(color=INK),
            hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
        )
    )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(categoryorder="total ascending")
    return apply_layout(fig, title, height=400)


def gauge(value, title, vmin=0, vmax=100, steps=None) -> go.Figure:
    steps = steps or [
        {"range": [0, 30], "color": "#E6F5EE"},
        {"range": [30, 70], "color": "#FBF0DC"},
        {"range": [70, 100], "color": "#FBEAEA"},
    ]
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"font": {"color": INK, "size": 36}, "suffix": ""},
            title={"text": title, "font": {"color": INK, "size": 14}},
            gauge={
                "axis": {"range": [vmin, vmax], "tickcolor": INK2, "tickfont": {"color": INK2}},
                "bar": {"color": ACCENT},
                "bgcolor": "#FFFFFF",
                "bordercolor": LINE,
                "steps": steps,
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=INK, family="Source Sans 3"),
        height=280,
        margin=dict(l=24, r=24, t=40, b=16),
    )
    return fig
