import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 0. PAGE CONFIG & CUSTOM INSTITUTIONAL STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="IITD-AD | Batch Reactor ODE Simulator",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Main container padding */
.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2rem;
    max-width: 1320px;
}

/* IIT Delhi - Abu Dhabi Hero Banner */
.hero-banner {
    background: linear-gradient(135deg, #1E1B18 0%, #3B0D11 55%, #7F1D1D 100%);
    border-radius: 16px;
    padding: 1.5rem 2rem;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    box-shadow: 0 12px 28px -6px rgba(127, 29, 29, 0.35);
    border: 1px solid rgba(245, 158, 11, 0.35);
    margin-bottom: 1.4rem;
}

.hero-left {
    display: flex;
    align-items: center;
    gap: 1.35rem;
}

.hero-badge {
    display: inline-block;
    background: rgba(245, 158, 11, 0.18);
    border: 1px solid rgba(245, 158, 11, 0.55);
    color: #FCD34D;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 0.45rem;
}

.hero-title {
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
    line-height: 1.2;
    color: #FFFFFF;
}

.hero-subtitle {
    font-size: 0.92rem;
    color: #E5E7EB;
    margin-top: 0.35rem;
    margin-bottom: 0;
}

.hero-right {
    text-align: right;
    border-left: 1px solid rgba(255, 255, 255, 0.18);
    padding-left: 1.4rem;
    min-width: 210px;
}

.hero-inst {
    font-size: 0.95rem;
    font-weight: 700;
    color: #FDE68A;
    margin: 0;
}

.hero-dept {
    font-size: 0.8rem;
    color: #D1D5DB;
    margin: 0.2rem 0 0 0;
}

/* Styled KPI Metric Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.25rem;
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
}

.kpi-crimson { border-top: 4px solid #B91C1C; }
.kpi-gold    { border-top: 4px solid #D97706; }
.kpi-teal    { border-top: 4px solid #0D9488; }
.kpi-indigo  { border-top: 4px solid #2563EB; }

.kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #6B7280;
    margin-bottom: 0.3rem;
}

.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.38rem;
    font-weight: 700;
    color: #111827;
}

.kpi-sub {
    font-size: 0.78rem;
    color: #4B5563;
    margin-top: 0.25rem;
}
/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E1B18 0%, #3B0D11 65%, #581318 100%);
    border-right: 2px solid rgba(245, 158, 11, 0.45);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #FDE68A !important;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #F3F4F6 !important;
}

/* Keep dropdown & number input text dark inside white input boxes */
section[data-testid="stSidebar"] [data-baseweb="select"] span,
section[data-testid="stSidebar"] input {
    color: #111827 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(245, 158, 11, 0.3) !important;
}
}

/* Footer */
.footer-bar {
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid #E5E7EB;
    text-align: center;
    font-size: 0.82rem;
    color: #6B7280;
}

