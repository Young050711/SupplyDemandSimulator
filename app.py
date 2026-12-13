import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Configure the application
st.set_page_config(
    page_title="Supply and Demand Simulator",
    layout="wide"
)

# Store preset scenarios in a dictionary
scenarios = {
    "Custom Scenario": (100, 20, 0),
    "Increase in Demand": (130, 20, 0),
    "Decrease in Demand": (80, 20, 0),
    "Increase in Production Cost": (100, 40, 0),
    "Government Tax": (100, 20, 20)
}

# Initialize session state
defaults = {
    "scenario": "Custom Scenario",
    "demand": 100,
    "supply": 20,
    "tax": 0,
    "show_welfare": True
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Apply a selected market scenario
def apply_scenario():
    values = scenarios[st.session_state.scenario]
    st.session_state.demand = values[0]
    st.session_state.supply = values[1]
    st.session_state.tax = values[2]

# Switch to custom mode after manual adjustment
def custom_scenario():
    st.session_state.scenario = "Custom Scenario"

# Reset all simulation settings
def reset_simulation():
    for key, value in defaults.items():
        st.session_state[key] = value

# Calculate market equilibrium and welfare
def calculate_market(a, b, tax):
    Q = (a - b - tax) / 2
    Pc = a - Q
    Pp = b + Q

    CS = 0.5 * Q * (a - Pc)
    PS = 0.5 * Q * (Pp - b)
    revenue = tax * Q

    Q0 = (a - b) / 2
    DWL = 0.5 * tax * (Q0 - Q)

    return {
        "Consumer Price": Pc,
        "Producer Price": Pp,
        "Quantity": Q,
        "Consumer Surplus": CS,
        "Producer Surplus": PS,
        "Government Revenue": revenue,
        "Deadweight Loss": DWL,
        "Total Welfare": CS + PS + revenue
    }

# Application title
st.title("Supply and Demand Simulator")
st.write(
    "An interactive learning tool for exploring "
    "market equilibrium, taxation and economic welfare."
)

# Create sidebar controls
with st.sidebar:
    st.header("Simulation Controls")

    st.selectbox(
        "Market Scenario",
        list(scenarios.keys()),
        key="scenario",
        on_change=apply_scenario
    )

    st.slider(
        "Demand Level", 80, 140,
        key="demand",
        on_change=custom_scenario
    )

    st.slider(
        "Supply Cost", 0, 40,
        key="supply",
        on_change=custom_scenario
    )

    st.slider(
        "Tax per Unit ($)", 0, 30,
        key="tax",
        on_change=custom_scenario
    )

    st.checkbox(
        "Show Welfare Areas",
        key="show_welfare"
    )

    st.button(
        "Reset Simulation",
        on_click=reset_simulation
    )

# Read current simulation parameters
a = st.session_state.demand
b = st.session_state.supply
tax = st.session_state.tax

# Calculate outcomes before and after tax
before = calculate_market(a, b, 0)
after = calculate_market(a, b, tax)

Q0 = before["Quantity"]
Q = after["Quantity"]
Pc = after["Consumer Price"]
Pp = after["Producer Price"]

# Display main market indicators
st.subheader("Market Equilibrium")

columns = st.columns(3)

indicators = [
    "Consumer Price",
    "Producer Price",
    "Quantity"
]

for column, indicator in zip(columns, indicators):
    value = after[indicator]
    change = value - before[indicator]

    column.metric(
        indicator,
        f"{value:.2f}",
        f"{change:+.2f}"
    )

# Generate graph data
quantity = np.linspace(0, 140, 200)

demand = a - quantity
supply = b + quantity
taxed_supply = b + quantity + tax

# Create the market graph
fig, ax = plt.subplots(figsize=(9, 6))

ax.plot(
    quantity, demand,
    color="blue", label="Demand"
)

ax.plot(
    quantity, supply,
    color="green", label="Supply"
)

# Draw the taxed supply curve
if tax > 0:
    ax.plot(
        quantity, taxed_supply,
        color="orange",
        linestyle="--",
        label="Supply + Tax"
    )

# Display welfare areas if selected
if st.session_state.show_welfare:

    welfare_q = np.linspace(0, Q, 100)

    # Consumer surplus
    ax.fill_between(
        welfare_q, Pc, a - welfare_q,
        color="blue", alpha=0.2,
        label="Consumer Surplus"
    )

    # Producer surplus
    ax.fill_between(
        welfare_q, b + welfare_q, Pp,
        color="green", alpha=0.2,
        label="Producer Surplus"
    )

    if tax > 0:

        # Government revenue
        ax.fill_between(
            welfare_q, Pp, Pc,
            color="gold", alpha=0.4,
            label="Government Revenue"
        )

        # Deadweight loss
        dwl_q = np.linspace(Q, Q0, 100)

        ax.fill_between(
            dwl_q, b + dwl_q, a - dwl_q,
            color="red", alpha=0.4,
            label="Deadweight Loss"
        )

# Mark original and current equilibrium
if tax > 0:
    ax.scatter(
        Q0, before["Consumer Price"],
        color="black",
        label="Original Equilibrium"
    )

ax.scatter(
    Q, Pc,
    color="red",
    label="Current Equilibrium",
    zorder=5
)

# Mark the producer price when tax is positive
if tax > 0:
    ax.scatter(Q, Pp, color="purple", zorder=5)

# Draw equilibrium reference lines
ax.plot(
    [Q, Q], [0, Pc],
    linestyle="--", color="gray"
)

ax.plot(
    [0, Q], [Pc, Pc],
    linestyle="--", color="gray"
)

ax.plot(
    [0, Q], [Pp, Pp],
    linestyle="--", color="gray"
)

# Configure graph labels
ax.set_xlabel("Quantity")
ax.set_ylabel("Price ($)")
ax.set_title("Supply, Demand and Taxation")

ax.set_xlim(0, 140)
ax.set_ylim(0, 180)

ax.legend(fontsize=8, loc="upper right")
ax.grid(alpha=0.2)

# Organize the main interface
left, right = st.columns([2, 1])

with left:
    st.pyplot(fig)
    plt.close(fig)

with right:
    st.subheader("Welfare Analysis")

    welfare_indicators = [
        "Consumer Surplus",
        "Producer Surplus",
        "Government Revenue",
        "Deadweight Loss",
        "Total Welfare"
    ]

    # Display welfare indicators using a loop
    for indicator in welfare_indicators:
        st.metric(
            indicator,
            f"${after[indicator]:.2f}"
        )

# Create a comparison table
st.subheader("Market Comparison")

comparison = {
    "Indicator": [],
    "Before Tax": [],
    "After Tax": [],
    "Change": []
}

for indicator in after:
    comparison["Indicator"].append(indicator)

    comparison["Before Tax"].append(
        round(before[indicator], 2)
    )

    comparison["After Tax"].append(
        round(after[indicator], 2)
    )

    comparison["Change"].append(
        round(after[indicator] - before[indicator], 2)
    )

st.table(comparison)

# Provide dynamic economic explanations
st.subheader("Economic Explanation")

if a > 100:
    st.info(
        "An increase in demand shifts the demand "
        "curve to the right, increasing equilibrium "
        "price and quantity, all else equal."
    )

elif a < 100:
    st.info(
        "A decrease in demand shifts the demand "
        "curve to the left, reducing equilibrium "
        "price and quantity, all else equal."
    )

if b > 20:
    st.info(
        "Higher production costs shift the supply "
        "curve upward, increasing equilibrium price "
        "and reducing quantity, all else equal."
    )

elif b < 20:
    st.info(
        "Lower production costs increase supply "
        "and reduce equilibrium price, all else equal."
    )

if tax > 0:
    st.warning(
        f"A tax of ${tax} per unit reduces quantity "
        f"from {Q0:.2f} to {Q:.2f}. "
        f"The government collects "
        f"${after['Government Revenue']:.2f}, "
        f"while deadweight loss equals "
        f"${after['Deadweight Loss']:.2f}."
    )

else:
    st.success(
        "Without taxation, the market reaches "
        "equilibrium where quantity demanded "
        "equals quantity supplied."
    )

# Explain the mathematical model
with st.expander("How Does the Model Work?"):
    st.write("The simulator uses linear supply and demand functions.")

    st.latex("P_D = a - Q")
    st.latex("P_S = b + Q")
    st.latex(r"Q^* = \frac{a-b-t}{2}")
    st.latex("P_c = a - Q^*")
    st.latex("P_p = b + Q^*")

    st.write(
        "The model assumes competitive markets "
        "and fixed slopes for both curves."
    )

st.caption("CISC 121 Individual Project")