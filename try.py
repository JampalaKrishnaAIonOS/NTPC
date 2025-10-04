import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
 
st.set_page_config(page_title="April Coal Cost Analysis", layout="wide")
 
st.header("🌍 Average Cost per Metric Ton – April 2025")
 
# -------------------------
# Load Data
# -------------------------
@st.cache_data
def load_data():
    return pd.read_excel("dadri.xlsx")
 
df = load_data()
df['Entry Dt'] = pd.to_datetime(df['Entry Dt'], errors="coerce")
 
# -------------------------
# Filter April Data
# -------------------------
april_df = df[df['Entry Dt'].dt.month == 4]
 
if april_df.empty:
    st.warning("No data available for April 2025. Please check the 'Entry Dt' column or data file.")
    st.stop()
 
total_qty = april_df['GR Qty'].sum()
 
# Dynamically find columns
coal_total_col = next((c for c in df.columns if "Gross Total (Coal_Z_TOT" in c), None)
rail_total_col = next((c for c in df.columns if "Gross Total (Rail_Z_TOT" in c), None)
basic_col = next((c for c in df.columns if "Basic (Coal_PR00) P Val" in c), None)
taxable_coal_col = next((c for c in df.columns if "Total Taxable Amount (Coal_A_TOT) P Val" in c), None)
gst_coal_col = next((c for c in df.columns if "Total GST Amount (Coal_C_TOT) P Val" in c), None)
gst_rail_col = next((c for c in df.columns if "Total GST Amount (Rail_C_TOT) P Val" in c), None)
 
if not all([coal_total_col, rail_total_col, basic_col, taxable_coal_col, gst_coal_col, gst_rail_col]):
    st.error("One or more required columns are missing. Please check the data file.")
    st.stop()
 
# -------------------------
# Top Metrics
# -------------------------
total_value = april_df[coal_total_col].sum() + april_df[rail_total_col].sum()
 
if total_qty > 0:
    cost_per_mt = total_value / total_qty
    coal_cost_per_mt = april_df[coal_total_col].sum() / total_qty
    freight_cost_per_mt = april_df[rail_total_col].sum() / total_qty
 
    col1, col2, col3 = st.columns(3)
    col1.metric("April Avg Landed Cost per MT", f"₹ {cost_per_mt:,.0f}")
    col2.metric("Avg Coal Cost per MT", f"₹ {coal_cost_per_mt:,.0f}")
    col3.metric("Avg Freight Cost per MT", f"₹ {freight_cost_per_mt:,.0f}")
 
    st.write(f"**Total Quantity (MT):** {total_qty:,.0f}")
    st.write(f"**Total Invoice Value (Landed):** ₹ {total_value:,.0f}")
else:
    st.warning("No valid quantity data for April 2025.")
    st.stop()
 
# -------------------------
# Variants
# -------------------------
st.subheader("📊 Variants of Average Cost per MT (Overall)")
basic_avg = april_df[basic_col].sum() / total_qty
taxable_coal_avg = april_df[taxable_coal_col].sum() / total_qty
gst_coal_avg = april_df[gst_coal_col].sum() / total_qty
gross_coal_avg = april_df[coal_total_col].sum() / total_qty
gross_rail_avg = april_df[rail_total_col].sum() / total_qty
gst_rail_avg = april_df[gst_rail_col].sum() / total_qty
landed_avg = cost_per_mt
 
variants = {
    "Basic Cost per MT (Core Coal)": f"₹ {basic_avg:,.0f}",
    "Taxable Coal Cost per MT (Basic + Charges)": f"₹ {taxable_coal_avg:,.0f}",
    "GST on Coal per MT": f"₹ {gst_coal_avg:,.0f}",
    "Gross Coal Cost per MT (Incl GST on Coal)": f"₹ {gross_coal_avg:,.0f}",
    "Gross Freight Cost per MT (Incl GST on Freight)": f"₹ {gross_rail_avg:,.0f}",
    "GST on Freight per MT": f"₹ {gst_rail_avg:,.0f}",
    "Full Landed Cost per MT (Coal + Freight)": f"₹ {landed_avg:,.0f}"
}
 
variants_df = pd.DataFrame(list(variants.items()), columns=["Variant", "Average Cost per MT"])
st.dataframe(variants_df)
 
# -------------------------
# Coal vs Freight Breakdown
# -------------------------
st.subheader("📊 Coal vs Freight Cost Breakdown (April)")
breakdown_df = pd.DataFrame({
    "Component": ["Coal Cost", "Freight Cost"],
    "₹ per MT": [coal_cost_per_mt, freight_cost_per_mt]
})
 
st.dataframe(breakdown_df)
 
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    fig, ax = plt.subplots(figsize=(3, 3))
    ax.pie(
        breakdown_df["₹ per MT"],
        labels=breakdown_df["Component"],
        autopct="%1.1f%%",
        startangle=90,
        colors=["#1f77b4", "#ff7f0e"]
    )
    ax.set_title("Coal vs Freight Share")
    st.pyplot(fig)
 
# -------------------------
# Benchmark Prices (Coal Only)
# -------------------------
benchmark_prices = {
    "G01": 8117, "G02": 5677, "G03": 5381, "G04": 5352, "G05": 5174,
    "G06": 4635, "G07": 3242, "G08": 3074, "G09": 2684, "G10": 2441,
    "G11": 1813, "G12": 1585, "G13": 1640, "G14": 1285, "G15": 1127,
    "G16": 757, "G17": 734, "ST-I": 15955, "ST-II": 1445,
    "W-I": 5161, "W-II": 4607, "W-III": 3851, "W-IV": 3195
}
 
# Coal Cost per MT only
april_df['Coal Cost per MT'] = april_df[coal_total_col] / april_df['GR Qty']
grade_avg_coal_cost = april_df.groupby('IV Grade')['Coal Cost per MT'].mean().reset_index()
overall_avg_coal_cost = april_df['Coal Cost per MT'].mean()
 
# Merge with benchmark
grade_avg_coal_cost = grade_avg_coal_cost.merge(
    pd.DataFrame(list(benchmark_prices.items()), columns=['IV Grade', 'Benchmark RP']),
    on='IV Grade', how='left'
)
 
st.subheader("📊 Average Coal Cost per MT by Grade vs Benchmark")
st.write(f"**Overall Avg Coal Cost per MT:** ₹ {overall_avg_coal_cost:,.0f}")
st.dataframe(grade_avg_coal_cost)
 
# Chart: Actual Coal vs Benchmark
if not grade_avg_coal_cost.empty:
    fig, ax = plt.subplots(figsize=(6, 3))
    x = range(len(grade_avg_coal_cost))
    ax.bar([i - 0.2 for i in x], grade_avg_coal_cost['Coal Cost per MT'], width=0.4, label="Actual Coal Cost")
    ax.bar([i + 0.2 for i in x], grade_avg_coal_cost['Benchmark RP'], width=0.4, label="Benchmark RP")
    ax.axhline(y=overall_avg_coal_cost, color='r', linestyle='--', label="Overall Avg Coal Cost")
    ax.set_xticks(x)
    ax.set_xticklabels(grade_avg_coal_cost['IV Grade'], rotation=45)
    ax.set_ylabel("₹ per MT")
    ax.set_title("April 2025 - Actual Coal Cost vs Benchmark RP by Grade")
    ax.legend()
    st.pyplot(fig)
 
# -------------------------
# Source
# -------------------------
st.write("**Source of Benchmark Prices:** [Coal India - Notified Coal Index (NCI)](https://coal.gov.in/sites/default/files/2025-06/03-06-2025a-nci.pdf)")