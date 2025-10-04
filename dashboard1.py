import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="NTPC Coal Cost Analysis Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .anomaly-alert {
        background-color: #ffebee;
        border: 1px solid #f44336;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-alert {
        background-color: #e8f5e8;
        border: 1px solid #4caf50;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Benchmark class for comparison data
class BenchmarkData:
    def __init__(self):
        # Industry benchmarks (INR per ton)
        self.industry_standard = 2500  # Open-cast mining
        self.cil_benchmark = 1391     # Coal India Limited average
        self.api2_benchmark = 10120   # Australian international (A$184 × 55)
        
    def get_cil_benchmark(self):
        return self.cil_benchmark
    
    def get_api2_benchmark(self):
        return self.api2_benchmark
        
    def get_cost_reduction_target(self):
        return 15  # 15% improvement target
    
    def get_domestic_coal_average(self):
        return 2200  # Domestic coal average
    
    def get_national_average(self):
        return self.cil_benchmark
    
    def get_comprehensive_comparison(self):
        return {
            'industry_standard': self.industry_standard,
            'cil_benchmark': self.cil_benchmark,
            'domestic_average': self.get_domestic_coal_average(),
            'australian_intl': self.api2_benchmark
        }
    
    def get_benchmark_table_data(self):
        return [
            {
                'Category': 'Industry Standard',
                'Geography/Scope': 'India - Open-cast mining',
                'Benchmark': f'₹{self.industry_standard:,}/ton',
                'Year/Period': '2025',
                'Source': 'Times of India - SCCL CMD Interview',
                'URL': 'https://timesofindia.com'
            },
            {
                'Category': 'National Average',
                'Geography/Scope': 'India - Coal India Limited',
                'Benchmark': f'₹{self.cil_benchmark:,}/ton',
                'Year/Period': '2025',
                'Source': 'Government of India Rajya Sabha',
                'URL': 'https://rajyasabha.nic.in'
            },
            {
                'Category': 'International Benchmark',
                'Geography/Scope': 'Australia - Mining costs',
                'Benchmark': f'₹{self.api2_benchmark:,}/ton',
                'Year/Period': '2023-24',
                'Source': 'IEEFA Analysis',
                'URL': 'https://ieefa.org'
            }
        ]
import pandas as pd
import streamlit as st

@st.cache_data
def load_data_from_path():
    """Load and cache the Excel data directly from local path"""
    try:
        file_path = r"C:\Users\J RISHI KRISHNA\Downloads\bot\coal_cost_dashboard.xlsx"  # <-- make sure it's .xlsx not .py

        # Load all sheets
        coal_stock = pd.read_excel(file_path, sheet_name='Daywise_CoalStock')
        coal_consumption = pd.read_excel(file_path, sheet_name='Daywise_CoalConsumption')
        coal_receipt = pd.read_excel(file_path, sheet_name='Daywise_CoalReceipt_C&FCost')
        gcv_data = pd.read_excel(file_path, sheet_name='Daywise_GCVData')
        siding_details = pd.read_excel(file_path, sheet_name='Siding Details')
        mine_code = pd.read_excel(file_path, sheet_name='Mine Code')
        
        return {
            'coal_stock': coal_stock,
            'coal_consumption': coal_consumption,
            'coal_receipt': coal_receipt,
            'gcv_data': gcv_data,
            'siding_details': siding_details,
            'mine_code': mine_code
        }
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None
        