@media (max-width: 900px) {
    .hero-banner { flex-direction: column; align-items: flex-start; }
    .hero-right { border-left: none; padding-left: 0; text-align: left; }
    .kpi-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Custom Vector Emblem for IIT Delhi - Abu Dhabi
IITD_AD_LOGO_SVG = """
<svg width="74" height="74" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="shieldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#B91C1C"/>
      <stop offset="100%" stop-color="#7F1D1D"/>
    </linearGradient>
    <linearGradient id="goldRing" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FDE68A"/>
      <stop offset="50%" stop-color="#F59E0B"/>
      <stop offset="100%" stop-color="#B45309"/>
    </linearGradient>
  </defs>
  <!-- Outer Gold Seal -->
  <circle cx="60" cy="60" r="56" fill="url(#shieldGrad)" stroke="url(#goldRing)" stroke-width="4"/>
  <circle cx="60" cy="60" r="48" fill="none" stroke="rgba(253,230,138,0.45)" stroke-width="1.2" stroke-dasharray="3,2"/>
  <!-- Stylized Engineering Gear & Flask Motif -->
  <path d="M48 30 H72 M53 30 V44 L39 70 C36 75 40 81 46 81 H74 C80 81 84 75 81 70 L67 44 V30"
        fill="none" stroke="#FDE68A" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Liquid level inside flask -->
  <path d="M44 65 H76 L80 72 C81 75 78 79 74 79 H46 C42 79 39 75 40 72 Z" fill="rgba(245,158,11,0.45)"/>
  <!-- Institutional Monogram -->
  <text x="60" y="96" text-anchor="middle" fill="#FFFFFF" font-family="Inter, sans-serif" font-size="11" font-weight="800" letter-spacing="1.2">IITD • AD</text>
</svg>
"""

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-left">
            <div>{IITD_AD_LOGO_SVG}</div>
            <div>
                <div class="hero-badge">Numerical Analysis for Chemical Engineers</div>
                <h1 class="hero-title">Interactive Batch Chemical Reactor Simulator</h1>
                <p class="hero-subtitle">
                    Scratch-built ODE solvers (Euler, Heun &amp; RK4) with Arrhenius kinetics &amp; exact analytical verification
                </p>
            </div>
        </div>
        <div class="hero-right">
            <p class="hero-inst">IIT Delhi – Abu Dhabi</p>
            <p class="hero-dept">Chemical Engineering</p>
            <p class="hero-dept" style="color:#FCD34D; font-weight:600; margin-top:4px;">Vareshvar Muruga • 25A1CHEB0114</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 1. KINETICS & ANALYTICAL SOLUTIONS (FOR VERIFICATION)
# ---------------------------------------------------------
R_GAS = 8.314  # Universal gas constant [J/(mol*K)]


def arrhenius_k(k_ref: float, E_a_kj: float, T: float, T_ref: float = 300.0) -> float:
    """Compute rate constant k(T) using the Arrhenius equation."""
    E_a = E_a_kj * 1000.0  # Convert kJ/mol to J/mol
    return float(k_ref * np.exp((-E_a / R_GAS) * (1.0 / T - 1.0 / T_ref)))


def reaction_rate(C_A: float, k: float, order: int) -> float:
    """Governing ODE: dC_A/dt = -r_A = -k * C_A^n."""
    C_safe = max(C_A, 0.0)
    return -k * (C_safe ** order)


def analytical_solution(t: np.ndarray, C_A0: float, k: float, order: int) -> np.ndarray:
    """Exact closed-form analytical solution for isothermal batch reactor."""
    if order == 1:
        return C_A0 * np.exp(-k * t)
    elif order == 2:
        return C_A0 / (1.0 + k * C_A0 * t)
    else:
        raise ValueError("Only 1st and 2nd order reactions are supported.")


# ---------------------------------------------------------
# 2. SCRATCH-BUILT NUMERICAL ODE SOLVERS
# ---------------------------------------------------------
def solve_euler(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Forward Euler Method — First-order accurate O(dt)."""
    n_steps = int(np.floor(t_end / dt))
    t = np.linspace(0.0, n_steps * dt, n_steps + 1)
    C = np.zeros(n_steps + 1)
    C[0] = C_A0

    for i in range(n_steps):
        slope = reaction_rate(C[i], k, order)
        C[i + 1] = C[i] + dt * slope

    return t, C


def solve_heun(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Heun's Method (Predictor-Corrector) — Second-order accurate O(dt^2)."""
    n_steps = int(np.floor(t_end / dt))
    t = np.linspace(0.0, n_steps * dt, n_steps + 1)
    C = np.zeros(n_steps + 1)
    C[0] = C_A0

    for i in range(n_steps):
        k1 = reaction_rate(C[i], k, order)
        C_pred = C[i] + dt * k1
        k2 = reaction_rate(C_pred, k, order)
        C[i + 1] = C[i] + 0.5 * dt * (k1 + k2)

    return t, C


def solve_rk4(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Classical 4th-Order Runge-Kutta (RK4) — Fourth-order accurate O(dt^4)."""
    n_steps = int(np.floor(t_end / dt))
    t = np.linspace(0.0, n_steps * dt, n_steps + 1)
    C = np.zeros(n_steps + 1)
    C[0] = C_A0

    for i in range(n_steps):
        k1 = reaction_rate(C[i], k, order)
        k2 = reaction_rate(C[i] + 0.5 * dt * k1, k, order)
        k3 = reaction_rate(C[i] + 0.5 * dt * k2, k, order)
        k4 = reaction_rate(C[i] + dt * k3, k, order)
        C[i + 1] = C[i] + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    return t, C


# ---------------------------------------------------------
# 3. SIDEBAR CONTROLS & PRESENTATION PRESETS
# ---------------------------------------------------------
st.sidebar.markdown("### Demo Scenarios (Presets)")
preset = st.sidebar.selectbox(
    "Choose a preset configuration",
    [
        "Standard Isothermal (1st Order)",
        "Second-Order Dimerization (2A → B)",
        "Coarse Step Δt (Accuracy Comparison)",
        "Euler Stability Breach (λ·Δt > 2)",
    ],
)

if preset == "Standard Isothermal (1st Order)":
    def_order, def_ca0, def_kref, def_T, def_ea, def_tend, def_dt = 0, 2.0, 0.12, 315.0, 25.0, 30.0, 1.0
elif preset == "Second-Order Dimerization (2A → B)":
    def_order, def_ca0, def_kref, def_T, def_ea, def_tend, def_dt = 1, 2.5, 0.10, 325.0, 30.0, 30.0, 1.0
elif preset == "Coarse Step Δt (Accuracy Comparison)":
    def_order, def_ca0, def_kref, def_T, def_ea, def_tend, def_dt = 0, 2.0, 0.15, 320.0, 25.0, 30.0, 3.0
else:  # Euler Stability Breach
    def_order, def_ca0, def_kref, def_T, def_ea, def_tend, def_dt = 0, 2.0, 0.25, 360.0, 35.0, 20.0, 2.5

st.sidebar.markdown("---")
st.sidebar.markdown("### Reactor & Kinetic Parameters")
order_label = st.sidebar.selectbox(
    "Reaction Order", ["1st Order (A → B)", "2nd Order (2A → B)"], index=def_order
)
order = 1 if "1st" in order_label else 2

C_A0 = st.sidebar.slider("Initial Concentration C_A0 [mol/L]", 0.1, 5.0, def_ca0, 0.1)
k_ref = st.sidebar.number_input(
    "Reference Rate Constant k_ref at 300 K",
    min_value=0.001,
    max_value=5.0,
    value=def_kref,
    step=0.01,
    format="%.4f",
)
T = st.sidebar.slider("Operating Temperature T [K]", 270.0, 450.0, def_T, 1.0)
E_a = st.sidebar.slider("Activation Energy E_a [kJ/mol]", 5.0, 100.0, def_ea, 1.0)

st.sidebar.markdown("---")
st.sidebar.markdown("### Numerical Solver Settings")
t_end = st.sidebar.slider("Total Reaction Time [min]", 5.0, 100.0, def_tend, 1.0)
dt = st.sidebar.slider("Time Step Size Δt [min]", 0.05, 5.0, def_dt, 0.05)

# ---------------------------------------------------------
# 4. RUN SIMULATION & COMPUTE METRICS
# ---------------------------------------------------------
k_T = arrhenius_k(k_ref, E_a, T)
t_vals, C_euler = solve_euler(C_A0, k_T, order, t_end, dt)
_, C_heun = solve_heun(C_A0, k_T, order, t_end, dt)
_, C_rk4 = solve_rk4(C_A0, k_T, order, t_end, dt)
C_exact = analytical_solution(t_vals, C_A0, k_T, order)

lambda_max = k_T if order == 1 else 2.0 * k_T * C_A0
stability_num = lambda_max * dt
final_conv_pct = (1.0 - C_rk4[-1] / C_A0) * 100.0
rk4_max_err = float(np.max(np.abs(C_rk4 - C_exact)))
unit_k = "min⁻¹" if order == 1 else "L·mol⁻¹·min⁻¹"

if stability_num > 2.0:
    stab_status = "UNSTABLE (Divergent)"
elif stability_num > 1.0:
    stab_status = "OSCILLATORY (1 < λΔt ≤ 2)"
else:
    stab_status = "STABLE (Monotonic)"

# Custom HTML KPI Cards
st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card kpi-crimson">
            <div class="kpi-label">Arrhenius Rate k({int(T)} K)</div>
            <div class="kpi-value">{k_T:.4f}</div>
            <div class="kpi-sub">Units: {unit_k}</div>
        </div>
        <div class="kpi-card kpi-teal">
            <div class="kpi-label">Final Conversion X_A</div>
            <div class="kpi-value">{final_conv_pct:.2f}%</div>
            <div class="kpi-sub">Final C_A = {C_rk4[-1]:.4f} mol/L</div>
        </div>
        <div class="kpi-card kpi-gold">
            <div class="kpi-label">Euler Stability (λ · Δt)</div>
            <div class="kpi-value">{stability_num:.3f}</div>
            <div class="kpi-sub">{stab_status}</div>
        </div>
        <div class="kpi-card kpi-indigo">
            <div class="kpi-label">RK4 Max Error (L∞)</div>
            <div class="kpi-value">{rk4_max_err:.2e}</div>
            <div class="kpi-sub">Steps N = {len(t_vals) - 1} (Δt = {dt} min)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if stability_num > 2.0:
    st.error(
        f"**Forward Euler Stability Breach (λ·Δt = {stability_num:.2f} > 2.0):** "
        "Forward Euler violates its linear stability bound |1 − λ·Δt| ≤ 1 and produces non-physical oscillations. "
        "Notice how **RK4** remains accurate even at this large step size."
    )
elif stability_num > 1.0:
    st.warning(
        f"**Oscillatory Regime (1.0 < λ·Δt = {stability_num:.2f} ≤ 2.0):** "
        "Forward Euler alternates sign around the equilibrium concentration."
    )

# ---------------------------------------------------------
# 5. INTERACTIVE VISUALIZATION TABS
# ---------------------------------------------------------
COLORS = {
    "exact": "#111827",
    "euler": "#D97706",
    "heun": "#0D9488",
    "rk4": "#B91C1C",
}

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Concentration & Conversion",
        "Reaction Rate Kinetics",
        "Error & Convergence Study",
        "Equations & Viva Reference",
        "Simulation Data Table",
    ]
)

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        fig_c = go.Figure()
        fig_c.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=C_exact.tolist(),
                mode="lines",
                name="Analytical (Exact)",
                line=dict(color=COLORS["exact"], width=3),
            )
        )
        fig_c.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=C_euler.tolist(),
                mode="lines+markers",
                name="Euler O(Δt)",
                line=dict(color=COLORS["euler"], width=2, dash="dash"),
                marker=dict(size=6),
            )
        )
        fig_c.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=C_heun.tolist(),
                mode="lines+markers",
                name="Heun O(Δt²)",
                line=dict(color=COLORS["heun"], width=2, dash="dot"),
                marker=dict(size=6),
            )
        )
        fig_c.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=C_rk4.tolist(),
                mode="markers",
                name="RK4 O(Δt⁴)",
                marker=dict(color=COLORS["rk4"], size=8, symbol="diamond"),
            )
        )
        fig_c.update_layout(
            template="plotly_white",
            title="<b>Reactant Concentration Profile C_A(t)</b>",
            xaxis_title="Reaction Time t [min]",
            yaxis_title="Concentration C_A [mol/L]",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig_c, use_container_width=True)

    with c2:
        X_exact = ((C_A0 - C_exact) / C_A0) * 100.0
        X_euler = ((C_A0 - C_euler) / C_A0) * 100.0
        X_heun = ((C_A0 - C_heun) / C_A0) * 100.0
        X_rk4 = ((C_A0 - C_rk4) / C_A0) * 100.0

        fig_x = go.Figure()
        fig_x.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=X_exact.tolist(),
                mode="lines",
                name="Analytical",
                fill="tozeroy",
                fillcolor="rgba(185, 28, 28, 0.08)",
                line=dict(color=COLORS["exact"], width=3),
            )
        )
        fig_x.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=X_euler.tolist(),
                mode="lines",
                name="Euler",
                line=dict(color=COLORS["euler"], width=2, dash="dash"),
            )
        )
        fig_x.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=X_heun.tolist(),
                mode="lines",
                name="Heun",
                line=dict(color=COLORS["heun"], width=2, dash="dot"),
            )
        )
        fig_x.add_trace(
            go.Scatter(
                x=t_vals.tolist(),
                y=X_rk4.tolist(),
                mode="markers",
                name="RK4",
                marker=dict(color=COLORS["rk4"], size=8, symbol="diamond"),
            )
        )
        fig_x.update_layout(
            template="plotly_white",
            title="<b>Fractional Conversion X_A(t) [%]</b>",
            xaxis_title="Reaction Time t [min]",
            yaxis_title="Conversion X_A [%]",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig_x, use_container_width=True)

with tab2:
    r_exact = k_T * (C_exact ** order)
    r_rk4 = k_T * (np.maximum(C_rk4, 0.0) ** order)
    r_euler = k_T * (np.maximum(C_euler, 0.0) ** order)

    fig_r = go.Figure()
    fig_r.add_trace(
        go.Scatter(
            x=t_vals.tolist(),
            y=r_exact.tolist(),
            mode="lines",
            name="Analytical Rate",
            fill="tozeroy",
            fillcolor="rgba(13, 148, 136, 0.10)",
            line=dict(color=COLORS["exact"], width=3),
        )
    )
    fig_r.add_trace(
        go.Scatter(
            x=t_vals.tolist(),
            y=r_euler.tolist(),
            mode="lines+markers",
            name="Euler Rate",
            line=dict(color=COLORS["euler"], width=2, dash="dash"),
        )
    )
    fig_r.add_trace(
        go.Scatter(
            x=t_vals.tolist(),
            y=r_rk4.tolist(),
            mode="markers",
            name="RK4 Rate",
            marker=dict(color=COLORS["rk4"], size=8, symbol="diamond"),
        )
    )
    fig_r.update_layout(
        template="plotly_white",
        title="<b>Instantaneous Reaction Rate Profile -r_A(t) = k(T)·C_Aⁿ</b>",
        xaxis_title="Reaction Time t [min]",
        yaxis_title="Reaction Rate -r_A [mol/(L·min)]",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20),
    )
    st.plotly_chart(fig_r, use_container_width=True)

with tab3:
    err_euler = np.abs(C_euler - C_exact)
    err_heun = np.abs(C_heun - C_exact)
    err_rk4 = np.abs(C_rk4 - C_exact)

    st.markdown("#### Numerical Verification Against Analytical Benchmark")
    summary_df = pd.DataFrame(
        {
            "Numerical Method": ["Forward Euler", "Heun's Predictor-Corrector", "Runge-Kutta 4 (RK4)"],
            "Global Order": ["O(Δt)", "O(Δt²)", "O(Δt⁴)"],
            "Evaluations / Step": ["1", "2", "4"],
            "Max Error L∞ [mol/L]": [
                f"{np.max(err_euler):.3e}",
                f"{np.max(err_heun):.3e}",
                f"{np.max(err_rk4):.3e}",
            ],
            "L2 Norm Error [mol/L]": [
                f"{np.sqrt(np.mean(err_euler**2)):.3e}",
                f"{np.sqrt(np.mean(err_heun**2)):.3e}",
                f"{np.sqrt(np.mean(err_rk4**2)):.3e}",
            ],
            "Final Relative Error [%]": [
                f"{(err_euler[-1] / max(C_exact[-1], 1e-12)) * 100:.4f}%",
                f"{(err_heun[-1] / max(C_exact[-1], 1e-12)) * 100:.4f}%",
                f"{(err_rk4[-1] / max(C_exact[-1], 1e-12)) * 100:.6f}%",
            ],
        }
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    # Grid Convergence Study
    dt_list = np.array([1.0, 0.5, 0.25, 0.125, 0.0625])
    e_max_list, h_max_list, r_max_list = [], [], []
    for h in dt_list:
        tt, ce = solve_euler(C_A0, k_T, order, t_end, float(h))
        _, ch = solve_heun(C_A0, k_T, order, t_end, float(h))
        _, cr = solve_rk4(C_A0, k_T, order, t_end, float(h))
        cex = analytical_solution(tt, C_A0, k_T, order)
        e_max_list.append(float(np.max(np.abs(ce - cex))))
        h_max_list.append(float(np.max(np.abs(ch - cex))))
        r_max_list.append(float(np.max(np.abs(cr - cex))))

    slope_e = float(np.polyfit(np.log10(dt_list), np.log10(e_max_list), 1)[0])
    slope_h = float(np.polyfit(np.log10(dt_list), np.log10(h_max_list), 1)[0])
    slope_r = float(np.polyfit(np.log10(dt_list), np.log10(r_max_list), 1)[0])

    fig_conv = go.Figure()
    fig_conv.add_trace(
        go.Scatter(
            x=dt_list.tolist(),
            y=e_max_list,
            mode="lines+markers",
            name=f"Euler (Empirical Slope = {slope_e:.2f} ≈ 1.0)",
            line=dict(color=COLORS["euler"], width=2.5),
            marker=dict(size=8),
        )
    )
    fig_conv.add_trace(
        go.Scatter(
            x=dt_list.tolist(),
            y=h_max_list,
            mode="lines+markers",
            name=f"Heun (Empirical Slope = {slope_h:.2f} ≈ 2.0)",
            line=dict(color=COLORS["heun"], width=2.5),
            marker=dict(size=8),
        )
    )
    fig_conv.add_trace(
        go.Scatter(
            x=dt_list.tolist(),
            y=r_max_list,
            mode="lines+markers",
            name=f"RK4 (Empirical Slope = {slope_r:.2f} ≈ 4.0)",
            line=dict(color=COLORS["rk4"], width=2.5),
            marker=dict(size=8),
        )
    )
    fig_conv.update_layout(
        template="plotly_white",
        title="<b>Log-Log Grid Convergence Study (Verifying Order of Accuracy)</b>",
        xaxis_title="Step Size Δt [min] (log scale)",
        yaxis_title="Max Global Error L∞ [mol/L] (log scale)",
        xaxis_type="log",
        yaxis_type="log",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20),
    )
    st.plotly_chart(fig_conv, use_container_width=True)

with tab4:
    col_eq, col_code = st.columns(2)
    with col_eq:
        st.markdown("#### Governing Mathematical Model")
        st.latex(r"\frac{dC_A}{dt} = -r_A = -k(T)\,C_A^n, \quad C_A(0) = C_{A0}")
        st.latex(r"k(T) = k_{\text{ref}} \exp\!\left[-\frac{E_a}{R}\left(\frac{1}{T} - \frac{1}{T_{\text{ref}}}\right)\right]")
        st.markdown("#### Analytical Verification Solutions")
        st.latex(r"\text{1st Order } (n=1): \quad C_A(t) = C_{A0} e^{-kt}")
        st.latex(r"\text{2nd Order } (n=2): \quad C_A(t) = \frac{C_{A0}}{1 + k C_{A0} t}")
        st.markdown("#### Linear Stability Criterion (Forward Euler)")
        st.latex(r"|1 - \lambda \Delta t| \le 1 \implies \Delta t \le \frac{2}{\lambda}, \quad \lambda = \left|\frac{\partial f}{\partial C_A}\right|")

    with col_code:
        st.markdown("#### Scratch-Built RK4 Implementation")
        st.code(
            """def solve_rk4(C_A0, k, order, t_end, dt):
    n_steps = int(np.floor(t_end / dt))
    t = np.linspace(0.0, n_steps * dt, n_steps + 1)
    C = np.zeros(n_steps + 1)
    C[0] = C_A0

    for i in range(n_steps):
        k1 = reaction_rate(C[i], k, order)
        k2 = reaction_rate(C[i] + 0.5 * dt * k1, k, order)
        k3 = reaction_rate(C[i] + 0.5 * dt * k2, k, order)
        k4 = reaction_rate(C[i] + dt * k3, k, order)
        C[i + 1] = C[i] + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    return t, C""",
            language="python",
        )

with tab5:
    df_out = pd.DataFrame(
        {
            "Time t [min]": t_vals,
            "Analytical C_A [mol/L]": C_exact,
            "Euler C_A [mol/L]": C_euler,
            "Heun C_A [mol/L]": C_heun,
            "RK4 C_A [mol/L]": C_rk4,
            "RK4 Abs Error [mol/L]": np.abs(C_rk4 - C_exact),
        }
    )
    st.dataframe(df_out, use_container_width=True, hide_index=True)
    csv_bytes = df_out.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Simulation Results (CSV)",
        data=csv_bytes,
        file_name=f"batch_reactor_order{order}_T{int(T)}K.csv",
        mime="text/csv",
    )

st.markdown(
    """
    <div class="footer-bar">
        Indian Institute of Technology Delhi – Abu Dhabi • Department of Chemical Engineering • Numerical Analysis Project
    </div>
    """,
    unsafe_allow_html=True,
)