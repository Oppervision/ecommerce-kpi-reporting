# streamlit_dynamic_ai_predictive.py
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import timedelta

# === Load data ===
df = pd.read_csv("../data/mock_ecommerce.csv", parse_dates=["date", "signup_date"])

# === Sidebar filters ===
st.sidebar.header("Filters")
date_min, date_max = st.sidebar.date_input(
    "Select Date Range",
    [df["date"].min().date(), df["date"].max().date()]
)
selected_channels = st.sidebar.multiselect("Select Channels", df["channel"].unique(), default=df["channel"].unique())
selected_devices = st.sidebar.multiselect("Select Devices", df["traffic_device"].unique(), default=df["traffic_device"].unique())
selected_regions = st.sidebar.multiselect("Select Regions", df["region"].unique(), default=df["region"].unique())

# Apply filters
df_filtered = df[
    (df["date"].dt.date >= date_min) &
    (df["date"].dt.date <= date_max) &
    (df["channel"].isin(selected_channels)) &
    (df["traffic_device"].isin(selected_devices)) &
    (df["region"].isin(selected_regions))
]

# Daily KPIs
df_daily = df_filtered.groupby("date").agg({
    "revenue": "sum",
    "visits": "sum",
    "add_to_cart": "sum",
    "checkout_started": "sum",
    "payments_success": "sum",
    "cart_abandonments": "sum",
    "page_load_time": "mean",
    "api_errors": "sum"
}).reset_index()

df_daily["conversion_rate"] = df_daily["payments_success"] / df_daily["visits"] * 100
df_daily["cart_abandon_rate"] = df_daily["cart_abandonments"] / df_daily["add_to_cart"] * 100

# === Overall KPIs ===
total_revenue = df_daily["revenue"].sum()
avg_conversion = df_daily["conversion_rate"].mean()
avg_aov = df_daily["revenue"].sum() / df_daily["payments_success"].sum()
avg_cart_abandon = df_daily["cart_abandon_rate"].mean()
avg_page_load = df_daily["page_load_time"].mean()
total_api_errors = df_daily["api_errors"].sum()

# === Dashboard ===
st.title("📊 Executive E-commerce KPI Dashboard")
st.subheader(f"Reporting Period: {date_min} → {date_max}")

# KPI Cards
cols = st.columns(6)
cols[0].metric("Total Revenue (R$)", f"{total_revenue:,.2f}")
cols[1].metric("Avg Conversion Rate (%)", f"{avg_conversion:.2f}")
cols[2].metric("Average Order Value (R$)", f"{avg_aov:,.2f}")
cols[3].metric("Cart Abandonment Rate (%)", f"{avg_cart_abandon:.2f}")
cols[4].metric("Page Load Time (s)", f"{avg_page_load:.2f}")
cols[5].metric("API Errors", f"{total_api_errors}")

# === Smart Insights AI Panel with Actions & Forecast ===
st.header("🤖 Smart Insights AI & Predictive Recommendations")

# Rolling averages
df_daily["revenue_ma"] = df_daily["revenue"].rolling(7, min_periods=1).mean()
df_daily["conversion_ma"] = df_daily["conversion_rate"].rolling(7, min_periods=1).mean()
df_daily["cart_abandon_ma"] = df_daily["cart_abandon_rate"].rolling(7, min_periods=1).mean()

# --- Generate insights ---
insight_actions = []

latest_revenue = df_daily["revenue"].iloc[-1]
ma_revenue = df_daily["revenue_ma"].iloc[-1]
if latest_revenue > ma_revenue * 1.3:
    insight_actions.append(("Revenue Spike 🚀", f"{latest_revenue:,.2f} above 7-day avg",
                            "Scale marketing and inventory to capitalize on demand."))
elif latest_revenue < ma_revenue * 0.7:
    insight_actions.append(("Revenue Drop 📉", f"{latest_revenue:,.2f} below 7-day avg",
                            "Investigate marketing campaigns and site performance."))

