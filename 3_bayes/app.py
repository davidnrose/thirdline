import streamlit as st
import plotly.graph_objects as go 
import numpy as np
from scipy.stats import beta

from src.beta import run_beta, plot_beta_curve


# set page config
st.set_page_config(layout="wide")


# Overview material
st.title("Modelling Sample Uncertainty with Bayes theorem")


# MODELLING INPUTS 
col1, col2 = st.columns(2)

# sample and population
with col1:

    sample_size = st.number_input(
            "Sample size",
            min_value=1,
            value=50,
            step=1,
        )

    true_cases = st.number_input(
            "Number of true cases in sample",
            min_value=0,
            max_value=int(sample_size),
            value=10,
            step=1,
            key="true_cases",
        )

with col2: 
    subcol3, subcol4 = st.columns(2)
    with subcol3: 
        threshold = st.number_input(
                "Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.500,
                step=0.001,
                format="%.3f",
            )

    with subcol4: 
         ci = st.number_input(
                "Credible Interval",
                min_value=0.0,
                max_value=1.0,
                value=0.9,
                step=0.01,
                format="%.3f",
            )


    subcol1, subcol2 = st.columns(2)

    with subcol1: 
        prior_alpha = st.number_input(
                    "Prior Alpha",
                    min_value=0.1,
                    value=0.5,
                    step=0.1,
                )

    with subcol2: 
            prior_beta = st.number_input(
                        "Prior Beta",
                        min_value=0.1,
                        value=0.5,
                        step=0.1,
                    )


# pass the parameters to return modelling outputs
result = run_beta([true_cases, sample_size], [prior_alpha, prior_beta], ci, threshold, 1_000_000)

# plot the graph
import numpy as np
import plotly.graph_objects as go
from scipy.stats import beta


def plot_beta_threshold(
    result,
    threshold,
    num_points: int = 500,
) -> go.Figure:
    """Plot a Beta distribution PDF with a shaded tail above a threshold
    and vertical markers for the threshold and 90% credible interval bounds.
    """

    # unpack the result
    alpha = result["posterior"][0]
    beta_param = result["posterior"][1]
    lower_ci = result["p_ci"][0]
    upper_ci = result["p_ci"][1]


    if alpha <= 0 or beta_param <= 0:
        raise ValueError("alpha and beta_param must both be greater than 0.")
    if not (0.0 <= lower_ci < upper_ci <= 1.0):
        raise ValueError("Credible interval bounds must satisfy 0 <= lower_ci < upper_ci <= 1.")
    if not (0.0 <= threshold <= 1.0):
        raise ValueError("threshold must be between 0 and 1.")





    dist = beta(alpha, beta_param)

    # Dense x-grid over [0, 1] including key points for clean shading/lines
    x = np.unique(np.concatenate([np.linspace(0.0, 1.0, num_points), [threshold, lower_ci, upper_ci]]))
    y = dist.pdf(x)

    # Mask for area under the PDF above the threshold
    above_mask = x >= threshold
    x_above = x[above_mask]
    y_above = y[above_mask]

    fig = go.Figure()

    # 1. Shaded area under PDF above threshold (closed polygon to y = 0)
    if len(x_above) > 1:
        fig.add_trace(
            go.Scatter(
                x=np.concatenate([x_above, x_above[::-1]]),
                y=np.concatenate([y_above, np.zeros_like(y_above)]),
                fill="toself",
                fillcolor="rgba(220, 38, 38, 0.30)",
                line=dict(color="rgba(220, 38, 38, 0)"),
                name="Above Threshold",
                hoverinfo="skip",
            )
        )

    # 2. Beta PDF line
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            line=dict(color="#1f77b4", width=2.5),
            name=f"Beta({alpha:g}, {beta_param:g}) PDF",
            hovertemplate="x: %{x:.4f}<br>Density: %{y:.4f}<extra></extra>",
        )
    )

    # 3. Threshold vertical line
    fig.add_vline(
        x=threshold,
        line=dict(color="#dc2626", width=2, dash="dash"),
        annotation_text=f"Threshold ({threshold:.3f})",
        annotation_position="top right",
    )

    # 4. Two fainter vertical lines for the 90% credible interval bounds
    fig.add_vline(
        x=lower_ci,
        line=dict(color="rgba(100, 116, 139, 0.55)", width=1.5, dash="dot"),
        annotation_text=f"90% CI ({lower_ci:.3f}, {upper_ci:.3f})",
        annotation_position="top left",
    )
    fig.add_vline(
        x=upper_ci,
        line=dict(color="rgba(100, 116, 139, 0.55)", width=1.5, dash="dot"),
    )

    fig.update_layout(
        title=f"Beta({alpha:g}, {beta_param:g}) Posterior / Distribution",
        xaxis=dict(title="Probability / Rate", range=[0, 1]),
        yaxis=dict(title="Probability Density", rangemode="tozero"),
        hovermode="x unified",
        template="plotly_white",
    )

    return fig

prob_above = round(result["prob_above"], 5) * 100
prob_above_str = f"{prob_above}%"

col_res_1, col_res_2 = st.columns([4, 1])

with col_res_1: 
    fig = plot_beta_threshold(result, threshold)
    st.plotly_chart(fig)

with col_res_2: 
    st.metric(label="Probability of exceeding threshold", value=prob_above_str)