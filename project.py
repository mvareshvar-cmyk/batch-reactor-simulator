import numpy as np
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# 1. KINETICS & ANALYTICAL SOLUTIONS (FOR VERIFICATION)
# ---------------------------------------------------------
R_GAS = 8.314  # Universal gas constant [J/(mol*K)]


def arrhenius_k(k_ref: float, E_a_kj: float, T: float, T_ref: float = 300.0) -> float:
    """Compute rate constant k(T) using the Arrhenius equation."""
    E_a = E_a_kj * 1000.0  # Convert kJ/mol to J/mol
    return k_ref * np.exp((-E_a / R_GAS) * (1.0 / T - 1.0 / T_ref))


def reaction_rate(C_A: float, k: float, order: int) -> float:
    """Governing ODE: dC_A/dt = -r_A = -k * C_A^n."""
    C_safe = max(C_A, 0.0)  # Prevent unphysical negative concentrations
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
        C_pred = C[i] + dt * k1  # Predictor step
        k2 = reaction_rate(C_pred, k, order)
        C[i + 1] = C[i] + 0.5 * dt * (k1 + k2)  # Corrector step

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
# 3. STREAMLIT WEB INTERFACE
# ---------------------------------------------------------
st.set_page_config(page_title="Batch Reactor ODE Simulator", layout="wide")
st.title("Interactive Batch Chemical Reactor Simulator")
st.markdown(
    "Numerical ODE simulation (**Euler**, **Heun**, and **RK4**) with Arrhenius kinetics "
    "and exact analytical verification."
)

# Sidebar Inputs
st.sidebar.header("Reactor & Kinetic Parameters")
order_label = st.sidebar.selectbox("Reaction Order", ["1st Order (A → B)", "2nd Order (2A → B)"])
order = 1 if "1st" in order_label else 2

C_A0 = st.sidebar.slider("Initial Concentration C_A0 [mol/L]", 0.1, 5.0, 2.0, 0.1)
k_ref = st.sidebar.number_input(
    "Reference Rate Constant k_ref at 300 K [1/min or L/(mol·min)]",
    min_value=0.001,
    max_value=5.0,
    value=0.15,
    step=0.01,
    format="%.4f",
)
T = st.sidebar.slider("Operating Temperature T [K]", 270.0, 450.0, 320.0, 1.0)
E_a = st.sidebar.slider("Activation Energy E_a [kJ/mol]", 5.0, 100.0, 25.0, 1.0)

st.sidebar.header("Numerical Solver Settings")
t_end = st.sidebar.slider("Total Reaction Time [min]", 5.0, 100.0, 30.0, 1.0)
dt = st.sidebar.slider("Step Size Δt [min]", 0.05, 5.0, 1.0, 0.05)

# Compute k(T) and run all solvers
k_T = arrhenius_k(k_ref, E_a, T)
t_vals, C_euler = solve_euler(C_A0, k_T, order, t_end, dt)
_, C_heun = solve_heun(C_A0, k_T, order, t_end, dt)
_, C_rk4 = solve_rk4(C_A0, k_T, order, t_end, dt)
C_exact = analytical_solution(t_vals, C_A0, k_T, order)

# Stability check for Forward Euler
lambda_max = k_T if order == 1 else 2.0 * k_T * C_A0
stability_num = lambda_max * dt

# Top KPI Metrics
col1, col2, col3, col4 = st.columns(4)
unit_k = "min⁻¹" if order == 1 else "L·mol⁻¹·min⁻¹"
col1.metric("Rate Constant k(T)", f"{k_T:.4f} {unit_k}")
col2.metric("Final Conversion X_A (RK4)", f"{(1.0 - C_rk4[-1] / C_A0) * 100:.2f}%")
col3.metric("Euler Stability (λ·Δt)", f"{stability_num:.3f}")
col4.metric("RK4 Max Error (L∞)", f"{np.max(np.abs(C_rk4 - C_exact)):.2e} mol/L")

if stability_num > 2.0:
    st.error(
        f"Stability Breach (λ·Δt = {stability_num:.2f} > 2.0): Forward Euler is numerically unstable "
        "and will oscillate or diverge. Reduce Δt or lower temperature T."
    )
elif stability_num > 1.0:
    st.warning(
        f"Oscillatory Regime (1.0 < λ·Δt = {stability_num:.2f} ≤ 2.0): Forward Euler exhibits non-physical oscillations."
    )

