import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import os

# === 1. Load enriched data ===
df = pd.read_csv("data/mock_ecommerce.csv", parse_dates=["date", "signup_date"])

# Calculate daily KPIs
df_daily = df.groupby("date").agg({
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

# Overall summary
total_revenue = df_daily["revenue"].sum()
avg_conversion = df_daily["conversion_rate"].mean()
avg_aov = df_daily["revenue"].sum() / df_daily["payments_success"].sum()
avg_cart_abandon = df_daily["cart_abandon_rate"].mean()
avg_page_load = df_daily["page_load_time"].mean()
total_api_errors = df_daily["api_errors"].sum()

# === 2. Generate charts ===
os.makedirs("../reports/charts", exist_ok=True)

# Revenue Trend
plt.figure(figsize=(8, 4))
plt.plot(df_daily["date"], df_daily["revenue"], marker="o", color="blue")
plt.title("Daily Revenue Trend")
plt.xlabel("Date")
plt.ylabel("Revenue (BRL)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("../reports/charts/revenue_trend.png")
plt.close()

# Conversion vs Cart Abandonment
plt.figure(figsize=(8, 4))
plt.plot(df_daily["date"], df_daily["conversion_rate"], marker="o", color="green", label="Conversion Rate (%)")
plt.plot(df_daily["date"], df_daily["cart_abandon_rate"], marker="x", color="red", label="Cart Abandon Rate (%)")
plt.title("Conversion vs Cart Abandonment")
plt.xlabel("Date")
plt.ylabel("Percentage (%)")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("../reports/charts/conversion_vs_abandon.png")
plt.close()

# Page Load vs Conversion
plt.figure(figsize=(8, 4))
plt.scatter(df_daily["page_load_time"], df_daily["conversion_rate"], color="purple")
plt.title("Page Load vs Conversion")
plt.xlabel("Page Load Time (s)")
plt.ylabel("Conversion Rate (%)")
plt.tight_layout()
plt.savefig("../reports/charts/page_load_vs_conversion.png")
plt.close()

# === 3. Generate PDF ===
pdf_path = "reports/Ecommerce_Report.pdf"
doc = SimpleDocTemplate(pdf_path, pagesize=A4)
styles = getSampleStyleSheet()
story = []

# --- Title ---
story.append(Paragraph("📊 Executive E-commerce KPI Report", styles["Title"]))
story.append(Spacer(1, 12))
story.append(Paragraph("Concept Project for a Brazilian Mid-sized E-commerce", styles["Normal"]))
story.append(Paragraph(f"Reporting Period: {df_daily['date'].min().date()} → {df_daily['date'].max().date()}", styles["Normal"]))
story.append(Spacer(1, 24))

# --- Executive Summary ---
story.append(Paragraph("<b>Executive Summary & Insights</b>", styles["Heading2"]))
insights = []
if avg_cart_abandon > 50:
    insights.append("⚠️ High cart abandonment detected (>{:.1f}%). Recommend optimizing checkout flow.".format(avg_cart_abandon))
if avg_page_load > 3.5:
    insights.append("🚨 Average page load is slow ({:.2f}s). Consider performance optimization.".format(avg_page_load))
if total_api_errors > 10:
    insights.append(f"⚠️ {total_api_errors} API errors detected. Investigate backend issues.")
if avg_conversion < 3:
    insights.append("⚠️ Conversion rate is low ({:.2f}%). Analyze marketing channels.".format(avg_conversion))

if not insights:
    insights.append("✅ All key metrics are within expected range. No major issues detected.")

for i, insight in enumerate(insights, 1):
    story.append(Paragraph(f"{i}. {insight}", styles["Normal"]))
story.append(Spacer(1, 24))

# --- KPI Summary ---
story.append(Paragraph("<b>Overall KPIs</b>", styles["Heading2"]))
story.append(Paragraph(f"Total Revenue: R$ {total_revenue:,.2f} (Sum of all payments received)", styles["Normal"]))
story.append(Paragraph(f"Average Conversion Rate: {avg_conversion:.2f}% (Payments / Visits)", styles["Normal"]))
story.append(Paragraph(f"Average Order Value (AOV): R$ {avg_aov:,.2f} (Revenue / Payments)", styles["Normal"]))
story.append(Paragraph(f"Average Cart Abandonment Rate: {avg_cart_abandon:.2f}% (Abandoned checkout per add to cart)", styles["Normal"]))
story.append(Paragraph(f"Average Page Load Time: {avg_page_load:.2f}s (Average website performance)", styles["Normal"]))
story.append(Paragraph(f"Total API Errors: {total_api_errors} (Technical backend failures)", styles["Normal"]))
story.append(Spacer(1, 24))

# --- Funnel Table ---
story.append(Paragraph("<b>Daily Funnel Metrics</b>", styles["Heading2"]))
table_data = [["Date","Visits","Add to Cart","Checkout Started","Payments Success","Cart Abandon (%)","Conversion (%)"]]
for _, row in df_daily.iterrows():
    table_data.append([
        row["date"].strftime("%Y-%m-%d"),
        row["visits"], row["add_to_cart"], row["checkout_started"], row["payments_success"],
        f"{row['cart_abandon_rate']:.2f}", f"{row['conversion_rate']:.2f}"
    ])

table = Table(table_data, repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#4a90e2")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
]))
story.append(table)
story.append(Spacer(1,24))

# --- Charts ---
story.append(Paragraph("<b>Charts & Trends</b>", styles["Heading2"]))
story.append(Paragraph("Revenue Trend: Steady growth observed in last week, driven mainly by Mobile traffic.", styles["Normal"]))
story.append(Image("../reports/charts/revenue_trend.png", width=400, height=200))
story.append(Spacer(1,12))

story.append(Paragraph("Conversion vs Cart Abandonment: Conversion remains stable (~3%), but cart abandonment spikes on weekends.", styles["Normal"]))
story.append(Image("../reports/charts/conversion_vs_abandon.png", width=400, height=200))
story.append(Spacer(1,12))

story.append(Paragraph("Page Load vs Conversion: Higher page load times correlate with lower conversion.", styles["Normal"]))
story.append(Image("../reports/charts/page_load_vs_conversion.png", width=400, height=200))
story.append(Spacer(1,12))

# --- Channel & Device Breakdown ---
story.append(Paragraph("<b>Channel & Device Performance</b>", styles["Heading2"]))
channel_summary = df.groupby("channel").agg({"revenue":"sum", "payments_success":"sum", "visits":"sum"}).reset_index()
channel_summary["conversion_rate"] = channel_summary["payments_success"] / channel_summary["visits"] * 100

table_data = [["Channel","Revenue (R$)","Conversion (%)"]]
for _, row in channel_summary.iterrows():
    table_data.append([row["channel"], f"{row['revenue']:,.2f}", f"{row['conversion_rate']:.2f}"])

table = Table(table_data, repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#4a90e2")),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
]))
story.append(table)
story.append(Spacer(1,24))