def calculate_ntpc_cost_metrics_new(data):
    """Calculate cost metrics specifically for NTPC vendors including freight costs"""
    if data is None:
        return None
    
    coal_receipt = data['coal_receipt']
    
    # Filter out Sell transactions - only consider Purchase transactions (Customer Name is empty/NaN)
    if 'Customer Name' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Customer Name'].isna()]
    
    # Filter for NTPC vendors only
    if 'Coal Vendor' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Coal Vendor'].str.contains('NTPC', case=False, na=False)]
    
    # Calculate cost per unit metrics including freight
    cost_metrics = {}
    
    # Basic cost calculations with freight included
    if 'GR Qty' in coal_receipt.columns and 'Gross Total (Coal_Z_TOT) P Val' in coal_receipt.columns and 'Gross Total (Rail_Z_TOT) P Val' in coal_receipt.columns:
        # Filter out zero quantities
        valid_data = coal_receipt[(coal_receipt['GR Qty'] > 0) & (coal_receipt['Gross Total (Coal_Z_TOT) P Val'] > 0)]
        
        if len(valid_data) > 0:
            # Calculate total cost (coal + freight)
            total_coal_cost = valid_data['Gross Total (Coal_Z_TOT) P Val'].sum()
            total_freight_cost = valid_data['Gross Total (Rail_Z_TOT) P Val'].sum()
            total_cost = total_coal_cost + total_freight_cost
            total_volume = valid_data['GR Qty'].sum()
            
            cost_metrics['avg_cost_per_ton'] = total_cost / total_volume
            cost_metrics['avg_coal_cost_per_ton'] = total_coal_cost / total_volume
            cost_metrics['avg_freight_per_ton'] = total_freight_cost / total_volume
            cost_metrics['total_coal_received'] = total_volume
            cost_metrics['total_coal_cost'] = total_coal_cost
            cost_metrics['total_freight_cost'] = total_freight_cost
            cost_metrics['total_cost'] = total_cost
    
    return cost_metrics