latest_conv = df_daily["conversion_rate"].iloc[-1]
ma_conv = df_daily["conversion_ma"].iloc[-1]
if latest_conv < ma_conv * 0.8:
    insight_actions.append(("Conversion Drop ⚠️", f"{latest_conv:.2f}% below 7-day avg",
                            "Review checkout UX, optimize marketing funnels, run A/B tests."))

latest_cart = df_daily["cart_abandon_rate"].iloc[-1]
ma_cart = df_daily["cart_abandon_ma"].iloc[-1]
if latest_cart > ma_cart * 1.2:
    insight_actions.append(("Cart Abandonment Spike ⚠️", f"{latest_cart:.2f}% above 7-day avg",
                            "Simplify checkout, trigger cart recovery emails, offer incentives."))

# --- Predict next week's KPIs using simple trend
df_daily["revenue_trend"] = df_daily["revenue"].diff().rolling(7, min_periods=1).mean()
df_daily["conv_trend"] = df_daily["conversion_rate"].diff().rolling(7, min_periods=1).mean()
df_daily["cart_trend"] = df_daily["cart_abandon_rate"].diff().rolling(7, min_periods=1).mean()

next_week_date = df_daily["date"].max() + timedelta(days=7)
predicted_revenue = latest_revenue + df_daily["revenue_trend"].iloc[-1]*7
predicted_conv = latest_conv + df_daily["conv_trend"].iloc[-1]*7
predicted_cart = latest_cart + df_daily["cart_trend"].iloc[-1]*7

insight_actions.append(("Next Week Forecast 📈", "", 
                        f"Predicted Revenue: {predicted_revenue:,.2f} | Conversion: {predicted_conv:.2f}% | Cart Abandon: {predicted_cart:.2f}%"))

# --- Generate suggested actions based on forecast
if predicted_revenue < latest_revenue * 0.9:
    insight_actions.append(("Action: Revenue Decline 🚨", "", "Launch promo campaigns, review pricing & discounts."))
if predicted_conv < latest_conv * 0.95:
    insight_actions.append(("Action: Conversion Risk ⚠️", "", "Optimize landing pages, improve checkout flow."))
if predicted_cart > latest_cart * 1.05:
    insight_actions.append(("Action: Cart Abandon Risk ⚠️", "", "Send cart reminders, reduce friction in checkout."))

# Display insights
for title, metric, action in insight_actions:
    st.markdown(f"### {title}")
    if metric: st.markdown(f"**Metric:** {metric}")
    st.markdown(f"**Recommended Action:** {action}")
    st.markdown("---")

# === Interactive Charts ===
st.header("Charts & Trends")
fig_rev = px.line(df_daily, x="date", y="revenue", title="Daily Revenue Trend", markers=True)
st.plotly_chart(fig_rev, use_container_width=True)

fig_conv = px.line(df_daily, x="date", y=["conversion_rate", "cart_abandon_rate"],
                   labels={"value":"%", "date":"Date"}, title="Conversion vs Cart Abandonment")
st.plotly_chart(fig_conv, use_container_width=True)

fig_pl = px.scatter(df_daily, x="page_load_time", y="conversion_rate",
                    size="visits", color="api_errors",
                    hover_data=["revenue", "checkout_started"],
                    title="Page Load vs Conversion")
st.plotly_chart(fig_pl, use_container_width=True)

# === Channel & Device Breakdown ===
st.header("Channel & Device Performance")
channel_summary = df_filtered.groupby("channel").agg({"revenue":"sum","payments_success":"sum","visits":"sum"}).reset_index()
channel_summary["conversion_rate"] = channel_summary["payments_success"] / channel_summary["visits"] * 100
device_summary = df_filtered.groupby("traffic_device").agg({"revenue":"sum","payments_success":"sum","visits":"sum"}).reset_index()
device_summary["conversion_rate"] = device_summary["payments_success"] / device_summary["visits"] * 100

st.dataframe(channel_summary.rename(columns={"conversion_rate":"Conversion (%)"}))
st.dataframe(device_summary.rename(columns={"conversion_rate":"Conversion (%)"}))

# === Download filtered data ===
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=df_filtered.to_csv(index=False).encode('utf-8'),
    file_name="filtered_ecommerce_data.csv",
    mime="text/csv"
)
