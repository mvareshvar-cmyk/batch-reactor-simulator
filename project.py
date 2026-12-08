import base64
import inspect

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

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


AXIS_NOTE = "An unstable method leaves the plotted range here. The y-axis is limited so the other curves stay readable."

tab_profiles, tab_rate, tab_verify, tab_model, tab_data = st.tabs(
    ["Concentration and conversion", "Reaction rate", "Verification", "Model and methods", "Data"]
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
