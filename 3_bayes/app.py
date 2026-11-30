import streamlit as st
from src.beta import run_beta, plot_beta_curve


# set page config
st.set_page_config(layout="wide")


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
    threshold = st.number_input(
            "Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.500,
            step=0.001,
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
            prior_alpha = st.number_input(
                        "Prior Beta",
                        min_value=0.1,
                        value=0.5,
                        step=0.1,
                    )


# pass the parameters to return modelling outputs
result = run_beta()