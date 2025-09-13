import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

# load data
df = pd.read_csv("data/mock_sales.csv", parse_dates=["date"])

# calculate KPIs
df["conversion_rate"] = (df["orders"] / df["sessions"]) * 100
df["aov"] = df["revenue"] / df["orders"]
df["cart_abandonment_rate"] = (df["cart_abandonments"] / (df["orders"] + df["cart_abandonments"])) * 100

# Overall summary
total_revenue = df["revenue"].sum()
avg_conversion = df["conversion_rate"].mean()
avg_aov = df["aov"].mean()
avg_cart_abandonment = df["cart_abandonment_rate"].mean()

# === 2. Generate chart ===
plt.figure(figsize=(8, 4))
plt.plot(df["date"], df["revenue"], marker="o", label="Revenue")
plt.title("Daily Revenue Trend")
plt.xlabel("Date")
plt.ylabel("Revenue (BRL)")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.savefig("revenue_chart.png")
plt.close()

# === 3. Build PDF ===
doc = SimpleDocTemplate("reports/Ecommerce_KPI_Report_sales.pdf", pagesize=A4)
styles = getSampleStyleSheet()
story = []

# Title
story.append(Paragraph("📊 E-commerce KPI Report", styles["Title"]))
story.append(Spacer(1, 12))
story.append(Paragraph("Client: Concept Project for a Brazilian E-commerce", styles["Normal"]))
story.append(Paragraph(f"Reporting Period: {df['date'].min().date()} → {df['date'].max().date()}", styles["Normal"]))
story.append(Spacer(1, 24))

# Summary KPIs
story.append(Paragraph("<b>Summary KPIs</b>", styles["Heading2"]))
story.append(Paragraph(f"Total Revenue: R$ {total_revenue:,.2f}", styles["Normal"]))
story.append(Paragraph(f"Average Conversion Rate: {avg_conversion:.2f}%", styles["Normal"]))
story.append(Paragraph(f"Average Order Value (AOV): R$ {avg_aov:,.2f}", styles["Normal"]))
story.append(Paragraph(f"Average Cart Abandonment: {avg_cart_abandonment:.2f}%", styles["Normal"]))
story.append(Spacer(1, 24))

# Daily KPI Table
table_data = [["Date", "Revenue", "Orders", "Conversion (%)", "AOV (R$)", "Cart Abandon (%)"]]
for _, row in df.iterrows():
    table_data.append([
        row["date"].strftime("%Y-%m-%d"),
        f"R$ {row['revenue']:.2f}",
        row["orders"],
        f"{row['conversion_rate']:.2f}",
        f"R$ {row['aov']:.2f}",
        f"{row['cart_abandonment_rate']:.2f}",
    ])

table = Table(table_data, repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a90e2")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
]))
story.append(table)
story.append(Spacer(1, 24))

# Insert chart
story.append(Paragraph("Revenue Trend", styles["Heading2"]))
story.append(Image("revenue_chart.png", width=400, height=200))

# Build document
doc.build(story)
print("✅ Report generated: ../reports/Ecommerce_KPI_Report.pdf")