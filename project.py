import base64
import inspect
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------
# 0. PAGE CONFIG AND INSTITUTIONAL STYLING
# ---------------------------------------------------------
# Colours for Streamlit's own widgets (including the light-on-dark sidebar text)
# are set in .streamlit/config.toml. The CSS below styles the hero banner,
# the KPI cards, the sidebar background and the footer.
st.set_page_config(
    page_title="IITD-AD | Batch Reactor ODE Simulator",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="auto",   # open on a laptop, collapsed on a phone
)

INK = "#111827"       # main text
MUTED = "#4B5563"     # secondary text
RULE = "#E5E7EB"      # hairlines and borders
FONT = "'Inter', 'Segoe UI', Helvetica, Arial, sans-serif"

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

/* Main container padding */
.block-container {
    padding-top: 2.6rem;
    padding-bottom: 2rem;
    max-width: 1320px;
}

/* IIT Delhi - Abu Dhabi hero banner */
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
    font-family: 'Inter', sans-serif;
}
.hero-left { display: flex; align-items: center; gap: 1.35rem; }
.hero-badge {
    display: inline-block;
    background: rgba(245, 158, 11, 0.18);
    border: 1px solid rgba(245, 158, 11, 0.55);
    color: #FCD34D;
    font-size: 0.74rem;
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
    padding: 0;
    line-height: 1.2;
    color: #FFFFFF;
}
.hero-subtitle { font-size: 0.95rem; color: #E5E7EB; margin-top: 0.35rem; margin-bottom: 0; }
.hero-right {
    text-align: right;
    border-left: 1px solid rgba(255, 255, 255, 0.18);
    padding-left: 1.4rem;
    min-width: 210px;
    white-space: nowrap;
    flex: 0 0 auto;   /* never squeezed: the title wraps instead */
}
.hero-inst { font-size: 0.98rem; font-weight: 700; color: #FDE68A; margin: 0; }
.hero-dept { font-size: 0.84rem; color: #E5E7EB; margin: 0.2rem 0 0 0; }
.hero-name { font-size: 0.84rem; color: #FCD34D; font-weight: 600; margin: 0.3rem 0 0 0; }

/* KPI metric cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.25rem;
    font-family: 'Inter', sans-serif;
}
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    min-width: 0;
}
.kpi-card:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08); }
.kpi-crimson { border-top: 4px solid #B91C1C; }
.kpi-gold    { border-top: 4px solid #D97706; }
.kpi-teal    { border-top: 4px solid #0D9488; }
.kpi-indigo  { border-top: 4px solid #2563EB; }
.kpi-label {
    /* no uppercase transform: it would turn "λ·Δt" into "Λ·ΔT" and "k" into "K" */
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: #4B5563;
    margin-bottom: 0.3rem;
}
.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.38rem;
    font-weight: 700;
    color: #111827;
    white-space: nowrap;
}
.kpi-value .unit { font-family: 'Inter', sans-serif; font-size: 0.82rem; font-weight: 500; color: #4B5563; margin-left: 0.35rem; }
.kpi-sub { font-size: 0.82rem; line-height: 1.5; color: #4B5563; margin-top: 0.25rem; }
.kpi-sub .nb { white-space: nowrap; }

/* Status chips: always a symbol and a word, never colour alone */
.chip {
    display: inline-block; font-size: 0.78rem; font-weight: 600; line-height: 1;
    padding: 0.28rem 0.5rem; border-radius: 4px; margin: 0.15rem 0.3rem 0 0; white-space: nowrap;
}
.chip.ok   { background: #E6F4E9; color: #0B5D1A; }
.chip.warn { background: #FFF1CC; color: #6B4300; }
.chip.bad  { background: #FCE4E4; color: #9A1418; }

/* Sidebar: dark maroon gradient with a gold edge. Text colours come from [theme.sidebar] in config.toml */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E1B18 0%, #3B0D11 65%, #581318 100%);
    border-right: 2px solid rgba(245, 158, 11, 0.45);
}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { height: 1.5rem; min-height: 0; padding: 0; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #FDE68A !important; padding-top: 0.6rem; }

/* Footer */
.footer-bar {
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid #E5E7EB;
    text-align: center;
    font-family: 'Inter', sans-serif;
    font-size: 0.84rem;
    color: #4B5563;
}

@media (max-width: 900px) {
    .block-container { padding-top: 4rem; }
    .hero-banner { flex-direction: column; align-items: flex-start; }
    .hero-right { border-left: none; padding-left: 0; text-align: left; white-space: normal; }
    .kpi-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
"""
st.html(CUSTOM_CSS)

# Custom vector emblem for IIT Delhi - Abu Dhabi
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
  <!-- Outer gold seal -->
  <circle cx="60" cy="60" r="56" fill="url(#shieldGrad)" stroke="url(#goldRing)" stroke-width="4"/>
  <circle cx="60" cy="60" r="48" fill="none" stroke="rgba(253,230,138,0.45)" stroke-width="1.2" stroke-dasharray="3,2"/>
  <!-- Flask motif -->
  <path d="M48 30 H72 M53 30 V44 L39 70 C36 75 40 81 46 81 H74 C80 81 84 75 81 70 L67 44 V30"
        fill="none" stroke="#FDE68A" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Liquid level inside flask -->
  <path d="M44 65 H76 L80 72 C81 75 78 79 74 79 H46 C42 79 39 75 40 72 Z" fill="rgba(245,158,11,0.45)"/>
  <!-- Institutional monogram -->
  <text x="60" y="96" text-anchor="middle" fill="#FFFFFF" font-family="Inter, Arial, sans-serif" font-size="11" font-weight="800" letter-spacing="1.2">IITD • AD</text>
</svg>
"""
# st.html removes inline <svg>, so the emblem is embedded as an image instead
IITD_AD_LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(IITD_AD_LOGO_SVG.encode()).decode()

st.html(
    f"""
    <div class="hero-banner">
        <div class="hero-left">
            <img src="{IITD_AD_LOGO_URI}" width="74" height="74" alt="">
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
            <p class="hero-name">Vareshvar Muruga • 25A1CHEB0114</p>
        </div>
    </div>
    """
)

# ---------------------------------------------------------
# 1. KINETICS AND ANALYTICAL SOLUTIONS (FOR VERIFICATION)
# ---------------------------------------------------------
R_GAS = 8.314   # Universal gas constant [J/(mol*K)]
T_REF = 300.0   # Temperature at which k_ref is specified [K]


def arrhenius_k(k_ref: float, E_a_kj: float, T: float, T_ref: float = T_REF) -> float:
    """Rate constant k(T) from the Arrhenius equation, written relative to k_ref at T_ref."""
    E_a = E_a_kj * 1000.0  # Convert kJ/mol to J/mol
    return float(k_ref * np.exp((-E_a / R_GAS) * (1.0 / T - 1.0 / T_ref)))


def reaction_rate(C_A: float, k: float, order: int) -> float:
    """Right-hand side of the governing ODE: dC_A/dt = -k * C_A^n.

    C_A is deliberately NOT clipped at zero. Clipping would change the equation
    being solved, so the solvers would no longer match the analytical solution
    or the stability theory, and an unstable Euler run would look frozen
    instead of oscillating or diverging.
    """
    return -k * (C_A ** order)


def analytical_solution(t: np.ndarray, C_A0: float, k: float, order: int) -> np.ndarray:
    """Exact closed-form solution for an isothermal, constant-volume batch reactor."""
    if order == 1:
        return C_A0 * np.exp(-k * t)
    elif order == 2:
        return C_A0 / (1.0 + k * C_A0 * t)
    else:
        raise ValueError("Only 1st and 2nd order reactions are supported.")


# ---------------------------------------------------------
# 2. SCRATCH-BUILT NUMERICAL ODE SOLVERS
# ---------------------------------------------------------
DIVERGENCE_FACTOR = 1.0e6  # a run is abandoned once |C_A| exceeds this many times C_A0


def time_grid(t_end: float, dt: float) -> np.ndarray:
    """Time points 0, dt, 2*dt, ... that finish exactly at t_end.

    If t_end is not a whole multiple of dt, the last step is shorter than dt,
    so every run ends at the reaction time the user asked for. The small
    tolerance stops floating-point error dropping a step (33 / 0.55 evaluates
    to 59.999..., which a plain floor would turn into 59 steps instead of 60).
    """
    n_full = int(np.floor(t_end / dt + 1e-9))
    t = dt * np.arange(n_full + 1)
    if t_end - t[-1] > 1e-9 * t_end:
        t = np.append(t, t_end)   # shortened final step
    else:
        t[-1] = t_end
    return t


def has_diverged(C_new: float, C_A0: float) -> bool:
    """True once a numerical solution has run away (overflowed or grown without bound)."""
    return (not np.isfinite(C_new)) or abs(C_new) > DIVERGENCE_FACTOR * C_A0


def solve_euler(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Forward Euler method. Global error O(dt)."""
    t = time_grid(t_end, dt)
    C = np.full(len(t), np.nan)   # values after a divergence stay NaN
    C[0] = C_A0

    with np.errstate(over="ignore", invalid="ignore"):
        for i in range(len(t) - 1):
            h = t[i + 1] - t[i]
            slope = reaction_rate(C[i], k, order)
            C_new = C[i] + h * slope
            if has_diverged(C_new, C_A0):
                break
            C[i + 1] = C_new

    return t, C


def solve_heun(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Heun's method (predictor-corrector). Global error O(dt^2)."""
    t = time_grid(t_end, dt)
    C = np.full(len(t), np.nan)
    C[0] = C_A0

    with np.errstate(over="ignore", invalid="ignore"):
        for i in range(len(t) - 1):
            h = t[i + 1] - t[i]
            k1 = reaction_rate(C[i], k, order)          # slope at the start of the step
            C_pred = C[i] + h * k1                      # Euler predictor
            k2 = reaction_rate(C_pred, k, order)        # slope at the predicted end point
            C_new = C[i] + 0.5 * h * (k1 + k2)          # corrector: average of the two slopes
            if has_diverged(C_new, C_A0):
                break
            C[i + 1] = C_new

    return t, C


def solve_rk4(C_A0: float, k: float, order: int, t_end: float, dt: float):
    """Classical fourth-order Runge-Kutta method. Global error O(dt^4)."""
    t = time_grid(t_end, dt)
    C = np.full(len(t), np.nan)
    C[0] = C_A0

    with np.errstate(over="ignore", invalid="ignore"):
        for i in range(len(t) - 1):
            h = t[i + 1] - t[i]
            k1 = reaction_rate(C[i], k, order)
            k2 = reaction_rate(C[i] + 0.5 * h * k1, k, order)
            k3 = reaction_rate(C[i] + 0.5 * h * k2, k, order)
            k4 = reaction_rate(C[i] + h * k3, k, order)
            C_new = C[i] + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            if has_diverged(C_new, C_A0):
                break
            C[i + 1] = C_new

    return t, C


SOLVERS = {"Euler": solve_euler, "Heun": solve_heun, "RK4": solve_rk4}
THEORETICAL_ORDER = {"Euler": 1, "Heun": 2, "RK4": 4}
EVALS_PER_STEP = {"Euler": 1, "Heun": 2, "RK4": 4}
# Largest lambda*dt for which each method is stable on dC/dt = -lambda*C
STABILITY_LIMIT = {"Euler": 2.0, "Heun": 2.0, "RK4": 2.785}


def amplification_factor(method: str, z: float) -> float:
    """Factor by which one step multiplies C_A for the linear problem dC/dt = -lambda*C, with z = lambda*dt."""
    if method == "Euler":
        return 1.0 - z
    if method == "Heun":
        return 1.0 - z + z**2 / 2.0
    return 1.0 - z + z**2 / 2.0 - z**3 / 6.0 + z**4 / 24.0


def classify_run(C: np.ndarray, C_A0: float) -> str:
    """Judge a numerical run from its own values, so the status always agrees with the plot.

    The true concentration can only fall from C_A0 towards zero, therefore:
      'unstable' : the run diverged, or |C_A| rose above C_A0
      'negative' : C_A dipped below zero but stayed bounded (non-physical)
      'stable'   : C_A stayed between 0 and C_A0
    """
    if np.isnan(C).any() or np.max(np.abs(C)) > C_A0 * (1.0 + 1e-9):
        return "unstable"
    if np.min(C) < -1e-12 * C_A0:
        return "negative"
    return "stable"


def convergence_study(C_A0: float, k: float, order: int, t_end: float, lam: float):
    """Halve the step size four times and record the maximum error of each method.

    The study runs over [0, t_window] with t_window = min(t_end, 4/lambda), using
    N = 20, 40, 80, 160, 320 steps. That keeps every step inside lambda*dt <= 0.2,
    where the error really does scale as dt^p, whatever k the user has chosen.
    """
    t_window = min(t_end, 4.0 / lam)
    n_list = [20, 40, 80, 160, 320]
    dt_list = np.array([t_window / n for n in n_list])
    errors = {name: [] for name in SOLVERS}
    for h in dt_list:
        for name, solver in SOLVERS.items():
            tt, cc = solver(C_A0, k, order, t_window, float(h))
            errors[name].append(float(np.max(np.abs(cc - analytical_solution(tt, C_A0, k, order)))))
    return t_window, dt_list, errors


def observed_order(dt_list: np.ndarray, err_list: list, C_A0: float):
    """Slope of log(error) against log(dt). Points at round-off level are left out.

    Returns None when fewer than three points are above round-off, because a
    slope fitted through rounding noise means nothing.
    """
    err = np.array(err_list)
    usable = np.isfinite(err) & (err > 1e-12 * C_A0)
    if usable.sum() < 3:
        return None
    return float(np.polyfit(np.log10(dt_list[usable]), np.log10(err[usable]), 1)[0])


# ---------------------------------------------------------
# 3. SIDEBAR CONTROLS AND PRESETS
# ---------------------------------------------------------
FIRST, SECOND = "First order (A → B)", "Second order (2A → B)"

PRESETS = {
    "First order, standard": dict(order=FIRST, C_A0=2.0, k_ref=0.12, T=315.0, E_a=25.0, t_end=30.0, dt=1.0),
    "Second order (2A → B)": dict(order=SECOND, C_A0=2.5, k_ref=0.10, T=325.0, E_a=30.0, t_end=30.0, dt=0.5),
    "Coarse step, accuracy": dict(order=FIRST, C_A0=2.0, k_ref=0.15, T=320.0, E_a=25.0, t_end=30.0, dt=3.0),
    "Unstable step, λ·Δt > 2": dict(order=FIRST, C_A0=2.0, k_ref=0.25, T=330.0, E_a=35.0, t_end=20.0, dt=2.5),
}


def apply_preset():
    """Copy every value of the chosen preset into the input widgets."""
    st.session_state.update(PRESETS[st.session_state["preset"]])


if "preset" not in st.session_state:
    st.session_state["preset"] = next(iter(PRESETS))
    apply_preset()

with st.sidebar:
    st.subheader("Scenario")
    st.selectbox("Load a preset", list(PRESETS), key="preset", on_change=apply_preset,
                 help="Fills in every input below. You can still change any of them afterwards.")

    st.subheader("Reaction")
    order_label = st.radio("Reaction order", [FIRST, SECOND], key="order")
    order = 1 if order_label == FIRST else 2
    unit_k = "min⁻¹" if order == 1 else "L·mol⁻¹·min⁻¹"

    C_A0 = st.slider("Initial concentration $C_{A0}$ (mol/L)", 0.1, 5.0, step=0.1, format="%.1f", key="C_A0")
    k_ref = st.number_input(
        f"Rate constant $k_{{ref}}$ at {T_REF:.0f} K ({unit_k})",
        min_value=0.001, max_value=5.0, step=0.01, format="%.4f", key="k_ref",
    )
    T = st.slider("Temperature $T$ (K)", 270.0, 450.0, step=1.0, format="%.0f", key="T")
    E_a = st.slider("Activation energy $E_a$ (kJ/mol)", 5.0, 100.0, step=1.0, format="%.0f", key="E_a")

    st.subheader("Solver")
    t_end = st.slider("Reaction time (min)", 5.0, 100.0, step=1.0, format="%.0f", key="t_end")
    dt = st.slider("Step size Δt (min)", 0.05, 5.0, step=0.05, format="%.2f", key="dt")

# ---------------------------------------------------------
# 4. RUN SIMULATION AND COMPUTE METRICS
# ---------------------------------------------------------
k_T = arrhenius_k(k_ref, E_a, T)

t_vals, C_euler = solve_euler(C_A0, k_T, order, t_end, dt)
_, C_heun = solve_heun(C_A0, k_T, order, t_end, dt)
_, C_rk4 = solve_rk4(C_A0, k_T, order, t_end, dt)
C_num = {"Euler": C_euler, "Heun": C_heun, "RK4": C_rk4}
C_exact = analytical_solution(t_vals, C_A0, k_T, order)

# The exact curve is drawn on its own fine grid so it stays smooth at large dt
t_fine = np.linspace(0.0, t_end, 401)
C_exact_fine = analytical_solution(t_fine, C_A0, k_T, order)

n_steps = len(t_vals) - 1
last_step_short = (t_vals[-1] - t_vals[-2]) < dt * (1.0 - 1e-9)

# lambda = |df/dC_A|. For a second-order reaction it is largest at t = 0 and falls as A is consumed.
lambda_max = k_T if order == 1 else 2.0 * k_T * C_A0
stability_num = lambda_max * dt

status = {name: classify_run(C, C_A0) for name, C in C_num.items()}
abs_err = {name: np.abs(C - C_exact) for name, C in C_num.items()}
max_err = {name: float(np.nanmax(e)) for name, e in abs_err.items()}

X_exact_final = (1.0 - C_exact[-1] / C_A0) * 100.0
rk4_trusted = status["RK4"] == "stable"
X_rk4_final = (1.0 - C_rk4[-1] / C_A0) * 100.0 if rk4_trusted else None


def fmt_g(x: float, digits: int = 4) -> str:
    """Compact number with a fixed count of significant figures (keeps very small k readable)."""
    return f"{x:.{digits}g}"


def minus(x: float) -> str:
    """Short number with a typographic minus sign: two decimals, or 3 significant figures when large."""
    text = f"{x:.2f}" if abs(x) < 1000 else f"{x:.3g}"
    return text.replace("-", "−")


def fmt_err(name: str) -> str:
    """Maximum error of a method, or the word 'diverged' if the run was abandoned."""
    return "diverged" if np.isnan(C_num[name]).any() else f"{max_err[name]:.2e}"


CHIP = {
    "stable": ("ok", "✓", "stable"),
    "negative": ("warn", "!", "negative C<sub>A</sub>"),
    "unstable": ("bad", "✕", "unstable"),
}
if len(set(status.values())) == 1:
    css, symbol, word = CHIP[status["RK4"]]
    chips_html = f'<span class="chip {css}">{symbol} All three methods {word}</span>'
else:
    chips_html = "".join(
        f'<span class="chip {CHIP[status[m]][0]}">{CHIP[status[m]][1]} {m} {CHIP[status[m]][2]}</span>' for m in SOLVERS
    )

conv_value = f"{X_rk4_final:.2f}<span class='unit'>%</span>" if rk4_trusted else "n/a"
conv_sub = (
    f"RK4, {n_steps} steps<br>Exact: {X_exact_final:.2f}%"
    if rk4_trusted
    else f"RK4 is not usable at this Δt.<br>Exact: {X_exact_final:.2f}%"
)

st.html(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card kpi-crimson">
            <div class="kpi-label">Arrhenius rate k at {T:.0f} K</div>
            <div class="kpi-value">{fmt_g(k_T)}<span class="unit">{unit_k}</span></div>
            <div class="kpi-sub">{fmt_g(k_T / k_ref, 3)} × k<sub>ref</sub><br>E<sub>a</sub> = {E_a:.0f} kJ/mol, T<sub>ref</sub> = {T_REF:.0f} K</div>
        </div>
        <div class="kpi-card kpi-teal">
            <div class="kpi-label">Conversion X<sub>A</sub> at {fmt_g(t_end)} min</div>
            <div class="kpi-value">{conv_value}</div>
            <div class="kpi-sub">{conv_sub}</div>
        </div>
        <div class="kpi-card kpi-gold">
            <div class="kpi-label">Stability number λ·Δt{" at t = 0" if order == 2 else ""}</div>
            <div class="kpi-value">{minus(stability_num) if stability_num >= 1000 else f"{stability_num:.3f}"}</div>
            <div class="kpi-sub">{chips_html}</div>
        </div>
        <div class="kpi-card kpi-indigo">
            <div class="kpi-label">RK4 max error (L∞)</div>
            <div class="kpi-value">{fmt_err("RK4")}<span class="unit">mol/L</span></div>
            <div class="kpi-sub"><span class="nb">Euler {fmt_err("Euler")}</span><br><span class="nb">Heun {fmt_err("Heun")}</span></div>
        </div>
    </div>
    """
)

# Explanation of what the stability number means for this run
if order == 1:
    g = {m: amplification_factor(m, stability_num) for m in SOLVERS}
    g_exact = float(np.exp(-stability_num))
    if stability_num > STABILITY_LIMIT["Euler"]:
        if stability_num <= STABILITY_LIMIT["RK4"]:
            rk4_note = (
                f"RK4 is still stable (its limit is {STABILITY_LIMIT['RK4']}) with factor {minus(g['RK4'])}, "
                "but it is no longer accurate at this step."
            )
        else:
            rk4_note = f"RK4 is past its own limit of {STABILITY_LIMIT['RK4']} too (factor {minus(g['RK4'])})."
        st.error(
            f"**λ·Δt = {minus(stability_num)} is above the stability limit of Euler and Heun (2).** "
            f"Each step multiplies $C_A$ by {minus(g['Euler'])} with Euler and {minus(g['Heun'])} with Heun, "
            f"where the exact factor is $e^{{-λΔt}}$ = {g_exact:.2g}, so both grow instead of decaying. "
            f"{rk4_note} Keep Δt below {2.0 / lambda_max:.3g} min."
        )
    elif stability_num > 1.0:
        st.warning(
            f"**Euler oscillates at λ·Δt = {stability_num:.2f}.** Its per-step factor 1 − λΔt = "
            f"{minus(g['Euler'])} is negative, so the Euler $C_A$ changes sign at every step; negative "
            f"concentrations are not physical. Heun and RK4 stay positive. "
            f"Euler is monotonic for Δt ≤ {1.0 / lambda_max:.3g} min."
        )
else:
    first_step = C_A0 * (1.0 - k_T * C_A0 * dt)  # Euler value after one step
    WORDS = {"stable": "stays stable", "negative": "goes negative", "unstable": "is unstable"}
    others = ", ".join(f"{m} {WORDS[status[m]]}" for m in ("Heun", "RK4"))
    if stability_num > STABILITY_LIMIT["Euler"]:
        first_step_text = f"{first_step:.3g}".replace("-", "−")
        st.error(
            f"**λ·Δt = {minus(stability_num)} at t = 0 is above Euler's limit of 2.** The first Euler step gives "
            f"$C_A = C_{{A0}}(1 - k C_{{A0}} Δt)$ = {first_step_text} mol/L, which is negative, and from there "
            f"$-k C_A^2$ keeps pushing it down without bound. At this step size {others}. "
            f"Keep Δt below {2.0 / lambda_max:.3g} min."
        )
    elif stability_num > 1.0:
        exact_step = float(analytical_solution(np.array([dt]), C_A0, k_T, order)[0])
        st.warning(
            f"**Coarse step: λ·Δt = {stability_num:.2f} at t = 0.** Euler stays positive here and does not "
            f"oscillate, because λ = 2k$C_A$ falls as A is consumed, but its first step removes "
            f"{(1.0 - first_step / C_A0) * 100:.0f}% of A where the exact solution removes "
            f"{(1.0 - exact_step / C_A0) * 100:.0f}%. Expect a large Euler error."
        )

# ---------------------------------------------------------
# 5. PLOTS AND TABLES
# ---------------------------------------------------------
# Series colours were checked for colour-blind separation; each method also has its
# own marker shape and dash pattern so identity never depends on colour alone.
STYLE = {
    "Exact": dict(color=INK),
    "Euler": dict(color="#D97706", symbol="circle", dash="dash"),
    "Heun": dict(color="#0D9488", symbol="square", dash="dot"),
    "RK4": dict(color="#B91C1C", symbol="diamond", dash="dashdot"),
}
SHOW_MARKERS = n_steps <= 60   # beyond that, markers merge into a thick band
PLOT_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def base_figure(x_title: str, y_title: str) -> go.Figure:
    """Empty figure with the shared look: white surface, light grid, legend above the plot."""
    fig = go.Figure()
    axis = dict(
        showline=True, linecolor="#AEB6C2", linewidth=1, ticks="outside", tickcolor="#AEB6C2",
        gridcolor="#E9ECF1", gridwidth=1, zeroline=True, zerolinecolor="#AEB6C2", zerolinewidth=1,
        title_font=dict(size=14, color=INK), tickfont=dict(size=13, color=MUTED), automargin=True,
    )
    fig.update_layout(
        font=dict(family=FONT, size=14, color=INK),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        xaxis=dict(title=x_title, **axis), yaxis=dict(title=y_title, **axis),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=RULE, font=dict(family=FONT, size=13, color=INK)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=13.5)),
        margin=dict(l=70, r=24, t=40, b=58), height=400,
    )
    return fig


def add_exact(fig: go.Figure, y_fine: np.ndarray, hover: str):
    fig.add_trace(go.Scatter(
        x=t_fine, y=y_fine, mode="lines", name="Exact",
        line=dict(color=STYLE["Exact"]["color"], width=2.5),
        hovertemplate=hover,
    ))


def add_methods(fig: go.Figure, series: dict, hover: str):
    """One trace per numerical method. Markers at the step points when there are few enough steps."""
    for name, y in series.items():
        s = STYLE[name]
        fig.add_trace(go.Scatter(
            x=t_vals, y=y, name=name,
            mode="lines+markers" if SHOW_MARKERS else "lines",
            line=dict(color=s["color"], width=1.5 if SHOW_MARKERS else 2, dash=None if SHOW_MARKERS else s["dash"]),
            marker=dict(color=s["color"], size=9, symbol=s["symbol"], line=dict(color="#FFFFFF", width=1.5)),
            hovertemplate=hover,
        ))


def limit_y_axis(fig: go.Figure, series: dict, low: float, high: float) -> bool:
    """Keep the physical range readable when an unstable method runs away.

    If any curve leaves [low, high] the y-axis is fixed to that window and True
    is returned. The data are not altered, only the view.
    """
    lo = min(float(np.nanmin(y)) for y in series.values())
    hi = max(float(np.nanmax(y)) for y in series.values())
    if lo >= low and hi <= high:
        return False
    lo, hi = max(lo, low), min(hi, high)
    pad = 0.04 * (hi - lo)
    fig.update_yaxes(range=[lo - pad, hi + pad])
    return True


# ---------------------------------------------------------
# 5a. LIVE REACTOR VIEWS (2D AND 3D)
# ---------------------------------------------------------
# Two animated tanks drawn in the browser. Python does all the numerics: the
# concentration profiles computed above are handed to each page as JSON, and the
# JavaScript below only draws them (it never integrates the ODE).
REACTOR_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; color: #111827; background: #FFFFFF; }
  .wrap { display: flex; gap: 18px; align-items: stretch; }
  .tank-panel { flex: 0 0 44%; min-width: 0; border: 1px solid #E5E7EB; border-radius: 12px; padding: 8px 8px 4px 8px; }
  .side-panel { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 12px; }
  canvas { display: block; width: 100%; }
  #tank { height: 400px; }
  #curve { height: 262px; }
  .readouts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .tile { border: 1px solid #E5E7EB; border-top: 4px solid #B91C1C; border-radius: 10px; padding: 8px 10px; min-width: 0; }
  .tile:nth-child(2) { border-top-color: #0D9488; } .tile:nth-child(3) { border-top-color: #D97706; } .tile:nth-child(4) { border-top-color: #2563EB; }
  .tile .lab { font-size: 12.5px; font-weight: 600; color: #4B5563; }
  .tile .val { font-family: 'JetBrains Mono', monospace; font-size: 19px; font-weight: 700; white-space: nowrap; }
  .tile .unit { font-size: 12px; color: #4B5563; }
  .curve-panel { border: 1px solid #E5E7EB; border-radius: 12px; padding: 8px; flex: 1 1 auto; }
  .banner { display: none; margin-top: 6px; padding: 7px 10px; border-radius: 6px; background: #FCE4E4; color: #9A1418; font-size: 13.5px; font-weight: 600; }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin-top: 12px; padding: 10px 12px;
              border-radius: 12px; background: linear-gradient(135deg, #1E1B18 0%, #3B0D11 55%, #7F1D1D 100%); color: #F9FAFB; }
  button { font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; border-radius: 8px; padding: 7px 14px;
           border: 1px solid rgba(245,158,11,0.6); background: transparent; color: #FDE68A; }
  button.primary { background: #F59E0B; color: #1E1B18; border-color: #F59E0B; min-width: 86px; }
  button[aria-pressed="true"] { background: #FDE68A; color: #1E1B18; border-color: #FDE68A; }
  button:focus-visible, input:focus-visible, select:focus-visible { outline: 3px solid #FFFFFF; outline-offset: 2px; }
  .group { display: flex; align-items: center; gap: 6px; }
  .group .glab { font-size: 13px; color: #E5E7EB; margin-right: 2px; }
  input[type=range] { flex: 1 1 180px; min-width: 140px; accent-color: #F59E0B; }
  select { font: inherit; font-size: 14px; padding: 6px 8px; border-radius: 8px; border: 1px solid rgba(245,158,11,0.6); background: #3B0D11; color: #FDE68A; }
  @media (max-width: 760px) {
    .wrap { flex-direction: column; } .tank-panel { flex: 1 1 auto; } .readouts { grid-template-columns: repeat(2, 1fr); }
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="tank-panel">
    <canvas id="tank" role="img" aria-label="Animated batch reactor: particles of A turn into B as conversion rises"></canvas>
    <div class="banner" id="banner"></div>
  </div>
  <div class="side-panel">
    <div class="readouts">
      <div class="tile"><div class="lab">Time</div><div class="val" id="r_t">0.0</div><div class="unit">min</div></div>
      <div class="tile"><div class="lab">Concentration</div><div class="val" id="r_c">0</div><div class="unit">C<sub>A</sub>, mol/L</div></div>
      <div class="tile"><div class="lab">Conversion</div><div class="val" id="r_x">0</div><div class="unit">X<sub>A</sub>, %</div></div>
      <div class="tile"><div class="lab">Reaction rate</div><div class="val" id="r_r">0</div><div class="unit">−r<sub>A</sub>, mol/(L·min)</div></div>
    </div>
    <div class="curve-panel"><canvas id="curve" role="img" aria-label="Concentration against time with a marker at the current time"></canvas></div>
  </div>
</div>
<div class="controls">
  <button class="primary" id="play">Play</button>
  <button id="restart">Restart</button>
  <input type="range" id="scrub" min="0" max="1000" value="0" aria-label="Reaction time">
  <div class="group"><span class="glab">Speed</span>
    <select id="speed" aria-label="Playback speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option><option value="4">4×</option></select>
  </div>
  <div class="group" id="sources"><span class="glab">Follow</span></div>
</div>

<script>
// ---------------------------------------------------------------------------
// Everything numerical arrives from Python in DATA. This script only DRAWS it:
// it never integrates the ODE. Between two solver time points the value is
// linearly interpolated so the motion is smooth.
// ---------------------------------------------------------------------------
const DATA = __PAYLOAD__;
const SRC_COLOR = { Exact: "#111827", Euler: "#D97706", Heun: "#0D9488", RK4: "#B91C1C" };
const COL_A = "#B91C1C", COL_B = "#2563EB";
const N_PARTICLES = 240;
const RUN_SECONDS = 14;                       // length of a full run at 1x speed

const state = { tau: 0, playing: false, speed: 1, source: "Exact", angle: 0, last: null };
window.__reactor = state;                     // exposed for testing

// ---- value of a series at time tau (null once the method has diverged)
function valueAt(series, tau) {
  const t = series.t, c = series.C;
  let lo = 0, hi = t.length - 1;
  if (tau >= t[hi]) return c[hi];
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (t[mid] <= tau) lo = mid; else hi = mid; }
  if (c[lo] === null || c[hi] === null) return null;
  const w = (tau - t[lo]) / (t[hi] - t[lo]);
  return c[lo] + w * (c[hi] - c[lo]);
}
function current() {
  const C = valueAt(DATA.series[state.source], state.tau);
  if (C === null) return { C: null, X: null, rate: null };
  return { C: C, X: 1 - C / DATA.C0, rate: DATA.k * Math.pow(C, DATA.order) };
}

// ---- particles: each has a fixed threshold; it shows as B once conversion passes it,
//      so the fraction of B particles always equals the computed conversion
function seeded(seed) { return function () { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; }; }
const rnd = seeded(20261209);
const order = Array.from({ length: N_PARTICLES }, (_, i) => i);
for (let i = N_PARTICLES - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
const particles = order.map(rank => ({ x: rnd(), y: rnd(), u: (rank + 0.5) / N_PARTICLES }));
function countB(X) { if (X === null) return null; let n = 0; for (const p of particles) if (X > p.u) n++; return n; }
window.__countB = () => countB(current().X);

function moveParticles(dtSec) {
  // two circulation loops, as a stirrer produces in a tank, plus a little random jitter;
  // faster at higher temperature (illustrative only)
  const stir = 0.16 * Math.sqrt(DATA.T / 300) * state.speed;
  for (const p of particles) {
    const vx = Math.sin(2 * Math.PI * p.x) * Math.cos(Math.PI * p.y) * 0.5;
    const vy = -2 * Math.cos(2 * Math.PI * p.x) * Math.sin(Math.PI * p.y) * 0.5;
    p.x += (vx * stir + (Math.random() - 0.5) * 0.5 * stir) * dtSec;
    p.y += (vy * stir + (Math.random() - 0.5) * 0.5 * stir) * dtSec;
    if (p.x < 0.02) p.x = 0.02 + Math.random() * 0.02; if (p.x > 0.98) p.x = 0.98 - Math.random() * 0.02;
    if (p.y < 0.02) p.y = 0.02 + Math.random() * 0.02; if (p.y > 0.98) p.y = 0.98 - Math.random() * 0.02;
  }
}

// ---- canvas helpers
function setup(canvas) {
  const dpr = window.devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
  const ctx = canvas.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
  return [ctx, w, h];
}
const FONT = "'Inter', 'Segoe UI', Helvetica, Arial, sans-serif";
function jacketColor(T) {                    // blue (cold) through purple to red (hot) over the slider range 270-450 K
  const f = Math.min(1, Math.max(0, (T - 270) / 180));
  return "hsl(" + Math.round(215 + f * 145) + ", 72%, 50%)";
}
function vesselPath(ctx, x0, x1, y0, y1, r) {
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0, y1 - r); ctx.quadraticCurveTo(x0, y1, x0 + r, y1);
  ctx.lineTo(x1 - r, y1); ctx.quadraticCurveTo(x1, y1, x1, y1 - r); ctx.lineTo(x1, y0); ctx.closePath();
}

function drawTank(cur) {
  const [ctx, W, H] = setup(document.getElementById("tank"));
  const x0 = W * 0.17, x1 = W * 0.83, y0 = 62, y1 = H - 62, r = 44, yl = y0 + 0.16 * (y1 - y0);
  const bad = cur.C === null || cur.X > 1 + 1e-9 || cur.X < -1e-9;

  // heating / cooling jacket
  ctx.fillStyle = jacketColor(DATA.T); ctx.globalAlpha = 0.9;
  vesselPath(ctx, x0 - 13, x1 + 13, yl + 6, y1 + 13, r + 12); ctx.fill(); ctx.globalAlpha = 1;
  // vessel and liquid
  vesselPath(ctx, x0, x1, y0, y1, r); ctx.fillStyle = "#FFFFFF"; ctx.fill();
  ctx.save(); vesselPath(ctx, x0, x1, y0, y1, r); ctx.clip();
  ctx.fillStyle = bad ? "#FDECEC" : "#F3F6FB"; ctx.fillRect(x0, yl, x1 - x0, y1 - yl);
  ctx.strokeStyle = "#9CA3AF"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x0, yl); ctx.lineTo(x1, yl); ctx.stroke();
  // particles: A = circle, B = square, so the two never rely on colour alone
  const X = cur.X === null ? state.lastX : Math.min(1, Math.max(0, cur.X));
  if (cur.X !== null) state.lastX = X;
  const px0 = x0 + 7, pw = x1 - x0 - 14, py0 = yl + 7, ph = y1 - yl - 14;
  for (const p of particles) {
    const px = px0 + p.x * pw, py = py0 + p.y * ph;
    if (X > p.u) { ctx.fillStyle = COL_B; ctx.fillRect(px - 3.4, py - 3.4, 6.8, 6.8); }
    else { ctx.fillStyle = COL_A; ctx.beginPath(); ctx.arc(px, py, 3.7, 0, 2 * Math.PI); ctx.fill(); }
  }
  ctx.restore();
  vesselPath(ctx, x0, x1, y0, y1, r); ctx.strokeStyle = "#111827"; ctx.lineWidth = 2.2; ctx.stroke();
  // stirrer: shaft, motor and a two-blade impeller whose apparent width follows the rotation angle
  const cx = (x0 + x1) / 2, yi = y1 - 0.30 * (y1 - yl), bw = (x1 - x0) * 0.2 * Math.cos(state.angle);
  ctx.strokeStyle = "#374151"; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(cx, y0 - 22); ctx.lineTo(cx, yi); ctx.stroke();
  ctx.fillStyle = "#374151"; ctx.fillRect(cx - bw, yi - 7, 2 * bw, 14);
  ctx.fillStyle = "#3B0D11"; ctx.fillRect(cx - 22, y0 - 44, 44, 24);
  ctx.strokeStyle = "#111827"; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x0 - 8, y0); ctx.lineTo(x1 + 8, y0); ctx.stroke();

  // labels
  ctx.fillStyle = "#111827"; ctx.font = "600 13.5px " + FONT; ctx.textAlign = "left";
  ctx.fillText("Batch reactor, " + (DATA.order === 1 ? "A → B" : "2A → B"), 6, 18);
  ctx.font = "500 12.5px " + FONT; ctx.fillStyle = "#4B5563";
  ctx.fillText("Jacket " + DATA.T.toFixed(0) + " K", 6, 36);
  ctx.fillStyle = jacketColor(DATA.T); ctx.fillRect(6 + ctx.measureText("Jacket " + DATA.T.toFixed(0) + " K").width + 6, 26, 12, 12);
  // legend with live counts
  const nB = countB(X), nA = N_PARTICLES - nB, ly = H - 22;
  ctx.font = "600 13px " + FONT; ctx.textAlign = "left";
  ctx.fillStyle = COL_A; ctx.beginPath(); ctx.arc(14, ly - 4, 5, 0, 2 * Math.PI); ctx.fill();
  ctx.fillStyle = "#111827"; ctx.fillText("A unreacted: " + nA, 25, ly);
  const off = W / 2 + 4;
  ctx.fillStyle = COL_B; ctx.fillRect(off, ly - 9, 10, 10);
  ctx.fillStyle = "#111827"; ctx.fillText("B formed: " + nB, off + 16, ly);

  const banner = document.getElementById("banner");
  if (cur.C === null) { banner.style.display = "block"; banner.textContent = "✕ " + state.source + " has diverged at this step size. No physical state to show."; }
  else if (bad) { banner.style.display = "block"; banner.textContent = "✕ Non-physical result from " + state.source + ": C_A = " + cur.C.toFixed(3) + " mol/L is outside 0 to C_A0."; }
  else banner.style.display = "none";
}

function niceTicks(lo, hi, n) {
  const span = hi - lo, raw = span / n, mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => span / s <= n) || 10 * mag;
  const out = []; for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(Math.abs(v) < 1e-12 ? 0 : v);
  return out;
}
function drawCurve(cur) {
  const [ctx, W, H] = setup(document.getElementById("curve"));
  const L = 52, R = 14, T = 26, B = 38, sel = DATA.series[state.source], ex = DATA.series.Exact;
  const vals = sel.C.filter(v => v !== null);
  const lo = Math.max(Math.min(0, Math.min(...vals)), -1.5 * DATA.C0), hi = Math.min(Math.max(DATA.C0, Math.max(...vals)), 2.5 * DATA.C0) * 1.06;
  const X = t => L + (t / DATA.tEnd) * (W - L - R), Y = c => T + (hi - c) / (hi - lo) * (H - T - B);
  ctx.font = "12px " + FONT; ctx.lineWidth = 1;
  for (const v of niceTicks(lo, hi, 5)) {
    ctx.strokeStyle = v === 0 ? "#9CA3AF" : "#E5E7EB"; ctx.beginPath(); ctx.moveTo(L, Y(v)); ctx.lineTo(W - R, Y(v)); ctx.stroke();
    ctx.fillStyle = "#4B5563"; ctx.textAlign = "right"; ctx.fillText(+v.toFixed(3), L - 7, Y(v) + 4);
  }
  for (const v of niceTicks(0, DATA.tEnd, 6)) { ctx.fillStyle = "#4B5563"; ctx.textAlign = "center"; ctx.fillText(+v.toFixed(2), X(v), H - B + 17); }
  ctx.strokeStyle = "#9CA3AF"; ctx.beginPath(); ctx.moveTo(L, T); ctx.lineTo(L, H - B); ctx.lineTo(W - R, H - B); ctx.stroke();
  ctx.fillStyle = "#111827"; ctx.font = "500 12.5px " + FONT; ctx.textAlign = "center"; ctx.fillText("Time t (min)", (L + W - R) / 2, H - 5);
  ctx.textAlign = "left"; ctx.fillText("C", 4, 14); const cw = ctx.measureText("C").width;
  ctx.font = "500 9.5px " + FONT; ctx.fillText("A", 4 + cw, 17); const aw = ctx.measureText("A").width;
  ctx.font = "500 12.5px " + FONT; ctx.fillText(" (mol/L)", 4 + cw + aw, 14);

  function line(series, color, width, markers) {
    ctx.save(); ctx.beginPath(); ctx.rect(L, T - 4, W - L - R, H - T - B + 8); ctx.clip();
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); let pen = false;
    for (let i = 0; i < series.t.length; i++) { if (series.C[i] === null) break; const x = X(series.t[i]), y = Y(series.C[i]); if (pen) ctx.lineTo(x, y); else { ctx.moveTo(x, y); pen = true; } }
    ctx.stroke();
    if (markers) for (let i = 0; i < series.t.length; i++) { if (series.C[i] === null) break;
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(X(series.t[i]), Y(series.C[i]), 3.6, 0, 2 * Math.PI); ctx.fill(); ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 1.2; ctx.stroke(); }
    ctx.restore();
  }
  line(ex, SRC_COLOR.Exact, state.source === "Exact" ? 2.4 : 1.6, false);
  if (state.source !== "Exact") line(sel, SRC_COLOR[state.source], 1.6, sel.t.length <= 61);
  // legend
  ctx.font = "600 12.5px " + FONT; ctx.textAlign = "right"; let lx = W - R;
  const items = state.source === "Exact" ? ["Exact"] : [state.source, "Exact"];
  for (const name of items) { ctx.fillStyle = "#111827"; ctx.fillText(name, lx, 14); lx -= ctx.measureText(name).width + 6;
    ctx.strokeStyle = SRC_COLOR[name]; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(lx - 18, 10); ctx.lineTo(lx, 10); ctx.stroke(); lx -= 32; }
  // marker at the current time
  const xm = X(state.tau); ctx.strokeStyle = "#7F1D1D"; ctx.lineWidth = 1.2; ctx.setLineDash([4, 3]); ctx.beginPath(); ctx.moveTo(xm, T); ctx.lineTo(xm, H - B); ctx.stroke(); ctx.setLineDash([]);
  if (cur.C !== null) { const ym = Math.min(H - B + 4, Math.max(T - 4, Y(cur.C)));
    ctx.fillStyle = "#F59E0B"; ctx.strokeStyle = "#7F1D1D"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(xm, ym, 6, 0, 2 * Math.PI); ctx.fill(); ctx.stroke(); }
}

function sig(v, n) { return v === null ? "diverged" : (Math.abs(v) >= 1000 || (Math.abs(v) < 0.001 && v !== 0) ? v.toExponential(2) : (+v.toPrecision(n)).toString()).replace("-", "−"); }
function render() {
  const cur = current();
  drawTank(cur); drawCurve(cur);
  document.getElementById("r_t").textContent = state.tau.toFixed(DATA.tEnd >= 50 ? 1 : 2);
  document.getElementById("r_c").textContent = sig(cur.C, 4);
  document.getElementById("r_x").textContent = cur.X === null ? "diverged" : (cur.X * 100).toFixed(1).replace("-", "−");
  document.getElementById("r_r").textContent = sig(cur.rate, 3);
  document.getElementById("scrub").value = Math.round(1000 * state.tau / DATA.tEnd);
}

// ---- animation loop: advances time only while playing
function frame(now) {
  if (state.playing) {
    const dt = state.last === null ? 0 : Math.min(0.05, (now - state.last) / 1000);
    state.tau += dt * state.speed * DATA.tEnd / RUN_SECONDS;
    state.angle += dt * state.speed * 7;
    moveParticles(dt);
    if (state.tau >= DATA.tEnd) { state.tau = DATA.tEnd; setPlaying(false); }
    render();
  }
  state.last = now; requestAnimationFrame(frame);
}
function setPlaying(on) {
  state.playing = on; state.last = null;
  document.getElementById("play").textContent = on ? "Pause" : (state.tau >= DATA.tEnd ? "Replay" : "Play");
}
document.getElementById("play").addEventListener("click", () => { if (!state.playing && state.tau >= DATA.tEnd) state.tau = 0; setPlaying(!state.playing); render(); });
document.getElementById("restart").addEventListener("click", () => { state.tau = 0; setPlaying(false); render(); });
document.getElementById("scrub").addEventListener("input", e => { state.tau = DATA.tEnd * e.target.value / 1000; setPlaying(false); render(); });
document.getElementById("speed").addEventListener("change", e => { state.speed = parseFloat(e.target.value); });
const srcBox = document.getElementById("sources");
for (const name of ["Exact", "Euler", "Heun", "RK4"]) {
  const b = document.createElement("button"); b.textContent = name; b.setAttribute("aria-pressed", name === state.source);
  b.addEventListener("click", () => { state.source = name; for (const o of srcBox.querySelectorAll("button")) o.setAttribute("aria-pressed", o.textContent === name); render(); });
  srcBox.appendChild(b);
}
window.addEventListener("resize", render);
if (document.fonts && document.fonts.ready) document.fonts.ready.then(render);
render();
// start playing unless the viewer has asked their device for reduced motion
if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) setPlaying(true);
requestAnimationFrame(frame);
</script>
</body>
</html>
"""

# The 3D view uses the three.js library, loaded from a public CDN by the viewer's browser.
REACTOR_3D_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif; color: #111827; background: #FFFFFF; }
  .wrap { display: flex; gap: 16px; align-items: stretch; }
  .stage { position: relative; flex: 1 1 0; min-width: 0; height: 520px; border: 1px solid #E5E7EB; border-radius: 12px; overflow: hidden;
           background: radial-gradient(ellipse at 50% 35%, #FFFFFF 0%, #F3F4F6 70%, #E5E7EB 100%); }
  #view { display: block; width: 100%; height: 100%; cursor: grab; touch-action: pan-y; }
  #view.dragging { cursor: grabbing; }
  .overlay { position: absolute; pointer-events: none; }
  .title { left: 14px; top: 12px; font-size: 14px; font-weight: 600; }
  .title .sub { font-size: 12.5px; font-weight: 500; color: #4B5563; margin-top: 3px; display: flex; align-items: center; gap: 6px; }
  .swatch { display: inline-block; width: 12px; height: 12px; border-radius: 2px; }
  .hint { right: 14px; top: 12px; font-size: 12.5px; color: #4B5563; }
  .legend { left: 14px; bottom: 12px; font-size: 13.5px; font-weight: 600; display: flex; gap: 20px; }
  .legend span { display: inline-flex; align-items: center; gap: 7px; }
  .dotA { width: 12px; height: 12px; border-radius: 50%; background: #B91C1C; display: inline-block; }
  .boxB { width: 11px; height: 11px; background: #2563EB; display: inline-block; }
  .banner { display: none; left: 14px; right: 14px; bottom: 44px; padding: 7px 10px; border-radius: 6px; background: #FCE4E4; color: #9A1418; font-size: 13.5px; font-weight: 600; }
  .fail { display: none; left: 0; right: 0; top: 45%; text-align: center; font-size: 14px; color: #4B5563; padding: 0 20px; }
  .tiles { flex: 0 0 200px; display: flex; flex-direction: column; gap: 10px; }
  .tile { border: 1px solid #E5E7EB; border-top: 4px solid #B91C1C; border-radius: 10px; padding: 9px 12px; flex: 1 1 0; display: flex; flex-direction: column; justify-content: center; min-width: 0; }
  .tile:nth-child(2) { border-top-color: #0D9488; } .tile:nth-child(3) { border-top-color: #D97706; } .tile:nth-child(4) { border-top-color: #2563EB; }
  .tile .lab { font-size: 12.5px; font-weight: 600; color: #4B5563; }
  .tile .val { font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 700; white-space: nowrap; }
  .tile .unit { font-size: 12px; color: #4B5563; }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin-top: 12px; padding: 10px 12px;
              border-radius: 12px; background: linear-gradient(135deg, #1E1B18 0%, #3B0D11 55%, #7F1D1D 100%); color: #F9FAFB; }
  button { font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; border-radius: 8px; padding: 7px 14px;
           border: 1px solid rgba(245,158,11,0.6); background: transparent; color: #FDE68A; }
  button.primary { background: #F59E0B; color: #1E1B18; border-color: #F59E0B; min-width: 86px; }
  button[aria-pressed="true"] { background: #FDE68A; color: #1E1B18; border-color: #FDE68A; }
  button:focus-visible, input:focus-visible, select:focus-visible { outline: 3px solid #FFFFFF; outline-offset: 2px; }
  .group { display: flex; align-items: center; gap: 6px; }
  .group .glab { font-size: 13px; color: #E5E7EB; margin-right: 2px; }
  input[type=range] { flex: 1 1 160px; min-width: 130px; accent-color: #F59E0B; }
  select { font: inherit; font-size: 14px; padding: 6px 8px; border-radius: 8px; border: 1px solid rgba(245,158,11,0.6); background: #3B0D11; color: #FDE68A; }
  @media (max-width: 760px) {
    .wrap { flex-direction: column; } .stage { flex: none; height: 440px; }
    .tiles { flex: none; display: grid; grid-template-columns: repeat(2, 1fr); } .hint { display: none; }
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="stage">
    <canvas id="view" role="img" aria-label="Three-dimensional batch reactor: spheres of A turn into cubes of B as conversion rises. Drag to rotate."></canvas>
    <div class="overlay title"><div id="ttl"></div><div class="sub"><span id="jlab"></span><span class="swatch" id="jsw"></span></div></div>
    <div class="overlay hint">Drag to rotate</div>
    <div class="overlay banner" id="banner"></div>
    <div class="overlay legend"><span><i class="dotA"></i><span id="nA"></span></span><span><i class="boxB"></i><span id="nB"></span></span></div>
    <div class="overlay fail" id="fail">The 3D view could not start. It needs WebGL and an internet connection to load the three.js library. The 2D Live reactor tab shows the same run.</div>
  </div>
  <div class="tiles">
    <div class="tile"><div class="lab">Time</div><div class="val" id="r_t">0.0</div><div class="unit">min</div></div>
    <div class="tile"><div class="lab">Concentration</div><div class="val" id="r_c">0</div><div class="unit">C<sub>A</sub>, mol/L</div></div>
    <div class="tile"><div class="lab">Conversion</div><div class="val" id="r_x">0</div><div class="unit">X<sub>A</sub>, %</div></div>
    <div class="tile"><div class="lab">Reaction rate</div><div class="val" id="r_r">0</div><div class="unit">−r<sub>A</sub>, mol/(L·min)</div></div>
  </div>
</div>
<div class="controls">
  <button class="primary" id="play">Play</button>
  <button id="restart">Restart</button>
  <input type="range" id="scrub" min="0" max="1000" value="0" aria-label="Reaction time">
  <div class="group"><span class="glab">Speed</span>
    <select id="speed" aria-label="Playback speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option><option value="4">4×</option></select>
  </div>
  <div class="group" id="sources"><span class="glab">Follow</span></div>
  <button id="resetview">Reset view</button>
</div>

<script>
  // if the 3D library or WebGL is unavailable, say so instead of showing an empty box
  setTimeout(function () { if (!window.__reactor3d) document.getElementById("fail").style.display = "block"; }, 7000);
</script>
<script type="module">
// ---------------------------------------------------------------------------
// Everything numerical arrives from Python in DATA. This script only DRAWS it
// in 3D with the three.js library: it never integrates the ODE. Between two
// solver time points the value is linearly interpolated so the motion is smooth.
// ---------------------------------------------------------------------------
import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js";

const DATA = __PAYLOAD__;
const N_PARTICLES = 300;
const RUN_SECONDS = 14;                        // length of a full run at 1x speed
const R = 1.0, H = 2.0, LEVEL = 1.55, DISH = 0.36, IMPELLER_Y = 0.42;   // vessel geometry (arbitrary units)

const state = { tau: 0, playing: false, speed: 1, source: "Exact", last: null, started: false, lastX: 0,
                az: 0.7, pol: 1.18, autoRotate: true };

// ---- value of a series at time tau (null once the method has diverged)
function valueAt(series, tau) {
  const t = series.t, c = series.C;
  let lo = 0, hi = t.length - 1;
  if (tau >= t[hi]) return c[hi];
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (t[mid] <= tau) lo = mid; else hi = mid; }
  if (c[lo] === null || c[hi] === null) return null;
  const w = (tau - t[lo]) / (t[hi] - t[lo]);
  return c[lo] + w * (c[hi] - c[lo]);
}
function current() {
  const C = valueAt(DATA.series[state.source], state.tau);
  if (C === null) return { C: null, X: null, rate: null };
  return { C: C, X: 1 - C / DATA.C0, rate: DATA.k * Math.pow(C, DATA.order) };
}

// ---- particles: each has a fixed threshold; it shows as B once conversion passes it,
//      so the fraction of B particles always equals the computed conversion
function seeded(seed) { return function () { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; }; }
const rnd = seeded(20261209);
const rank = Array.from({ length: N_PARTICLES }, (_, i) => i);
for (let i = N_PARTICLES - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [rank[i], rank[j]] = [rank[j], rank[i]]; }
// position in cylinder coordinates: q = (radius fraction) squared, th = angle, v = height fraction.
// Working in q instead of radius keeps the particles evenly spread through the volume.
const particles = rank.map(k => ({ q: rnd(), th: rnd() * 2 * Math.PI, v: rnd(), u: (k + 0.5) / N_PARTICLES, spin: rnd() * 6.28 }));
function countB(X) { let n = 0; for (const p of particles) if (X > p.u) n++; return n; }

function moveParticles(dt) {
  // swirl around the shaft (fastest at impeller height) plus one circulation loop
  // down the centre and up the wall, plus a little random jitter. Illustrative only.
  const stir = 0.55 * Math.sqrt(DATA.T / 300) * state.speed;
  const reflect = x => (x < 0 ? -x : (x > 1 ? 2 - x : x));       // bounce off the walls
  for (const p of particles) {
    const swirl = 0.5 + 1.6 * Math.exp(-Math.pow((p.v - 0.28) / 0.3, 2));
    p.th += swirl * stir * dt * (1.15 - 0.6 * p.q);
    p.q = reflect(p.q + (-Math.sin(Math.PI * p.q) * Math.cos(Math.PI * p.v) * 0.20 * stir + (Math.random() - 0.5) * 0.9 * stir) * dt);
    p.v = reflect(p.v + (Math.cos(Math.PI * p.q) * Math.sin(Math.PI * p.v) * 0.20 * stir + (Math.random() - 0.5) * 0.9 * stir) * dt);
    p.spin += dt * stir * 2;
  }
}
function particleXYZ(p, out) {
  const r = (0.06 + 0.94 * Math.sqrt(p.q)) * (R - 0.09);
  const floor = -DISH * 0.9 * Math.sqrt(Math.max(0, 1 - Math.pow(r / R, 2))) + 0.06;   // follow the dished bottom
  out.set(r * Math.cos(p.th), floor + p.v * (LEVEL - 0.06 - floor), r * Math.sin(p.th));
}

// ---- scene
const canvas = document.getElementById("view");
const renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 50);
const TARGET = new THREE.Vector3(0, 0.82, 0), DIST = 6.5;
scene.add(new THREE.HemisphereLight(0xffffff, 0xcfd4dc, 1.25));
const sun = new THREE.DirectionalLight(0xffffff, 2.0); sun.position.set(3.5, 6, 4.5); scene.add(sun);
const fill = new THREE.DirectionalLight(0xffffff, 0.6); fill.position.set(-4, 2, -3); scene.add(fill);

function jacketColor(T) {                     // blue (cold) through purple to red (hot) over the slider range 270-450 K
  const f = Math.min(1, Math.max(0, (T - 270) / 180));
  return new THREE.Color().setHSL((215 + f * 145) / 360, 0.72, 0.5);
}
const lowerHalf = (radius) => new THREE.SphereGeometry(radius, 48, 16, 0, 2 * Math.PI, Math.PI / 2, Math.PI / 2);
const glass = new THREE.MeshStandardMaterial({ color: 0xa9c7e8, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false, roughness: 0.15, metalness: 0.1 });
const steel = new THREE.MeshStandardMaterial({ color: 0x6b7280, roughness: 0.35, metalness: 0.75 });
const dark = new THREE.MeshStandardMaterial({ color: 0x3b0d11, roughness: 0.5, metalness: 0.3 });

// glass vessel: cylinder wall, dished bottom, steel rim
scene.add(new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 64, 1, true), glass).translateY(H / 2));
const dish = new THREE.Mesh(lowerHalf(R), glass); dish.scale.y = DISH; scene.add(dish);
const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.03, 12, 72), steel); rim.rotation.x = Math.PI / 2; rim.position.y = H; scene.add(rim);

// liquid: body, dished part and free surface
const liquidMat = new THREE.MeshStandardMaterial({ color: 0xbcd4f2, transparent: true, opacity: 0.20, depthWrite: false, roughness: 0.2 });
scene.add(new THREE.Mesh(new THREE.CylinderGeometry(R * 0.985, R * 0.985, LEVEL, 64, 1, true), liquidMat).translateY(LEVEL / 2));
const liquidDish = new THREE.Mesh(lowerHalf(R * 0.985), liquidMat); liquidDish.scale.y = DISH; scene.add(liquidDish);
const surfaceMat = new THREE.MeshStandardMaterial({ color: 0x9fc0ea, transparent: true, opacity: 0.34, side: THREE.DoubleSide, depthWrite: false, roughness: 0.1 });
const surface = new THREE.Mesh(new THREE.CircleGeometry(R * 0.985, 64), surfaceMat); surface.rotation.x = -Math.PI / 2; surface.position.y = LEVEL; scene.add(surface);

// heating / cooling jacket around the lower part, with inlet and outlet nozzles
const jcol = jacketColor(DATA.T);
const jacketMat = new THREE.MeshStandardMaterial({ color: jcol, transparent: true, opacity: 0.30, side: THREE.DoubleSide, depthWrite: false, roughness: 0.4 });
const JR = R + 0.13, JTOP = 1.30;
scene.add(new THREE.Mesh(new THREE.CylinderGeometry(JR, JR, JTOP, 64, 1, true), jacketMat).translateY(JTOP / 2));
const jacketDish = new THREE.Mesh(lowerHalf(JR), jacketMat); jacketDish.scale.y = DISH * 1.15; scene.add(jacketDish);
const jacketRim = new THREE.Mesh(new THREE.TorusGeometry(JR, 0.025, 10, 72), new THREE.MeshStandardMaterial({ color: jcol, roughness: 0.4 }));
jacketRim.rotation.x = Math.PI / 2; jacketRim.position.y = JTOP; scene.add(jacketRim);
for (const [y, side] of [[1.05, 1], [0.15, -1]]) {
  const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.38, 20), steel);
  nozzle.rotation.z = Math.PI / 2; nozzle.position.set(side * (JR + 0.17), y, 0); scene.add(nozzle);
}

// stirrer: motor, bridge, shaft and a four-blade impeller that turns
const bridge = new THREE.Mesh(new THREE.BoxGeometry(2 * R + 0.3, 0.07, 0.2), steel); bridge.position.y = H + 0.035; scene.add(bridge);
const motor = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.34, 0.36), dark); motor.position.y = H + 0.24; scene.add(motor);
const stirrer = new THREE.Group(); scene.add(stirrer);
const shaftLen = H + 0.07 - IMPELLER_Y;
stirrer.add(new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, shaftLen, 16), steel).translateY(IMPELLER_Y + shaftLen / 2));
stirrer.add(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.14, 20), steel).translateY(IMPELLER_Y));
for (let i = 0; i < 4; i++) {
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.17, 0.028), steel);
  const a = i * Math.PI / 2; blade.position.set(0.25 * Math.cos(a), IMPELLER_Y, -0.25 * Math.sin(a)); blade.rotation.y = a; stirrer.add(blade);
}
// four wall baffles, as in a real stirred tank
for (let i = 0; i < 4; i++) {
  const a = Math.PI / 4 + i * Math.PI / 2;
  const baffle = new THREE.Mesh(new THREE.BoxGeometry(0.13, 1.45, 0.02), steel);
  baffle.position.set(0.9 * Math.cos(a), 0.85, -0.9 * Math.sin(a)); baffle.rotation.y = a; scene.add(baffle);
}
// three legs and the floor
for (let i = 0; i < 3; i++) {
  const a = Math.PI / 6 + i * 2 * Math.PI / 3;
  const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.75, 12), steel);
  leg.position.set(1.0 * Math.cos(a), -0.42, 1.0 * Math.sin(a)); scene.add(leg);
}
const floorMesh = new THREE.Mesh(new THREE.CircleGeometry(1.75, 64), new THREE.MeshStandardMaterial({ color: 0xe5e7eb, roughness: 0.9 }));
floorMesh.rotation.x = -Math.PI / 2; floorMesh.position.y = -0.8; scene.add(floorMesh);

// particles: A = red sphere, B = blue cube, so the two never rely on colour alone
const meshA = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 14, 10), new THREE.MeshStandardMaterial({ color: 0xb91c1c, roughness: 0.35 }), N_PARTICLES);
const meshB = new THREE.InstancedMesh(new THREE.BoxGeometry(0.075, 0.075, 0.075), new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.35 }), N_PARTICLES);
meshA.frustumCulled = false; meshB.frustumCulled = false; scene.add(meshA); scene.add(meshB);
const dummy = new THREE.Object3D(), pos = new THREE.Vector3(), HIDE = new THREE.Matrix4().makeScale(0, 0, 0);

function placeParticles(X) {
  particles.forEach((p, i) => {
    particleXYZ(p, pos); dummy.position.copy(pos); dummy.rotation.set(p.spin, p.spin * 0.7, 0); dummy.updateMatrix();
    if (X > p.u) { meshB.setMatrixAt(i, dummy.matrix); meshA.setMatrixAt(i, HIDE); }
    else { meshA.setMatrixAt(i, dummy.matrix); meshB.setMatrixAt(i, HIDE); }
  });
  meshA.instanceMatrix.needsUpdate = true; meshB.instanceMatrix.needsUpdate = true;
}

// ---- drawing one frame
function sig(v, n) { return v === null ? "diverged" : (Math.abs(v) >= 1000 || (Math.abs(v) < 0.001 && v !== 0) ? v.toExponential(2) : (+v.toPrecision(n)).toString()).replace("-", "−"); }
function render() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (w === 0 || h === 0) return false;                         // tab not visible yet
  if (renderer.domElement.width !== Math.round(w * renderer.getPixelRatio()) || renderer.domElement.height !== Math.round(h * renderer.getPixelRatio())) {
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  const dist = DIST * Math.max(1, 0.95 / camera.aspect);        // step back on tall, narrow screens
  camera.position.set(TARGET.x + dist * Math.sin(state.pol) * Math.sin(state.az), TARGET.y + dist * Math.cos(state.pol), TARGET.z + dist * Math.sin(state.pol) * Math.cos(state.az));
  camera.lookAt(TARGET);

  const cur = current();
  const bad = cur.C === null || cur.X > 1 + 1e-9 || cur.X < -1e-9;
  const X = cur.X === null ? state.lastX : Math.min(1, Math.max(0, cur.X));
  state.lastX = X;
  placeParticles(X);
  liquidMat.color.set(bad ? 0xf3a6a6 : 0xbcd4f2); surfaceMat.color.set(bad ? 0xee8f8f : 0x9fc0ea);
  renderer.render(scene, camera);

  const nB = countB(X);
  document.getElementById("nA").textContent = "A unreacted: " + (N_PARTICLES - nB);
  document.getElementById("nB").textContent = "B formed: " + nB;
  document.getElementById("r_t").textContent = state.tau.toFixed(DATA.tEnd >= 50 ? 1 : 2);
  document.getElementById("r_c").textContent = sig(cur.C, 4);
  document.getElementById("r_x").textContent = cur.X === null ? "diverged" : (cur.X * 100).toFixed(1).replace("-", "−");
  document.getElementById("r_r").textContent = sig(cur.rate, 3);
  document.getElementById("scrub").value = Math.round(1000 * state.tau / DATA.tEnd);
  const banner = document.getElementById("banner");
  if (cur.C === null) { banner.style.display = "block"; banner.textContent = "✕ " + state.source + " has diverged at this step size. No physical state to show."; }
  else if (bad) { banner.style.display = "block"; banner.textContent = "✕ Non-physical result from " + state.source + ": C_A = " + cur.C.toFixed(3) + " mol/L is outside 0 to C_A0."; }
  else banner.style.display = "none";
  return true;
}

// ---- animation loop: reaction time advances only while playing
function frame(now) {
  const dt = state.last === null ? 0 : Math.min(0.05, (now - state.last) / 1000);
  state.last = now;
  const visible = canvas.clientWidth > 0;
  if (visible && !state.started) {                              // first time the tab is opened
    state.started = true;
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) setPlaying(true);
    render();
  }
  if (visible && state.playing) {
    state.tau += dt * state.speed * DATA.tEnd / RUN_SECONDS;
    stirrer.rotation.y += dt * state.speed * 5;
    if (state.autoRotate) state.az += dt * 0.12;
    moveParticles(dt);
    if (state.tau >= DATA.tEnd) { state.tau = DATA.tEnd; setPlaying(false); }
    render();
  }
  requestAnimationFrame(frame);
}
function setPlaying(on) {
  state.playing = on;
  document.getElementById("play").textContent = on ? "Pause" : (state.tau >= DATA.tEnd ? "Replay" : "Play");
}

// ---- controls
document.getElementById("play").addEventListener("click", () => { if (!state.playing && state.tau >= DATA.tEnd) state.tau = 0; setPlaying(!state.playing); render(); });
document.getElementById("restart").addEventListener("click", () => { state.tau = 0; setPlaying(false); render(); });
document.getElementById("scrub").addEventListener("input", e => { state.tau = DATA.tEnd * e.target.value / 1000; setPlaying(false); render(); });
document.getElementById("speed").addEventListener("change", e => { state.speed = parseFloat(e.target.value); });
document.getElementById("resetview").addEventListener("click", () => { state.az = 0.7; state.pol = 1.18; state.autoRotate = true; render(); });
const srcBox = document.getElementById("sources");
for (const name of ["Exact", "Euler", "Heun", "RK4"]) {
  const b = document.createElement("button"); b.textContent = name; b.setAttribute("aria-pressed", name === state.source);
  b.addEventListener("click", () => { state.source = name; for (const o of srcBox.querySelectorAll("button")) o.setAttribute("aria-pressed", o.textContent === name); render(); });
  srcBox.appendChild(b);
}
// drag to rotate the camera around the vessel
let drag = null;
canvas.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); canvas.classList.add("dragging"); state.autoRotate = false; });
canvas.addEventListener("pointermove", e => {
  if (!drag) return;
  state.az -= (e.clientX - drag.x) * 0.008;
  state.pol = Math.min(1.5, Math.max(0.35, state.pol - (e.clientY - drag.y) * 0.006));
  drag = { x: e.clientX, y: e.clientY }; render();
});
for (const ev of ["pointerup", "pointercancel"]) canvas.addEventListener(ev, () => { drag = null; canvas.classList.remove("dragging"); });
window.addEventListener("resize", render);

document.getElementById("ttl").textContent = "Batch reactor, " + (DATA.order === 1 ? "A → B" : "2A → B");
document.getElementById("jlab").textContent = "Jacket " + DATA.T.toFixed(0) + " K";
document.getElementById("jsw").style.background = "#" + jcol.getHexString();

window.__reactor3d = { state: state, current: current, countB: () => countB(Math.min(1, Math.max(0, current().X))), render: render, N: N_PARTICLES };
render();
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def json_list(values) -> list:
    """Plain Python list for JSON; values after a divergence (NaN) become null."""
    return [float(v) if np.isfinite(v) else None for v in values]


def show_reactor(template: str, fallback_height: int):
    """Send the computed profiles to an animated reactor page and display it."""
    payload = {
        "C0": C_A0, "k": k_T, "order": order, "T": T, "tEnd": t_end,
        "series": {
            "Exact": {"t": json_list(t_fine), "C": json_list(C_exact_fine)},
            "Euler": {"t": json_list(t_vals), "C": json_list(C_euler)},
            "Heun": {"t": json_list(t_vals), "C": json_list(C_heun)},
            "RK4": {"t": json_list(t_vals), "C": json_list(C_rk4)},
        },
    }
    page = template.replace("__PAYLOAD__", json.dumps(payload))
    if hasattr(st, "iframe"):          # current Streamlit
        st.iframe(page, height="content")
    else:                              # older Streamlit
        components.html(page, height=fallback_height)


AXIS_NOTE = "An unstable method leaves the plotted range here. The y-axis is limited so the other curves stay readable."

tab_live, tab_3d, tab_profiles, tab_rate, tab_verify, tab_model, tab_data = st.tabs(
    ["Live reactor", "3D reactor", "Concentration and conversion", "Reaction rate", "Verification", "Model and methods", "Data"]
)

with tab_3d:
    show_reactor(REACTOR_3D_HTML, fallback_height=640)
    st.caption(
        "Drag the vessel to rotate it. The 300 particles are an illustration, not a molecular simulation: spheres are "
        "A, cubes are B, and the share shown as B always equals the conversion computed by the selected solver. "
        "The jacket colour runs from blue to red with temperature."
    )

with tab_live:
    show_reactor(REACTOR_HTML, fallback_height=660)
    st.caption(
        "The 240 particles are an illustration, not a molecular simulation: the share shown as B always equals "
        "the conversion computed by the selected solver. Between two solver time points the value is interpolated "
        "linearly. Choose Euler, Heun or RK4 under Follow to watch what that method predicts at the current Δt."
    )

with tab_profiles:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("##### Concentration of A")
        fig_c = base_figure("Time t (min)", "C<sub>A</sub> (mol/L)")
        add_exact(fig_c, C_exact_fine, "%{y:.4f} mol/L")
        add_methods(fig_c, C_num, "%{y:.4f} mol/L")
        clipped_c = limit_y_axis(fig_c, C_num, -1.5 * C_A0, 2.5 * C_A0)
        st.plotly_chart(fig_c, width="stretch", theme=None, config=PLOT_CONFIG)

    with c2:
        # Conversion X_A = (C_A0 - C_A) / C_A0, shown in percent
        X_num = {name: (C_A0 - C) / C_A0 * 100.0 for name, C in C_num.items()}
        X_exact_fine = (C_A0 - C_exact_fine) / C_A0 * 100.0
        st.markdown("##### Conversion of A")
        fig_x = base_figure("Time t (min)", "X<sub>A</sub> (%)")
        add_exact(fig_x, X_exact_fine, "%{y:.2f}%")
        add_methods(fig_x, X_num, "%{y:.2f}%")
        clipped_x = limit_y_axis(fig_x, X_num, -150.0, 250.0)
        st.plotly_chart(fig_x, width="stretch", theme=None, config=PLOT_CONFIG)

    if clipped_c or clipped_x:
        st.caption(AXIS_NOTE)
    if last_step_short:
        st.caption(
            f"The reaction time is not a whole multiple of Δt, so the last step is shortened to "
            f"{t_vals[-1] - t_vals[-2]:.3g} min and every run ends exactly at t = {fmt_g(t_end)} min."
        )

with tab_rate:
    # Rate of disappearance of A, -r_A = k * C_A^n, evaluated from each concentration profile
    r_num = {name: k_T * C**order for name, C in C_num.items()}
    r_exact_fine = k_T * C_exact_fine**order
    r_0 = k_T * C_A0**order   # initial rate: the largest physically possible value

    st.markdown("##### Reaction rate, " + ("$-r_A = k\\,C_A$" if order == 1 else "$-r_A = k\\,C_A^{\\,2}$"))
    fig_r = base_figure("Time t (min)", "−r<sub>A</sub> (mol·L⁻¹·min⁻¹)")
    add_exact(fig_r, r_exact_fine, "%{y:.4g} mol/(L·min)")
    add_methods(fig_r, r_num, "%{y:.4g} mol/(L·min)")
    clipped_r = limit_y_axis(fig_r, r_num, -1.5 * r_0, 2.5 * r_0)
    st.plotly_chart(fig_r, width="stretch", theme=None, config=PLOT_CONFIG)
    if clipped_r:
        st.caption(AXIS_NOTE)

with tab_verify:
    t_window, dt_list, conv_err = convergence_study(C_A0, k_T, order, t_end, lambda_max)
    slopes = {name: observed_order(dt_list, conv_err[name], C_A0) for name in SOLVERS}

    st.markdown(f"##### Each method against the exact solution at Δt = {fmt_g(dt)} min")
    rows = []
    for name in SOLVERS:
        diverged = bool(np.isnan(C_num[name]).any())
        e = abs_err[name]
        rows.append({
            "Method": name,
            "Evaluations per step": EVALS_PER_STEP[name],
            "Largest error (mol/L)": "diverged" if diverged else f"{np.max(e):.3e}",
            "RMS error (mol/L)": "diverged" if diverged else f"{np.sqrt(np.mean(e**2)):.3e}",
            # error in conversion = error in C_A divided by C_A0; stays meaningful when C_A is close to zero
            "Final conversion error (% points)": "diverged" if diverged else f"{e[-1] / C_A0 * 100:.3g}",
            "Order, theory": THEORETICAL_ORDER[name],
            "Order, observed": "at round-off" if slopes[name] is None else f"{slopes[name]:.2f}",
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.markdown("##### Step-halving study: largest error against step size")
    fig_conv = base_figure("Step size Δt (min), log scale", "Largest error (mol/L), log scale")
    for name in SOLVERS:
        s = STYLE[name]
        slope_text = "at round-off" if slopes[name] is None else f"observed order {slopes[name]:.2f}"
        fig_conv.add_trace(go.Scatter(
            x=dt_list, y=conv_err[name], mode="lines+markers",
            name=f"{name}: {slope_text} (theory {THEORETICAL_ORDER[name]})",
            line=dict(color=s["color"], width=2),
            marker=dict(color=s["color"], size=9, symbol=s["symbol"], line=dict(color="#FFFFFF", width=1.5)),
            hovertemplate="%{y:.3e} mol/L",
        ))
    # one tick at each step size that was actually run
    fig_conv.update_xaxes(type="log", zeroline=False, tickvals=dt_list, ticktext=[f"{h:.3g}" for h in dt_list])
    fig_conv.update_yaxes(type="log", zeroline=False, exponentformat="power")
    st.plotly_chart(fig_conv, width="stretch", theme=None, config=PLOT_CONFIG)
    st.caption(
        f"The study is separate from the run above. It integrates from t = 0 to {t_window:.3g} min "
        f"(the smaller of the reaction time and 4/λ) with 20, 40, 80, 160 and 320 steps, so λ·Δt never exceeds "
        f"{lambda_max * dt_list[0]:.2g}. The observed order is the slope of the fitted straight line; "
        "errors at round-off level are left out of the fit."
    )

with tab_model:
    col_eq, col_code = st.columns(2)

    with col_eq:
        st.markdown("##### Model")
        st.markdown("Isothermal, constant-volume batch reactor. The rate constant is defined on the consumption of A.")
        st.latex(r"\frac{dC_A}{dt} = -k(T)\,C_A^{\,n}, \qquad C_A(0) = C_{A0}, \qquad n = 1 \text{ or } 2")
        st.latex(
            r"k(T) = k_{\text{ref}} \exp\!\left[-\frac{E_a}{R}\left(\frac{1}{T} - \frac{1}{T_{\text{ref}}}\right)\right],"
            r"\qquad T_{\text{ref}} = 300\ \text{K}"
        )
        st.latex(r"X_A = \frac{C_{A0} - C_A}{C_{A0}}, \qquad -r_A = k\,C_A^{\,n}")

        st.markdown("##### Exact solutions used for verification")
        st.latex(r"n = 1: \quad C_A(t) = C_{A0}\,e^{-kt}")
        st.latex(r"n = 2: \quad C_A(t) = \frac{C_{A0}}{1 + k\,C_{A0}\,t}")

        st.markdown("##### Stability")
        st.markdown(
            "For the linear problem $dC_A/dt = -\\lambda C_A$ each step multiplies $C_A$ by a factor "
            "$g(z)$ with $z = \\lambda\\Delta t$. The method is stable when $|g| \\le 1$."
        )
        st.latex(
            r"\lambda = \left|\frac{\partial f}{\partial C_A}\right| = "
            r"\begin{cases} k & n = 1 \\ 2\,k\,C_A & n = 2 \ (\text{largest at } t = 0) \end{cases}"
        )
        st.latex(r"\text{Euler: } g = 1 - z \qquad\Rightarrow\qquad z \le 2")
        st.latex(r"\text{Heun: } g = 1 - z + \tfrac{z^2}{2} \qquad\Rightarrow\qquad z \le 2")
        st.latex(r"\text{RK4: } g = 1 - z + \tfrac{z^2}{2} - \tfrac{z^3}{6} + \tfrac{z^4}{24} \qquad\Rightarrow\qquad z \le 2.785")
        st.markdown(
            "Euler's factor is negative for $1 < z \\le 2$, which is why a first-order Euler run "
            "oscillates there. A second-order run is non-linear, so $z$ at $t = 0$ is a worst case, not an exact bound."
        )

    with col_code:
        st.markdown("##### Solver code running in this app")
        st.caption("Shown directly from the source file, so it always matches what produced the results.")
        for fn in (reaction_rate, time_grid, solve_euler, solve_heun, solve_rk4):
            st.code(inspect.getsource(fn), language="python", wrap_lines=True)

with tab_data:
    df_out = pd.DataFrame(
        {
            "t (min)": t_vals,
            "Exact C_A (mol/L)": C_exact,
            "Euler C_A (mol/L)": C_euler,
            "Heun C_A (mol/L)": C_heun,
            "RK4 C_A (mol/L)": C_rk4,
            "Euler abs error (mol/L)": abs_err["Euler"],
            "Heun abs error (mol/L)": abs_err["Heun"],
            "RK4 abs error (mol/L)": abs_err["RK4"],
        }
    )
    column_format = {col: st.column_config.NumberColumn(format="%.6f") for col in df_out.columns if "C_A" in col}
    column_format.update({col: st.column_config.NumberColumn(format="%.3e") for col in df_out.columns if "error" in col})
    column_format["t (min)"] = st.column_config.NumberColumn(format="%.2f")
    st.dataframe(df_out, width="stretch", hide_index=True, column_config=column_format)
    if df_out.isna().any().any():
        st.caption("Empty cells mean the method diverged before that time.")
    st.download_button(
        label="Download results (CSV)",
        data=df_out.to_csv(index=False).encode("utf-8"),
        file_name=f"batch_reactor_order{order}_T{int(T)}K.csv",
        mime="text/csv",
    )

st.html(
    """
    <div class="footer-bar">
        Indian Institute of Technology Delhi – Abu Dhabi • Department of Chemical Engineering • Numerical Analysis Project
    </div>
    """
)