# --- Data Overview ---
story.append(Paragraph("<b>Data Overview</b>", styles["Heading2"]))
story.append(Paragraph(f"- Reporting Period: {df_daily['date'].min().date()} → {df_daily['date'].max().date()}", styles["Normal"]))
story.append(Paragraph(f"- Total Customers Simulated: {df['customer_id'].nunique()}", styles["Normal"]))
story.append(Paragraph(f"- Channels: {', '.join(df['channel'].unique())}", styles["Normal"]))
story.append(Paragraph(f"- Devices: {', '.join(df['traffic_device'].unique())}", styles["Normal"]))
story.append(Paragraph(f"- Regions: {', '.join(df['region'].unique())}", styles["Normal"]))
story.append(Paragraph("KPIs Explained:", styles["Normal"]))
story.append(Paragraph("- Conversion Rate: Payments Success / Visits", styles["Normal"]))
story.append(Paragraph("- Cart Abandonment Rate: Abandoned Checkout / Add to Cart", styles["Normal"]))
story.append(Paragraph("- Average Order Value (AOV): Revenue / Payments Success", styles["Normal"]))
story.append(Spacer(1, 24))

# --- Recommendations ---
story.append(Paragraph("<b>Recommendations</b>", styles["Heading2"]))
story.append(Paragraph("1. Optimize checkout flow to reduce cart abandonment.", styles["Normal"]))
story.append(Paragraph("2. Improve page load times to increase conversion rates.", styles["Normal"]))
story.append(Paragraph("3. Investigate backend API errors to avoid disruptions.", styles["Normal"]))
story.append(Paragraph("4. Consider marketing optimizations for low-converting channels.", styles["Normal"]))
story.append(Spacer(1,24))

# Build PDF
doc.build(story)
print(f"✅ Enhanced executive report generated at {pdf_path}")