def show_ntpc_cost_analysis_new(data, cost_metrics):
    """NTPC Cost Analysis New Tab - Includes freight costs in calculations"""
    st.header("🏢 NTPC Cost Analysis Dashboard")
    st.markdown("**Comprehensive cost analysis including freight costs for accurate total cost per tonne calculations**")
    
    if data is None:
        st.error("No data available for analysis")
        return
    
    coal_receipt = data['coal_receipt']
    
    # Filter out Sell transactions - only consider Purchase transactions (Customer Name is empty/NaN)
    if 'Customer Name' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Customer Name'].isna()]
    
    # Filter for NTPC vendors only
    if 'Coal Vendor' in coal_receipt.columns:
        ntpc_coal_receipt = coal_receipt[coal_receipt['Coal Vendor'].str.contains('NTPC', case=False, na=False)]
        if ntpc_coal_receipt.empty:
            st.warning("⚠️ No NTPC vendor data found in the dataset.")
            return
    else:
        st.error("❌ Coal Vendor column not found in the data.")
        return
    
    # Executive Summary Section
    st.markdown("---")
    st.subheader("📈 Executive Summary")
    
    # Create a more visually appealing layout with cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        current_cost = cost_metrics.get('avg_cost_per_ton', 0)
        st.metric(
            "💰 Total Cost/Ton",
            f"₹{current_cost:,.2f}",
            delta=None,
            help="NTPC's total cost per tonne (Coal + Freight)"
        )
    
    with col2:
        coal_cost_per_ton = cost_metrics.get('avg_coal_cost_per_ton', 0)
        st.metric(
            "⛏️ Coal Cost/Ton",
            f"₹{coal_cost_per_ton:,.2f}",
            delta=None,
            help="NTPC's coal cost per tonne (excluding freight)"
        )
    
    with col3:
        freight_cost_per_ton = cost_metrics.get('avg_freight_per_ton', 0)
        st.metric(
            "🚚 Freight Cost/Ton",
            f"₹{freight_cost_per_ton:,.2f}",
            delta=None,
            help="NTPC's freight cost per tonne"
        )
    
    with col4:
        total_volume = cost_metrics.get('total_coal_received', 0)
        st.metric(
            "📦 Total Volume",
            f"{total_volume:,.0f} tons",
            delta=None,
            help="Total NTPC coal volume"
        )
    
    # Cost Breakdown Section
    st.markdown("---")
    st.subheader("💰 Cost Breakdown Analysis")
    
    # Calculate cost breakdown percentages
    total_cost = cost_metrics.get('total_cost', 0)
    coal_cost = cost_metrics.get('total_coal_cost', 0)
    freight_cost = cost_metrics.get('total_freight_cost', 0)
    
    if total_cost > 0:
        coal_pct = (coal_cost / total_cost * 100)
        freight_pct = (freight_cost / total_cost * 100)
        
        # Display cost breakdown in a more appealing way
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Cost Distribution")
            breakdown_data = {
                'Coal Cost': coal_cost,
                'Freight Cost': freight_cost
            }
            
            fig_breakdown = px.pie(
                values=list(breakdown_data.values()),
                names=list(breakdown_data.keys()),
                title="NTPC Cost Breakdown (Coal vs Freight)",
                color_discrete_sequence=['#2E8B57', '#FF6B6B']
            )
            fig_breakdown.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_breakdown, use_container_width=True)
        
        with col2:
            st.markdown("#### 📈 Cost Summary")
            st.markdown(f"""
            **Total Cost**: ₹{total_cost:,.2f}
            
            **Coal Cost**: ₹{coal_cost:,.2f} ({coal_pct:.1f}%)
            
            **Freight Cost**: ₹{freight_cost:,.2f} ({freight_pct:.1f}%)
            
            **Total Volume**: {total_volume:,.0f} tons
            
            **Cost per Ton**: ₹{current_cost:,.2f}
            """)
    
    # Benchmark Comparison Section
    st.markdown("---")
    st.subheader("🎯 Benchmark Comparison")
    st.markdown("**Comparison against industry standards and international benchmarks**")
    
    # Note about benchmark methodology
    st.info("ℹ️ **Note**: Benchmark comparisons use coal costs only (excluding freight) as benchmarks are based on coal production costs")
    
    # Calculate coal cost per ton for benchmark comparison
    coal_cost_per_ton = cost_metrics.get('avg_coal_cost_per_ton', 0)
    
    # Get benchmark values
    benchmarks = BenchmarkData()
    industry_benchmark = 2500  # Industry-standard benchmark (Open-cast)
    cil_benchmark = benchmarks.get_cil_benchmark()  # National average (CIL)
    australian_benchmark = benchmarks.get_api2_benchmark()  # Australian international
    
    # Benchmark comparison metrics in a more organized layout
    st.markdown("#### 📊 Performance vs Benchmarks")
    
    # Create a more visually appealing comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🏢 NTPC Performance**")
        st.metric(
            "NTPC Coal Cost",
            f"₹{coal_cost_per_ton:,.0f}/ton",
            help="NTPC's coal cost per tonne (excluding freight)"
        )
    
    with col2:
        st.markdown("**📈 Benchmark Comparisons**")
        
        # Industry Standard Comparison
        delta_industry = coal_cost_per_ton - industry_benchmark
        delta_industry_pct = (delta_industry / industry_benchmark * 100) if industry_benchmark > 0 else 0
        delta_color = "inverse" if delta_industry > 0 else "normal"
        
        st.metric(
            "vs Industry Standard",
            f"₹{industry_benchmark:,}/ton",
            delta=f"{delta_industry:,.0f} ({delta_industry_pct:+.1f}%)",
            delta_color=delta_color,
            help="Industry-standard benchmark (Open-cast method)"
        )
    
    # Additional benchmark comparisons in a row
    col1, col2 = st.columns(2)
    
    with col1:
        # National Average (CIL) Comparison
        delta_cil = coal_cost_per_ton - cil_benchmark
        delta_cil_pct = (delta_cil / cil_benchmark * 100) if cil_benchmark > 0 else 0
        delta_color = "inverse" if delta_cil > 0 else "normal"
        
        st.metric(
            "vs National Avg (CIL)",
            f"₹{cil_benchmark:,.0f}/ton",
            delta=f"{delta_cil:,.0f} ({delta_cil_pct:+.1f}%)",
            delta_color=delta_color,
            help="National average cost of production (Coal India Limited)"
        )
    
    with col2:
        # Australian International Comparison
        delta_australian = coal_cost_per_ton - australian_benchmark
        delta_australian_pct = (delta_australian / australian_benchmark * 100) if australian_benchmark > 0 else 0
        delta_color = "inverse" if delta_australian > 0 else "normal"
        
        st.metric(
            "vs Australian Intl",
            f"₹{australian_benchmark:,.0f}/ton",
            delta=f"{delta_australian:,.0f} ({delta_australian_pct:+.1f}%)",
            delta_color=delta_color,
            help="International benchmark (Australian unit mining cost)"
        )
    
    # Create comparison chart (coal costs only)
    st.markdown("#### 📊 Coal Cost vs Benchmarks Comparison")
    
    comparison_data = {
        'NTPC Coal Cost': coal_cost_per_ton,
        'Industry Standard': industry_benchmark,
        'National Average (CIL)': cil_benchmark,
        'Australian International': australian_benchmark
    }
    
    # Create DataFrame for color scaling
    df_comparison = pd.DataFrame(list(comparison_data.items()), columns=['Benchmark', 'Cost'])
    
    # Use color scaling: green for lower values, red for higher values
    fig = px.bar(
        df_comparison,
        x='Benchmark',
        y='Cost',
        title="NTPC Coal Cost vs Key Benchmarks (Coal Costs Only) - Color Scale: Green=Lower, Red=Higher",
        color='Cost',
        color_continuous_scale='RdYlGn_r',  # Red-Yellow-Green reversed (green=low, red=high)
        text=[f"₹{v:,.0f}" for v in comparison_data.values()]
    )
    
    fig.update_layout(
        xaxis_title="Benchmark Source",
        yaxis_title="Cost per Ton (₹)",
        xaxis_tickangle=45,
        showlegend=False,
        coloraxis_colorbar=dict(
            title="Cost (₹)",
            tickformat=",.0f"
        )
    )
    
    fig.update_traces(textposition='outside')
    st.plotly_chart(fig, use_container_width=True)
    
    # Time series analysis
    st.subheader("📈 NTPC Cost Trends Over Time")
    st.info("ℹ️ **Note**: Cost trends include both coal costs and freight costs for comprehensive analysis")
    
    if 'Entry Dt' in ntpc_coal_receipt.columns:
        # Daily cost analysis for NTPC vendors only
        daily_costs = ntpc_coal_receipt.groupby('Entry Dt').agg({
            'Gross Total (Coal_Z_TOT) P Val': 'sum',
            'Gross Total (Rail_Z_TOT) P Val': 'sum',
            'GR Qty': 'sum'
        }).reset_index()
        
        daily_costs['Total Cost'] = daily_costs['Gross Total (Coal_Z_TOT) P Val'] + daily_costs['Gross Total (Rail_Z_TOT) P Val']
        daily_costs['Cost per Ton'] = daily_costs['Total Cost'] / daily_costs['GR Qty']
        
        # Plot cost trends
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Daily Total Cost', 'Cost per Ton Trend'),
            vertical_spacing=0.1
        )
        
        fig.add_trace(
            go.Scatter(x=daily_costs['Entry Dt'], y=daily_costs['Total Cost'], 
                      mode='lines+markers', name='Total Cost', line=dict(color='#1f77b4')),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=daily_costs['Entry Dt'], y=daily_costs['Cost per Ton'], 
                      mode='lines+markers', name='Cost per Ton', line=dict(color='#ff7f0e')),
            row=2, col=1
        )
        
        fig.update_layout(height=600, showlegend=True)
        st.plotly_chart(fig, width='stretch')
    
    # Comprehensive comparison with major coal miners and international benchmarks
    st.subheader("🎯 Comprehensive Benchmark Comparison")
    
    benchmark_data = BenchmarkData()
    comprehensive_data = benchmark_data.get_comprehensive_comparison()
    comprehensive_data['ntpc_current'] = cost_metrics.get('avg_cost_per_ton', 0)
    
    # Create comprehensive comparison chart with color scaling
    df_comprehensive = pd.DataFrame(list(comprehensive_data.items()), columns=['Benchmark', 'Cost'])
    
    # Use color scaling: green for lower values, red for higher values
    fig = px.bar(
        df_comprehensive,
        x='Benchmark',
        y='Cost',
        title="NTPC vs Major Coal Miners & International Benchmarks (Color Scale: Green=Lower, Red=Higher)",
        color='Cost',
        color_continuous_scale='RdYlGn_r',  # Red-Yellow-Green reversed (green=low, red=high)
        text=[f"₹{v:,.0f}" for v in comprehensive_data.values()]
    )
    
    fig.update_layout(
        xaxis_title="Benchmark Source",
        yaxis_title="Cost per Ton (₹)",
        xaxis_tickangle=45,
        coloraxis_colorbar=dict(
            title="Cost (₹)",
            tickformat=",.0f"
        )
    )
    
    fig.update_traces(textposition='outside')
    st.plotly_chart(fig, use_container_width=True)
    
    # Benchmark information with reference URLs
    with st.expander("📋 Benchmark Information & References"):
        # Get benchmark table data from CSV
        table_data = benchmark_data.get_benchmark_table_data()
        
        st.markdown("**📊 Benchmark Information from Verified Sources:**")
        
        # Create a formatted table with URLs
        for item in table_data:
            category = item['Category']
            geography = item['Geography/Scope']
            benchmark = item['Benchmark']
            year = item['Year/Period']
            source = item['Source']
            url = item['URL']
            
            # Create clickable link if URL exists
            if url and url.strip():
                source_link = f"[{source}]({url})"
            else:
                source_link = source
            
            st.markdown(f"""
            **{category}** - {geography}
            - **Benchmark**: {benchmark}
            - **Period**: {year}
            - **Source**: {source_link}
            """)
        
        st.markdown("""
        **📚 Additional Information:**
        - All benchmarks are extracted from official sources and verified references
        - Cost values are converted to INR where applicable
        - International benchmarks include currency conversion factors
        - Click on source links for detailed information and verification
        """)
    
    # Data coverage information
    total_ntpc_purchase_rows = len(ntpc_coal_receipt)
    st.info(f"📊 **Data Coverage**: {total_ntpc_purchase_rows} NTPC Purchase transactions (Sell transactions excluded)")