# Tabs for Visualizations and Verification
tab1, tab2, tab3, tab4 = st.tabs(
    ["Concentration & Conversion", "Reaction Rate Profile", "Error & Convergence Analysis", "Data Table"]
)

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        fig_c = go.Figure()
        fig_c.add_trace(go.Scatter(x=t_vals, y=C_exact, mode="lines", name="Analytical (Exact)", line=dict(color="black", width=3)))
        fig_c.add_trace(go.Scatter(x=t_vals, y=C_euler, mode="lines+markers", name="Euler O(Δt)", line=dict(dash="dash")))
        fig_c.add_trace(go.Scatter(x=t_vals, y=C_heun, mode="lines+markers", name="Heun O(Δt²)", line=dict(dash="dot")))
        fig_c.add_trace(go.Scatter(x=t_vals, y=C_rk4, mode="markers", name="RK4 O(Δt⁴)", marker=dict(size=7)))
        fig_c.update_layout(title="Concentration Profile C_A(t)", xaxis_title="Time t [min]", yaxis_title="C_A [mol/L]")
        st.plotly_chart(fig_c, use_container_width=True)

    with c2:
        X_exact = (C_A0 - C_exact) / C_A0
        X_euler = (C_A0 - C_euler) / C_A0
        X_heun = (C_A0 - C_heun) / C_A0
        X_rk4 = (C_A0 - C_rk4) / C_A0

        fig_x = go.Figure()
        fig_x.add_trace(go.Scatter(x=t_vals, y=X_exact, mode="lines", name="Analytical", line=dict(color="black", width=3)))
        fig_x.add_trace(go.Scatter(x=t_vals, y=X_euler, mode="lines", name="Euler", line=dict(dash="dash")))
        fig_x.add_trace(go.Scatter(x=t_vals, y=X_heun, mode="lines", name="Heun", line=dict(dash="dot")))
        fig_x.add_trace(go.Scatter(x=t_vals, y=X_rk4, mode="markers", name="RK4"))
        fig_x.update_layout(title="Fractional Conversion X_A(t)", xaxis_title="Time t [min]", yaxis_title="Conversion X_A [-]")
        st.plotly_chart(fig_x, use_container_width=True)

with tab2:
    r_exact = k_T * (C_exact ** order)
    r_rk4 = k_T * (np.maximum(C_rk4, 0.0) ** order)
    r_euler = k_T * (np.maximum(C_euler, 0.0) ** order)

    fig_r = go.Figure()
    fig_r.add_trace(go.Scatter(x=t_vals, y=r_exact, mode="lines", name="Analytical Rate", line=dict(color="black", width=3)))
    fig_r.add_trace(go.Scatter(x=t_vals, y=r_euler, mode="lines+markers", name="Euler Rate", line=dict(dash="dash")))
    fig_r.add_trace(go.Scatter(x=t_vals, y=r_rk4, mode="markers", name="RK4 Rate"))
    fig_r.update_layout(
        title="Reaction Rate Profile -r_A(t)",
        xaxis_title="Time t [min]",
        yaxis_title="-r_A [mol/(L·min)]",
    )
    st.plotly_chart(fig_r, use_container_width=True)

with tab3:
    err_euler = np.abs(C_euler - C_exact)
    err_heun = np.abs(C_heun - C_exact)
    err_rk4 = np.abs(C_rk4 - C_exact)

    # Error summary table
    st.subheader("Method Accuracy Verification Summary")
    summary_data = {
        "Method": ["Forward Euler", "Heun's Method", "Runge-Kutta 4 (RK4)"],
        "Theoretical Order": ["O(Δt)", "O(Δt²)", "O(Δt⁴)"],
        "Max Absolute Error L∞ [mol/L]": [f"{np.max(err_euler):.3e}", f"{np.max(err_heun):.3e}", f"{np.max(err_rk4):.3e}"],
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
    st.table(summary_data)

    # Grid convergence study across step sizes
    dt_list = np.array([1.0, 0.5, 0.25, 0.125, 0.0625])
    e_max_list, h_max_list, r_max_list = [], [], []
    for h in dt_list:
        tt, ce = solve_euler(C_A0, k_T, order, t_end, h)
        _, ch = solve_heun(C_A0, k_T, order, t_end, h)
        _, cr = solve_rk4(C_A0, k_T, order, t_end, h)
        cex = analytical_solution(tt, C_A0, k_T, order)
        e_max_list.append(np.max(np.abs(ce - cex)))
        h_max_list.append(np.max(np.abs(ch - cex)))
        r_max_list.append(np.max(np.abs(cr - cex)))

    slope_e = np.polyfit(np.log10(dt_list), np.log10(e_max_list), 1)[0]
    slope_h = np.polyfit(np.log10(dt_list), np.log10(h_max_list), 1)[0]
    slope_r = np.polyfit(np.log10(dt_list), np.log10(r_max_list), 1)[0]

    fig_conv = go.Figure()
    fig_conv.add_trace(go.Scatter(x=dt_list, y=e_max_list, mode="lines+markers", name=f"Euler (slope = {slope_e:.2f})"))
    fig_conv.add_trace(go.Scatter(x=dt_list, y=h_max_list, mode="lines+markers", name=f"Heun (slope = {slope_h:.2f})"))
    fig_conv.add_trace(go.Scatter(x=dt_list, y=r_max_list, mode="lines+markers", name=f"RK4 (slope = {slope_r:.2f})"))
    fig_conv.update_layout(
        title="Log-Log Grid Convergence Study (Verifying Order of Accuracy)",
        xaxis_title="Step Size Δt [min]",
        yaxis_title="Max Global Error L∞ [mol/L]",
        xaxis_type="log",
        yaxis_type="log",
    )
    st.plotly_chart(fig_conv, use_container_width=True)

with tab4:
    st.dataframe(
        {
            "Time [min]": t_vals,
            "Analytical [mol/L]": C_exact,
            "Euler [mol/L]": C_euler,
            "Heun [mol/L]": C_heun,
            "RK4 [mol/L]": C_rk4,
            "RK4 Abs Error": np.abs(C_rk4 - C_exact),
        },
        use_container_width=True,
    )