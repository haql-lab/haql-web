import streamlit as st
import subprocess
import pandas as pd
import numpy as np
import os
import time
import tempfile
from pathlib import Path

HAQL_BIN = os.environ.get("HAQL_BIN", str(Path.home() / "Desktop" / "haql" / "build" / "src" / "haql-rs"))

st.set_page_config(page_title="haql-web", layout="wide")
st.title("haql-web — No-Code Reservoir Simulation")

with st.sidebar:
    st.header("Reservoir Parameters")
    nx = st.slider("Grid resolution", 10, 50, 30)
    epochs = st.number_input("Training epochs", 10, 500, 50)
    interior = st.number_input("Interior points", 50, 2000, 200)
    porosity = st.slider("Porosity", 0.05, 0.40, 0.242, 0.001)
    permeability = st.slider("Permeability (md)", 10, 1000, 215)
    p_init = st.number_input("Initial pressure (psi)", 1000, 10000, 4800)
    t_max = st.slider("Simulation time (days)", 10.0, 500.0, 150.0)
    eval_time = st.slider("Evaluation time (days)", 1.0, t_max, 100.0)

    st.header("Well Targets")
    target_inj = st.number_input("Injector BHP (psi)", 1000, 10000, 4801)
    target_prod = st.number_input("Producer BHP (psi)", 1000, 10000, 3840)
    target_sg = st.slider("Producer Sg (%)", 0.0, 20.0, 8.6, 0.1)

    st.divider()
    run = st.button("Run Simulation", type="primary")

col1, col2 = st.columns(2)

if run:
    with st.spinner(f"Training PINN for {epochs} epochs..."):
        t0 = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            field_csv = os.path.join(tmp, "field.csv")
            cmd = [
                str(HAQL_BIN), "run",
                "--epochs", str(epochs),
                "--interior", str(interior),
                "--porosity", str(porosity),
                "--permeability", str(permeability),
                "--p-init", str(p_init),
                "--t-max", str(t_max),
                "--eval-time", str(eval_time),
                "--target-inj", str(target_inj),
                "--target-prod", str(target_prod),
                "--target-sg", str(target_sg),
                "--output", str(field_csv),
                "--grid", str(nx),
                "--quiet",
            ]
            result = subprocess.run(cmd, capture_output=True, text=True,
                                    timeout=600, cwd=tmp)
            elapsed = time.time() - t0

        if result.returncode != 0:
            st.error(f"haql-rs failed (rc={result.returncode})")
            with st.expander("Stderr"):
                st.code(result.stderr)
            with st.expander("Stdout"):
                st.code(result.stdout)
        else:
            st.success(f"Done in {elapsed:.1f}s")

            # Parse well results from stdout
            inj_p = prod_p = inj_sg = prod_sg = None
            for line in result.stdout.split("\n"):
                if "Injector" in line and "|" in line:
                    parts = [p.strip() for p in line.split("|") if p.strip()]
                    if len(parts) >= 2:
                        inj_p = parts[1]
                    if len(parts) >= 3:
                        inj_sg = parts[2].replace("%", "")
                if "Producer" in line and "|" in line:
                    parts = [p.strip() for p in line.split("|") if p.strip()]
                    if len(parts) >= 2:
                        prod_p = parts[1]
                    if len(parts) >= 3:
                        prod_sg = parts[2].replace("%", "")

            # Read field grid  
            p_df = s_df = None
            if os.path.exists(field_csv):
                df = pd.read_csv(field_csv, header=None, names=["x", "y", "pressure", "sg"])
                n = int(np.sqrt(len(df)))
                if n * n == len(df):
                    P = df["pressure"].values.reshape(n, n)
                    S = df["sg"].values.reshape(n, n)

                    with col1:
                        st.subheader("Pressure Field (psi)")
                        try:
                            import plotly.express as px
                            fig = px.imshow(P, origin="lower", aspect="equal",
                                            color_continuous_scale="viridis",
                                            labels=dict(x="x", y="y", color="psi"))
                            fig.update_layout(height=500)
                            st.plotly_chart(fig, use_container_width=True)
                        except ImportError:
                            st.line_chart(pd.DataFrame(P))

                    with col2:
                        st.subheader("Gas Saturation")
                        try:
                            import plotly.express as px
                            fig = px.imshow(S, origin="lower", aspect="equal",
                                            color_continuous_scale="rdylbu",
                                            labels=dict(x="x", y="y", color="Sg"))
                            fig.update_layout(height=500)
                            st.plotly_chart(fig, use_container_width=True)
                        except ImportError:
                            st.line_chart(pd.DataFrame(S))

            st.subheader("Well Results")
            st.dataframe({
                "Well": ["Injector", "Producer"],
                "Pressure (psi)": [inj_p or "—", prod_p or "—"],
                "Sg (%)": [f"{float(inj_sg):.1f}" if inj_sg else "—",
                          f"{float(prod_sg):.1f}" if prod_sg else "—"],
            })

            with st.expander("Raw output"):
                st.code(result.stdout)