def main():
    # Header
    st.markdown('<h1 class="main-header">⚡ NTPC Coal Cost Analysis Dashboard</h1>', unsafe_allow_html=True)
    
    # File upload section
    st.subheader("📁 Data Upload")
    uploaded_file = st.file_uploader(
        "Upload your Excel file (Dadri_Data_April.xlsx format)",
        type=['xlsx', 'xls'],
        help="Please upload the Excel file containing coal data with the required sheets"
    )
    
    if uploaded_file is not None:
        # Load data from uploaded file
        data = load_data_from_upload(uploaded_file)
        
        if data is None:
            st.error("Failed to load data. Please check the file format and required sheets.")
            return
        
        st.success("✅ Data loaded successfully!")
        
        # Calculate NTPC-specific cost metrics with freight included
        ntpc_cost_metrics_new = calculate_ntpc_cost_metrics_new(data)
        
        if ntpc_cost_metrics_new:
            # Display the dashboard
            show_ntpc_cost_analysis_new(data, ntpc_cost_metrics_new)
        else:
            st.warning("Unable to calculate cost metrics. Please check if the data contains NTPC vendor information.")
    
    else:
        # Instructions for file upload
        st.info("""
        👆 **Please upload your Excel file to begin the analysis**
        
        **Required Excel file sheets:**
        - Daywise_CoalStock
        - Daywise_CoalConsumption  
        - Daywise_CoalReceipt_C&FCost
        - Daywise_GCVData
        - Siding Details
        - Mine Code
        
        **Expected columns in CoalReceipt sheet:**
        - Coal Vendor
        - GR Qty
        - Gross Total (Coal_Z_TOT) P Val
        - Gross Total (Rail_Z_TOT) P Val
        - Entry Dt
        - Customer Name (optional)
        """)

if __name__ == "__main__":
    main()