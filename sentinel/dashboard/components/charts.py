"""
SENTINEL — Modular Plotly Charting Component.
Provides transparent-canvas, enterprise-styled Plotly data visualizations
with subtle gridlines and WCAG AAA compliant semantic colors.
"""

from typing import List, Dict, Any, Optional
import numpy as np
import plotly.graph_objects as go
import plotly.express as px


CHART_FONT = dict(family="Inter, -apple-system, sans-serif", color="#0f172a", size=12)
MONO_FONT = dict(family="JetBrains Mono, monospace", color="#0f172a", size=11)
GRID_COLOR = "rgba(226, 232, 240, 0.85)"


def create_occupancy_chart(
    zone_names: List[str],
    headcounts: List[int],
    capacities: List[int],
    height: int = 280,
) -> go.Figure:
    """Create Occupancy vs. Safe Capacity combo bar & target line chart."""
    colors = []
    for count, cap in zip(headcounts, capacities):
        ratio = count / max(cap, 1)
        if ratio >= 1.0:
            colors.append("#ef4444")
        elif ratio >= 0.70:
            colors.append("#f59e0b")
        else:
            colors.append("#10b981")

    fig = go.Figure()

    # Headcount Bar Trace
    fig.add_trace(
        go.Bar(
            x=zone_names,
            y=headcounts,
            name="Current Headcount",
            marker=dict(color=colors, cornerradius=6),
            width=0.45,
        )
    )

    # Safe Capacity Target Line Trace
    fig.add_trace(
        go.Scatter(
            x=zone_names,
            y=capacities,
            name="Safe Capacity Limit",
            mode="lines+markers",
            line=dict(color="#0f172a", width=2, dash="dash"),
            marker=dict(size=7, color="#0f172a"),
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=CHART_FONT,
        height=height,
        margin=dict(l=20, r=20, t=30, b=30),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.7)",
            bordercolor="rgba(226, 232, 240, 0.8)",
            borderwidth=1,
            font=dict(size=11),
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
            title=dict(text="Persons", font=dict(size=11)),
        ),
    )
    return fig


def create_risk_decomposition_chart(
    factors: Dict[str, float],
    height: int = 240,
) -> go.Figure:
    """Create 5-Factor Risk Decomposition horizontal bar chart."""
    labels = list(factors.keys())
    scores = list(factors.values())

    # Map semantic colors across factors
    color_map = ["#059669", "#10b981", "#f59e0b", "#ef4444", "#0284c7"]
    bar_colors = [color_map[i % len(color_map)] for i in range(len(labels))]

    fig = go.Figure(
        go.Bar(
            x=scores,
            y=labels,
            orientation="h",
            marker=dict(color=bar_colors, cornerradius=6),
            text=[f"{s:.1f}" for s in scores],
            textposition="auto",
            textfont=MONO_FONT,
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=CHART_FONT,
        height=height,
        margin=dict(l=10, r=20, t=20, b=20),
        xaxis=dict(
            range=[0, max(max(scores, default=25) * 1.25, 30)],
            gridcolor=GRID_COLOR,
            tickfont=dict(size=10, color="#64748b"),
            title=dict(text="Weighted Score Points", font=dict(size=11)),
        ),
        yaxis=dict(
            showgrid=False,
            autorange="reversed",
            tickfont=dict(size=11, color="#0f172a"),
        ),
        showlegend=False,
    )
    return fig


def create_flow_trend_chart(
    timestamps: List[str],
    ingress_rates: List[float],
    egress_rates: List[float],
    height: int = 260,
) -> go.Figure:
    """Create Ingress vs. Egress Flow Trend line chart."""
    fig = go.Figure()

    # Ingress Line Trace
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=ingress_rates,
            name="Ingress Rate (p/min)",
            mode="lines",
            line=dict(color="#059669", width=2.4),
            fill="tozeroy",
            fillcolor="rgba(5, 150, 105, 0.10)",
        )
    )

    # Egress Line Trace
    fig.add_trace(
        go.Scatter(
            x=timestamps,
            y=egress_rates,
            name="Egress Rate (p/min)",
            mode="lines",
            line=dict(color="#0284c7", width=2.4),
            fill="tozeroy",
            fillcolor="rgba(2, 132, 199, 0.08)",
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=CHART_FONT,
        height=height,
        margin=dict(l=20, r=20, t=30, b=30),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.7)",
            bordercolor="rgba(226, 232, 240, 0.8)",
            font=dict(size=11),
        ),
        xaxis=dict(
            gridcolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
            title=dict(text="Persons / Min", font=dict(size=11)),
        ),
    )
    return fig


