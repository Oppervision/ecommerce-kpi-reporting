import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# load data
df = pd.read_csv("../data/mock_sales.csv", parse_dates=["date"])
df["conversion_rate"] = (df["orders"] / df["sessions"]) * 100
df["aov"] = df["revenue"] / df["orders"]
df["cart_abandonment_rate"] = (df["cart_abandonments"] / (df["orders"] + df["cart_abandonments"])) * 100

st.set_page_config(page_title="E-Commerce KPI Dashboard", layout="wide")
st.title("E-Commerce KPI Dashboard")
st.markdown("Concept project for a mid-sized Brazilian e-commerce")

# KPIs metrics (top row)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"R$ {df['revenue'].sum():,.2f}")
col2.metric("Avg Conversion Rate", f"{df['conversion_rate'].mean():.2f}%")
col3.metric("Avg AOV", f"R$ {df['aov'].mean():.2f}")
col4.metric("Cart Abandonment", f"{df['cart_abandonment_rate'].mean():.2f}%")

st.markdown("---")

# --- Charts ---
st.subheader("📈 Revenue Trend")
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df["date"], df["revenue"], marker="o", color="blue", label="Revenue")
ax.set_title("Daily Revenue")
ax.set_xlabel("Date")
ax.set_ylabel("Revenue (BRL)")
ax.legend()
st.pyplot(fig)

st.subheader("🛒 Conversion & Cart Abandonment")
fig2, ax2 = plt.subplots(figsize=(10, 4))
ax2.plot(df["date"], df["conversion_rate"], marker="o", color="green", label="Conversion Rate (%)")
ax2.plot(df["date"], df["cart_abandonment_rate"], marker="x", color="red", label="Cart Abandonment (%)")
ax2.set_title("Conversion vs Cart Abandonment")
ax2.set_xlabel("Date")
ax2.set_ylabel("Percentage (%)")
ax2.legend()
st.pyplot(fig2)

st.subheader("📋 Raw Data")
st.dataframe(df)