def create_risk_distribution_donut(
    safe_pct: int = 54,
    warn_pct: int = 31,
    crit_pct: int = 15,
    height: int = 200,
) -> go.Figure:
    """Create Spatial Risk Distribution Doughnut chart."""
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Safe Flow", "Elevated", "Critical Surge"],
                values=[safe_pct, warn_pct, crit_pct],
                hole=0.72,
                marker=dict(colors=["#10b981", "#f59e0b", "#ef4444"], line=dict(color="#ffffff", width=2)),
                textinfo="none",
                hoverinfo="label+percent",
            )
        ]
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False,
    )
    return fig


def create_density_heatmap_chart(
    density_grid: Optional[np.ndarray] = None,
    width_m: float = 30.0,
    height_m: float = 20.0,
    height: int = 340,
) -> go.Figure:
    """Create continuous 2D Ground-Plane Metric Density Heatmap (p/m²)."""
    if density_grid is None or not isinstance(density_grid, np.ndarray) or density_grid.size == 0:
        ny, nx = 25, 35
        x = np.linspace(0, width_m, nx)
        y = np.linspace(0, height_m, ny)
        xx, yy = np.meshgrid(x, y)
        d1 = 3.6 * np.exp(-(((xx - 18) ** 2) / 18.0 + ((yy - 10) ** 2) / 10.0))
        d2 = 2.2 * np.exp(-(((xx - 8) ** 2) / 25.0 + ((yy - 6) ** 2) / 15.0))
        grid = np.clip(d1 + d2 + 0.35, 0.0, 6.0)
    else:
        grid = density_grid
        ny, nx = grid.shape
        x = np.linspace(0, width_m, nx)
        y = np.linspace(0, height_m, ny)

    fig = go.Figure(
        data=go.Heatmap(
            z=grid,
            x=x,
            y=y,
            colorscale=[
                [0.0, "#E8F5E9"],
                [0.3, "#A5D6A7"],
                [0.5, "#FFF176"],
                [0.7, "#FFB74D"],
                [0.85, "#FF7043"],
                [1.0, "#D32F2F"],
            ],
            colorbar=dict(
                title=dict(text="p/m²", font=CHART_FONT),
                tickfont=MONO_FONT,
                len=0.9,
            ),
            zmin=0.0,
            zmax=max(5.5, float(np.max(grid))),
            hoverongaps=False,
            hovertemplate="X: %{x:.1f} m<br>Y: %{y:.1f} m<br><b>Density: %{z:.2f} p/m²</b><extra></extra>",
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=CHART_FONT,
        height=height,
        margin=dict(l=30, r=30, t=30, b=30),
        xaxis=dict(
            title=dict(text="Ground-Plane X (meters)", font=dict(size=11)),
            gridcolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
        ),
        yaxis=dict(
            title=dict(text="Ground-Plane Y (meters)", font=dict(size=11)),
            gridcolor=GRID_COLOR,
            tickfont=dict(size=11, color="#0f172a"),
            scaleanchor="x",
            scaleratio=1,
        ),
    )
    return fig


def create_movement_rose_chart(
    angles: Optional[List[str]] = None,
    counts: Optional[List[int]] = None,
    height: int = 280,
) -> go.Figure:
    """Create Crowd Heading Polar Rose Chart."""
    if angles is None:
        angles = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    if counts is None:
        counts = [12, 48, 14, 6, 8, 5, 7, 10]
    fig = go.Figure(
        go.Barpolar(
            r=counts,
            theta=angles,
            marker_color="#2E7D32",
            opacity=0.85,
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=20, r=20, t=30, b=20),
        font=CHART_FONT,
    )
    return fig
