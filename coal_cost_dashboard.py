import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from benchmark_loader import get_benchmarks
from anil import show_april_cost_analysis    
from avoidable_costs_streamlit import load_avoidable_costs_data, process_avoidable_costs_data, create_category_stack_chart, create_category_summary_chart
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="NTPC Coal Cost Optimization Dashboard",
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

@st.cache_data
def load_data():
    """Load and cache the Excel data"""
    try:
        file_path = 'data/Dadri_Data_April.xlsx'
        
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

def calculate_cost_metrics(data, vendor_filter=None):
    """Calculate key cost metrics from the data with optional vendor filtering"""
    if data is None:
        return None
    
    coal_receipt = data['coal_receipt']
    
    # Filter out Sell transactions - only consider Purchase transactions (Customer Name is empty/NaN)
    if 'Customer Name' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Customer Name'].isna()]
    
    # Apply vendor filter if specified
    if vendor_filter and 'Coal Vendor' in coal_receipt.columns:
        if vendor_filter == 'NTPC':
            # Filter for NTPC vendors (case-insensitive)
            coal_receipt = coal_receipt[coal_receipt['Coal Vendor'].str.contains('NTPC', case=False, na=False)]
        else:
            # Filter for specific vendor
            coal_receipt = coal_receipt[coal_receipt['Coal Vendor'] == vendor_filter]
    
    # Calculate cost per unit metrics
    cost_metrics = {}
    
    # Basic cost calculations
    if 'GR Qty' in coal_receipt.columns and 'Gross Total (Coal_Z_TOT) P Val' in coal_receipt.columns:
        # Filter out zero quantities
        valid_data = coal_receipt[(coal_receipt['GR Qty'] > 0) & (coal_receipt['Gross Total (Coal_Z_TOT) P Val'] > 0)]
        
        if len(valid_data) > 0:
            cost_metrics['avg_cost_per_ton'] = valid_data['Gross Total (Coal_Z_TOT) P Val'].sum() / valid_data['GR Qty'].sum()
            cost_metrics['total_coal_received'] = valid_data['GR Qty'].sum()
            cost_metrics['total_coal_cost'] = valid_data['Gross Total (Coal_Z_TOT) P Val'].sum()
    
    # Freight cost analysis
    if 'Gross Total (Rail_Z_TOT) P Val' in coal_receipt.columns:
        cost_metrics['total_freight_cost'] = coal_receipt['Gross Total (Rail_Z_TOT) P Val'].sum()
        if cost_metrics.get('total_coal_received', 0) > 0:
            cost_metrics['avg_freight_per_ton'] = cost_metrics['total_freight_cost'] / cost_metrics['total_coal_received']
    
    return cost_metrics

def calculate_ntpc_cost_metrics(data):
    """Calculate cost metrics specifically for NTPC vendors"""
    return calculate_cost_metrics(data, vendor_filter='NTPC')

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

def detect_anomalies(data, columns_to_analyze):
    """Detect anomalies in the data using Isolation Forest"""
    if data is None or len(data) == 0:
        return pd.DataFrame()
    
    # Prepare data for anomaly detection
    numeric_data = data[columns_to_analyze].select_dtypes(include=[np.number])
    numeric_data = numeric_data.fillna(numeric_data.median())
    
    if len(numeric_data) == 0:
        return pd.DataFrame()
    
    # Standardize the data
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(numeric_data)
    
    # Apply Isolation Forest
    iso_forest = IsolationForest(contamination=0.1, random_state=42)
    anomaly_labels = iso_forest.fit_predict(scaled_data)
    
    # Create results dataframe
    result = data.copy()
    result['anomaly'] = anomaly_labels == -1
    result['anomaly_score'] = iso_forest.decision_function(scaled_data)
    
    return result

def main():
    # Header
    st.markdown('<h1 class="main-header">⚡ NTPC Coal Cost Optimization Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    data = load_data()
    
    if data is None:
        st.error("Failed to load data. Please check the data file.")
        return
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    tab = st.sidebar.selectbox(
        "Select Analysis Tab",
        ["NTPC Cost Analysis", "NTPC Cost Analysis New", "Vendor Comparison", "Vendor Comparison New", "AI Suggestions", "Operations","April Cost Analysis-First" ]
    )
    
    # Calculate cost metrics
    cost_metrics = calculate_cost_metrics(data)
    
    # Display key metrics in sidebar
    if cost_metrics:
        st.sidebar.markdown("### Key Metrics")
        total_coal_received = cost_metrics.get('total_coal_received', 0)
        total_coal_cost = cost_metrics.get('total_coal_cost', 0)
        avg_cost_per_ton = cost_metrics.get('avg_cost_per_ton', 0)
        avg_freight_per_ton = cost_metrics.get('avg_freight_per_ton', 0)
        
        # Calculate percentages for cost metrics
        total_cost = total_coal_cost + cost_metrics.get('total_freight_cost', 0)
        coal_cost_pct = (total_coal_cost / total_cost * 100) if total_cost > 0 else 0
        freight_cost_pct = (cost_metrics.get('total_freight_cost', 0) / total_cost * 100) if total_cost > 0 else 0
        
        st.sidebar.metric("Total Coal Received (Tons)", f"{total_coal_received:,.0f}")
        st.sidebar.metric("Total Coal Cost (₹)", f"{total_coal_cost:,.2f} ({coal_cost_pct:.1f}%)")
        st.sidebar.metric("Avg Cost per Ton (₹)", f"{avg_cost_per_ton:,.2f}")
        st.sidebar.metric("Avg Freight per Ton (₹)", f"{avg_freight_per_ton:,.2f}")
    
    # Main content based on selected tab
    if tab == "NTPC Cost Analysis":
        # Calculate NTPC-specific cost metrics
        ntpc_cost_metrics = calculate_ntpc_cost_metrics(data)
        show_ntpc_cost_analysis(data, ntpc_cost_metrics)
    elif tab == "NTPC Cost Analysis New":
        # Calculate NTPC-specific cost metrics with freight included
        ntpc_cost_metrics_new = calculate_ntpc_cost_metrics_new(data)
        show_ntpc_cost_analysis_new(data, ntpc_cost_metrics_new)
    elif tab == "Vendor Comparison":
        show_vendor_comparison(data)
    elif tab == "Vendor Comparison New":
        show_vendor_comparison_new(data)
    elif tab == "AI Suggestions":
        show_ai_suggestions(data)
    elif tab == "Operations":
        show_operations(data)
    elif tab=="April Cost Analysis-First":
        show_april_cost_analysis()

def show_ntpc_cost_analysis(data, cost_metrics):
    """NTPC Cost Analysis Tab"""
    st.header("📊 NTPC Cost Analysis")
    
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
    
    # Key Performance Indicators
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        current_cost = cost_metrics.get('avg_cost_per_ton', 0)
        st.metric(
            "Current Avg Cost/Ton",
            f"₹{current_cost:,.2f}",
            delta=None,
            help="NTPC's current average cost per tonne"
        )
    
    with col2:
        # Industry standard benchmark
        benchmarks = get_benchmarks()
        industry_benchmark = 2500  # Industry-standard benchmark (Open-cast)
        delta_industry = current_cost - industry_benchmark
        delta_industry_pct = (delta_industry / industry_benchmark * 100) if industry_benchmark > 0 else 0
        
        # Color coding: red if current cost is higher than benchmark
        delta_color = "inverse" if delta_industry > 0 else "normal"
        
        # st.metric(
        #     "vs Industry Standard",
        #     f"₹{industry_benchmark:,}",
        #     delta=f"{delta_industry:,.2f} ({delta_industry_pct:+.1f}%)",
        #     delta_color=delta_color,
        #     help="Industry standard benchmark (Open-cast method) - Red indicates higher cost than benchmark"
        # )
    
    with col3:
        # National average benchmark (CIL)
        cil_benchmark = benchmarks.get_cil_benchmark()
        delta_cil = current_cost - cil_benchmark
        delta_cil_pct = (delta_cil / cil_benchmark * 100) if cil_benchmark > 0 else 0
        
        # Color coding: red if current cost is higher than benchmark
        delta_color = "inverse" if delta_cil > 0 else "normal"
        
        # st.metric(
        #     "vs National Avg",
        #     f"₹{cil_benchmark:,.2f}",
        #     delta=f"{delta_cil:,.2f} ({delta_cil_pct:+.1f}%)",
        #     delta_color=delta_color,
        #     help="National average cost of production (Coal India Limited) - Red indicates higher cost than benchmark"
        # )
    
    with col4:
        # Australian international benchmark
        australian_benchmark = benchmarks.get_api2_benchmark()
        delta_australian = current_cost - australian_benchmark
        delta_australian_pct = (delta_australian / australian_benchmark * 100) if australian_benchmark > 0 else 0
        
        # Color coding: red if current cost is higher than benchmark
        delta_color = "inverse" if delta_australian > 0 else "normal"
        
        # st.metric(
        #     "vs Australian International",
        #     f"₹{australian_benchmark:,.2f}",
        #     delta=f"{delta_australian:,.2f} ({delta_australian_pct:+.1f}%)",
        #     delta_color=delta_color,
        #     help="International benchmark (Australian unit mining cost) - Red indicates higher cost than benchmark"
        # )
    
    with col5:
        # Cost efficiency score based on improvement target
        improvement_target = benchmarks.get_cost_reduction_target()
        target_cost = current_cost * (1 - improvement_target / 100)
        efficiency_score = max(0, 100 - ((current_cost - target_cost) / target_cost * 100))
        # st.metric(
        #     "Cost Efficiency Score",
        #     f"{efficiency_score:.2f}%",
        #     delta=None,
        #     help=f"Based on {improvement_target}% improvement target"
        # )
    
    
    # Key Benchmarks Comparison
    st.subheader("🎯 Key Benchmarks Comparison")
    st.markdown("Comparison of NTPC's cost per tonne against three critical benchmarks")
    
    # Get specific benchmark values
    industry_benchmark = 2500  # Industry-standard benchmark (Open-cast)
    cil_benchmark = benchmarks.get_cil_benchmark()  # National average (CIL)
    australian_benchmark = benchmarks.get_api2_benchmark()  # Australian international
    
    # Create comparison metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "NTPC Current Cost",
            f"₹{current_cost:,.0f}/ton",
            help="NTPC's current average cost per tonne"
        )
    
    with col2:
        # Industry Standard Comparison
        delta_industry = current_cost - industry_benchmark
        delta_industry_pct = (delta_industry / industry_benchmark * 100) if industry_benchmark > 0 else 0
        delta_color = "inverse" if delta_industry > 0 else "normal"
        
        st.metric(
            "vs Industry Standard",
            f"₹{industry_benchmark:,}/ton",
            delta=f"{delta_industry:,.0f} ({delta_industry_pct:+.1f}%)",
            delta_color=delta_color,
            help="Industry-standard benchmark (Open-cast method) - Red indicates higher cost"
        )
    
    with col3:
        # National Average (CIL) Comparison
        delta_cil = current_cost - cil_benchmark
        delta_cil_pct = (delta_cil / cil_benchmark * 100) if cil_benchmark > 0 else 0
        delta_color = "inverse" if delta_cil > 0 else "normal"
        
        st.metric(
            "vs National Average (CIL)",
            f"₹{cil_benchmark:,.0f}/ton",
            delta=f"{delta_cil:,.0f} ({delta_cil_pct:+.1f}%)",
            delta_color=delta_color,
            help="National average cost of production (Coal India Limited) - Red indicates higher cost"
        )
    
    with col4:
        # Australian International Comparison
        delta_australian = current_cost - australian_benchmark
        delta_australian_pct = (delta_australian / australian_benchmark * 100) if australian_benchmark > 0 else 0
        delta_color = "inverse" if delta_australian > 0 else "normal"
        
        st.metric(
            "vs Australian International",
            f"₹{australian_benchmark:,.0f}/ton",
            delta=f"{delta_australian:,.0f} ({delta_australian_pct:+.1f}%)",
            delta_color=delta_color,
            help="International benchmark (Australian unit mining cost) - Red indicates higher cost"
        )
    
    # Create focused comparison chart with color scaling
    st.markdown("#### 📊 Key Benchmarks Comparison Chart")
    
    comparison_data = {
        'NTPC Current': current_cost,
        'Industry Standard': industry_benchmark,
        'National Average (CIL)': cil_benchmark,
        'Australian International': australian_benchmark
    }
    
    # Create DataFrame for color scaling
    import pandas as pd
    df_comparison = pd.DataFrame(list(comparison_data.items()), columns=['Benchmark', 'Cost'])
    
    # Use color scaling: green for lower values, red for higher values
    fig = px.bar(
        df_comparison,
        x='Benchmark',
        y='Cost',
        title="NTPC Cost vs Key Benchmarks (Color Scale: Green=Lower, Red=Higher)",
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
    
    # Benchmark details with sources
    st.markdown("#### 📋 Benchmark Details & Sources")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🏭 Industry Standard Benchmark**
        - **Value**: ₹2,500/ton (Open-cast method)
        - **Source**: Times of India interview with SCCL CMD
        - **Date**: March 4, 2025
        - **Method**: Open-cast mining cost benchmark
        """)
        
        st.markdown("""
        **🇮🇳 National Average Benchmark (CIL)**
        - **Value**: ₹1,391/ton
        - **Source**: Government of India Rajya Sabha reply
        - **Date**: August 18, 2025
        - **Method**: Cost of production (Coal India Limited)
        """)
    
    with col2:
        st.markdown("""
        **🇦🇺 Australian International Benchmark**
        - **Value**: ₹10,120/ton (A$184 × 55)
        - **Source**: IEEFA analysis of Australian miners' unit costs
        - **Date**: 2023-24 (to Dec 2023)
        - **Method**: Company-reported unit mining costs
        """)
        
        st.markdown(f"""
        **📊 Performance Summary**
        - **Industry Standard**: {'Higher' if current_cost > industry_benchmark else 'Lower'} by ₹{abs(delta_industry):,.0f}
        - **National Average**: {'Higher' if current_cost > cil_benchmark else 'Lower'} by ₹{abs(delta_cil):,.0f}
        - **International**: {'Higher' if current_cost > australian_benchmark else 'Lower'} by ₹{abs(delta_australian):,.0f}
        """)
    
    # Cost breakdown analysis
    st.subheader("💰 NTPC Cost Breakdown Analysis")
    
    if 'Gross Total (Coal_Z_TOT) P Val' in ntpc_coal_receipt.columns and 'Gross Total (Rail_Z_TOT) P Val' in ntpc_coal_receipt.columns:
        # Calculate cost components for NTPC vendors only
        total_coal_cost = ntpc_coal_receipt['Gross Total (Coal_Z_TOT) P Val'].sum()
        total_freight_cost = ntpc_coal_receipt['Gross Total (Rail_Z_TOT) P Val'].sum()
        total_cost = total_coal_cost + total_freight_cost
        
        # Prepare data for sunburst visualization
        sunburst_data = {
            "name": "Total Costs",
            "value": float(total_cost),
            "children": []
        }
        
        # Coal cost components (NTPC vendors only)
        coal_components = []
        coal_columns = [col for col in ntpc_coal_receipt.columns if 'Coal_' in col and 'P Val' in col and col != 'Gross Total (Coal_Z_TOT) P Val']
        for col in coal_columns:
            if col in ntpc_coal_receipt.columns:
                component_total = float(ntpc_coal_receipt[col].sum())
                if component_total > 0:
                    coal_components.append({
                        "name": col.replace(' (Coal_', ' (').replace(') P Val', ')'),
                        "value": component_total
                    })
        
        # Freight cost components (NTPC vendors only)
        freight_components = []
        freight_columns = [col for col in ntpc_coal_receipt.columns if 'Rail_' in col and 'P Val' in col and col != 'Gross Total (Rail_Z_TOT) P Val']
        for col in freight_columns:
            if col in ntpc_coal_receipt.columns:
                component_total = float(ntpc_coal_receipt[col].sum())
                if component_total > 0:
                    freight_components.append({
                        "name": col.replace(' (Rail_', ' (').replace(') P Val', ')'),
                        "value": component_total
                    })
        
        # Add Coal and Freight as main categories with their components
        if coal_components and total_coal_cost > 0:
            sunburst_data["children"].append({
                "name": "Coal Costs",
                "value": float(total_coal_cost),
                "children": coal_components
            })
        
        if freight_components and total_freight_cost > 0:
            sunburst_data["children"].append({
                "name": "Freight Costs", 
                "value": float(total_freight_cost),
                "children": freight_components
            })
        
        # Ensure we have at least some data
        if not sunburst_data["children"]:
            sunburst_data["children"].append({
                "name": "No Data Available",
                "value": 1.0
            })
        
        # Convert Python data to JSON for JavaScript
        import json
        sunburst_json = json.dumps(sunburst_data)
        
        # Create D3.js sunburst visualization
        sunburst_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <script src="https://d3js.org/d3.v7.min.js"></script>
            <style>
                .sunburst-container {{
                    width: 100%;
                    height: 600px;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    position: relative;
                }}
                .legend {{
                    position: absolute;
                    top: 20px;
                    right: 20px;
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    max-width: 200px;
                }}
                .legend-freight {{
                    position: absolute;
                    top: 20px;
                    left: 20px;
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    max-width: 200px;
                }}
                .legend-item {{
                    display: flex;
                    align-items: center;
                    margin: 5px 0;
                    cursor: pointer;
                    padding: 3px;
                    border-radius: 3px;
                    transition: background-color 0.2s;
                }}
                .legend-item:hover {{
                    background-color: #f0f0f0;
                }}
                .legend-color {{
                    width: 15px;
                    height: 15px;
                    margin-right: 8px;
                    border-radius: 2px;
                }}
                .legend-category {{
                    font-weight: bold;
                    margin: 10px 0 5px 0;
                    padding: 5px;
                    background-color: #f8f9fa;
                    border-radius: 4px;
                    border-left: 4px solid #007bff;
                }}
                .legend-subcategory {{
                    margin-left: 15px;
                    margin: 3px 0 3px 15px;
                    font-size: 11px;
                }}
                .legend-percentage {{
                    margin-left: auto;
                    font-weight: bold;
                    color: #666;
                }}
                .sunburst {{
                    font-family: Arial, sans-serif;
                }}
                .sunburst text {{
                    font-size: 11px;
                    fill: #333;
                }}
                .sunburst .arc {{
                    stroke: #fff;
                    stroke-width: 1px;
                }}
                .sunburst .arc:hover {{
                    stroke: #000;
                    stroke-width: 2px;
                }}
                .tooltip {{
                    position: absolute;
                    text-align: center;
                    padding: 8px;
                    font: 12px sans-serif;
                    background: rgba(0, 0, 0, 0.8);
                    color: white;
                    border: 0px;
                    border-radius: 8px;
                    pointer-events: none;
                    opacity: 0;
                }}
            </style>
        </head>
        <body>
            <div class="sunburst-container">
                <div id="sunburst"></div>
                <div class="legend" id="legend"></div>
                <div class="legend-freight" id="legend-freight"></div>
            </div>
            
            <script>
                const data = {sunburst_json};
                
                // Validate data
                if (!data || !data.children || data.children.length === 0) {{
                    document.getElementById("sunburst").innerHTML = "<p>No data available for visualization</p>";
                }} else {{
                
                const width = 600;
                const height = 600;
                const radius = Math.min(width, height) / 2;
                
                const svg = d3.select("#sunburst")
                    .append("svg")
                    .attr("width", width)
                    .attr("height", height)
                    .append("g")
                    .attr("transform", `translate(${{width/2}},${{height/2}})`);
                
                const tooltip = d3.select("body").append("div")
                    .attr("class", "tooltip");
                
                const partition = d3.partition()
                    .size([2 * Math.PI, radius]);
                
                const root = d3.hierarchy(data)
                    .sum(d => d.value || 0)
                    .sort((a, b) => (b.value || 0) - (a.value || 0));
                
                partition(root);
                
                // Use separate color scales for Coal and Freight
                const coalColors = ['#1f77b4', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22'];
                const freightColors = ['#ff7f0e', '#17becf', '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3'];
                
                const coalColorScale = d3.scaleOrdinal().range(coalColors);
                const freightColorScale = d3.scaleOrdinal().range(freightColors);
                
                // Function to get color based on category
                function getColor(d) {{
                    if (d.depth === 0) return "#ddd";
                    if (d.depth === 1) {{
                        // Main categories
                        if (d.data.name === "Coal Costs") return "#1f77b4";
                        if (d.data.name === "Freight Costs") return "#ff7f0e";
                        return "#999";
                    }}
                    // Components - use appropriate color scale
                    const parent = d.parent;
                    if (parent && parent.data.name === "Coal Costs") {{
                        return coalColorScale(d.data.name);
                    }} else if (parent && parent.data.name === "Freight Costs") {{
                        return freightColorScale(d.data.name);
                    }}
                    return "#999";
                }}
                
                const arc = d3.arc()
                    .startAngle(d => d.x0)
                    .endAngle(d => d.x1)
                    .padAngle(d => Math.min((d.x1 - d.x0) / 2, 0.005))
                    .padRadius(radius / 3)
                    .innerRadius(d => d.y0)
                    .outerRadius(d => d.y1 - 1);
                
                const paths = svg.selectAll("path")
                    .data(root.descendants())
                    .enter().append("path")
                    .attr("d", arc)
                    .style("fill", d => getColor(d))
                    .style("opacity", 0.8)
                    .on("mouseover", function(event, d) {{
                        tooltip.transition()
                            .duration(200)
                            .style("opacity", .9);
                        tooltip.html(`${{d.data.name}}<br/>₹${{d.value.toLocaleString('en-IN')}}<br/>${{((d.value / root.value) * 100).toFixed(2)}}%`)
                            .style("left", (event.pageX + 10) + "px")
                            .style("top", (event.pageY - 28) + "px");
                    }})
                    .on("mouseout", function(d) {{
                        tooltip.transition()
                            .duration(500)
                            .style("opacity", 0);
                    }});
                
                // Add labels for main categories
                svg.selectAll("text.label")
                    .data(root.descendants().filter(d => d.depth === 1 && d.x1 - d.x0 > 0.1))
                    .enter().append("text")
                    .attr("class", "label")
                    .attr("transform", d => {{
                        const x = (d.x0 + d.x1) / 2 * 180 / Math.PI;
                        const y = (d.y0 + d.y1) / 2;
                        return `rotate(${{x - 90}}) translate(${{y}}) rotate(${{x < 180 ? 0 : 180}})`;
                    }})
                    .attr("text-anchor", "middle")
                    .style("font-size", "14px")
                    .style("font-weight", "bold")
                    .text(d => d.data.name);
                
                // Create legends
                const legend = d3.select("#legend");
                const legendFreight = d3.select("#legend-freight");
                
                // Calculate total for percentage calculations
                const totalValue = root.value;
                
                // Process main categories (Coal Costs, Freight Costs)
                const mainCategories = root.children || [];
                
                // Coal Costs Legend (Right side)
                const coalCategory = mainCategories.find(cat => cat.data.name === "Coal Costs");
                if (coalCategory) {{
                    legend.append("div")
                        .style("font-weight", "bold")
                        .style("margin-bottom", "10px")
                        .style("font-size", "14px")
                        .text("Coal Costs");
                    
                    const coalPercentage = ((coalCategory.value / totalValue) * 100).toFixed(1);
                    
                    // Add main category header
                    const categoryDiv = legend.append("div")
                        .attr("class", "legend-category")
                        .style("display", "flex")
                        .style("justify-content", "space-between")
                        .style("align-items", "center");
                    
                    categoryDiv.append("span")
                        .text(coalCategory.data.name);
                    
                    categoryDiv.append("span")
                        .attr("class", "legend-percentage")
                        .text(coalPercentage + "%");
                    
                    // Add coal components
                    if (coalCategory.children) {{
                        coalCategory.children.forEach(component => {{
                            const componentPercentage = ((component.value / totalValue) * 100).toFixed(1);
                            
                            const componentDiv = legend.append("div")
                                .attr("class", "legend-item legend-subcategory")
                                .style("display", "flex")
                                .style("justify-content", "space-between")
                                .style("align-items", "center");
                            
                            // Add color square
                            componentDiv.append("div")
                                .attr("class", "legend-color")
                                .style("background-color", coalColorScale(component.data.name));
                            
                            // Add component name
                            componentDiv.append("span")
                                .text(component.data.name);
                            
                            // Add percentage
                            componentDiv.append("span")
                                .attr("class", "legend-percentage")
                                .text(componentPercentage + "%");
                            
                            // Add hover effects
                            componentDiv
                                .on("mouseover", function() {{
                                    // Dim all other chords
                                    paths.style("opacity", 0.3);
                                    // Keep current chord at full opacity
                                    paths.filter(d => d.data.name === component.data.name)
                                        .style("opacity", 1);
                                }})
                                .on("mouseout", function() {{
                                    // Reset all chords to normal opacity
                                    paths.style("opacity", 0.8);
                                }});
                        }});
                    }}
                }}
                
                // Freight Costs Legend (Left side)
                const freightCategory = mainCategories.find(cat => cat.data.name === "Freight Costs");
                if (freightCategory) {{
                    legendFreight.append("div")
                        .style("font-weight", "bold")
                        .style("margin-bottom", "10px")
                        .style("font-size", "14px")
                        .text("Freight Costs");
                    
                    const freightPercentage = ((freightCategory.value / totalValue) * 100).toFixed(1);
                    
                    // Add main category header
                    const categoryDiv = legendFreight.append("div")
                        .attr("class", "legend-category")
                        .style("display", "flex")
                        .style("justify-content", "space-between")
                        .style("align-items", "center");
                    
                    categoryDiv.append("span")
                        .text(freightCategory.data.name);
                    
                    categoryDiv.append("span")
                        .attr("class", "legend-percentage")
                        .text(freightPercentage + "%");
                    
                    // Add freight components
                    if (freightCategory.children) {{
                        freightCategory.children.forEach(component => {{
                            const componentPercentage = ((component.value / totalValue) * 100).toFixed(1);
                            
                            const componentDiv = legendFreight.append("div")
                                .attr("class", "legend-item legend-subcategory")
                                .style("display", "flex")
                                .style("justify-content", "space-between")
                                .style("align-items", "center");
                            
                            // Add color square
                            componentDiv.append("div")
                                .attr("class", "legend-color")
                                .style("background-color", freightColorScale(component.data.name));
                            
                            // Add component name
                            componentDiv.append("span")
                                .text(component.data.name);
                            
                            // Add percentage
                            componentDiv.append("span")
                                .attr("class", "legend-percentage")
                                .text(componentPercentage + "%");
                            
                            // Add hover effects
                            componentDiv
                                .on("mouseover", function() {{
                                    // Dim all other chords
                                    paths.style("opacity", 0.3);
                                    // Keep current chord at full opacity
                                    paths.filter(d => d.data.name === component.data.name)
                                        .style("opacity", 1);
                                }})
                                .on("mouseout", function() {{
                                    // Reset all chords to normal opacity
                                    paths.style("opacity", 0.8);
                                }});
                        }});
                    }}
                }}
                }}
            </script>
        </body>
        </html>
        """
        
        st.markdown("#### NTPC Total Cost Breakdown - Sunburst Visualization")
        import streamlit.components.v1 as components
        components.html(sunburst_html, height=650)
        
    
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
    
    # Cost comparison with benchmarks
    st.subheader("🎯 Benchmark Comparison")
    
    # Add benchmark information with reference URLs
    with st.expander("📋 Benchmark Information & References"):
        benchmark_data = get_benchmarks()
        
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
    
    # Comprehensive comparison with major coal miners and international benchmarks
    benchmark_data = get_benchmarks()
    comprehensive_data = benchmark_data.get_comprehensive_comparison()
    comprehensive_data['ntpc_current'] = cost_metrics.get('avg_cost_per_ton', 0)
    
    # Create comprehensive comparison chart with color scaling
    ntpc_current = comprehensive_data['ntpc_current']
    
    # Create DataFrame for color scaling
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
    
    # Avoidable Costs Analysis Section
    st.subheader("💸 Avoidable Costs Analysis")
    st.markdown("Analyze and visualize costs that can potentially be optimized or reduced.")
    
    try:
        # Load avoidable costs data
        avoidable_costs, avoidable_coal_receipt = load_avoidable_costs_data()
        
        if avoidable_costs is not None and avoidable_coal_receipt is not None:
            # Process the data
            results = process_avoidable_costs_data(avoidable_costs, avoidable_coal_receipt)
            
            if results:
                # Summary of avoidable cost categories
                st.markdown("#### Summary of Avoidable Cost Categories")
                summary_data = []
                total_avoidable = sum(details['total_cost'] for details in results.values())
                for category, details in results.items():
                    total_cost = details['total_cost']
                    avg_daily_cost = details['avg_daily_cost']
                    category_pct = (total_cost / total_avoidable * 100) if total_avoidable > 0 else 0
                    summary_data.append({
                        'Category': category,
                        'Total Cost (₹)': f"₹{total_cost:,.2f} ({category_pct:.1f}%)",
                        'Avg Daily Cost (₹)': f"₹{avg_daily_cost:,.2f}"
                    })
                st.dataframe(pd.DataFrame(summary_data), width='stretch')
                
                # Bar chart comparison across categories
                st.markdown("#### Cost Comparison Across Categories")
                category_totals = []
                for category, details in results.items():
                    category_totals.append({
                        'Category': category,
                        'Total Cost (₹)': details['total_cost']
                    })
                
                if category_totals:
                    df_comparison = pd.DataFrame(category_totals)
                    fig_comparison = px.bar(
                        df_comparison,
                        x='Category',
                        y='Total Cost (₹)',
                        title="Total Avoidable Costs by Category",
                        color='Total Cost (₹)',
                        color_continuous_scale='RdYlBu_r',
                        text='Total Cost (₹)'
                    )
                    fig_comparison.update_traces(
                        texttemplate='₹%{text:,.2f}',
                        textposition='outside'
                    )
                    fig_comparison.update_layout(
                        xaxis_title="Category",
                        yaxis_title="Total Cost (₹)",
                        height=500,
                        showlegend=False
                    )
                    fig_comparison.update_yaxes(tickformat=',.2f', tickprefix='₹')
                    st.plotly_chart(fig_comparison, width='stretch')
                
                # Category selection for detailed view
                st.markdown("#### Detailed Category Analysis")
                selected_category = st.selectbox(
                    "Select a Category for Detailed View",
                    list(results.keys()),
                    key="avoidable_category_selector"
                )
                
                if selected_category and selected_category in results:
                    category_details = results[selected_category]
                    st.markdown(f"##### {selected_category} Costs")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        total_category_cost = category_details['total_cost']
                        # Calculate percentage of total avoidable costs
                        total_avoidable = sum(details['total_cost'] for details in results.values())
                        category_pct = (total_category_cost / total_avoidable * 100) if total_avoidable > 0 else 0
                        st.metric(f"Total {selected_category} Cost", f"₹{total_category_cost:,.2f} ({category_pct:.1f}%)")
                    with col2:
                        avg_daily_cost = category_details['avg_daily_cost']
                        st.metric(f"Average Daily {selected_category} Cost", f"₹{avg_daily_cost:,.2f}")
                    
                    # Stacked Bar Chart for selected category
                    if category_details['daily_data'] is not None and not category_details['daily_data'].empty:
                        category_fig = create_category_stack_chart(selected_category, category_details)
                        st.plotly_chart(category_fig, width='stretch')
                    
                    # Component breakdown table
                    st.markdown(f"##### Cost Component Breakdown for {selected_category}")
                    if 'columns' in category_details and category_details['columns']:
                        component_costs = []
                        daily_data = category_details['daily_data']
                        total_category_cost = category_details['total_cost']
                        for column in category_details['columns']:
                            if column in daily_data.columns:
                                total_cost = daily_data[column].sum()
                                component_pct = (total_cost / total_category_cost * 100) if total_category_cost > 0 else 0
                                component_costs.append({
                                    'Component': column, 
                                    'Total Cost (₹)': f"₹{total_cost:,.2f} ({component_pct:.1f}%)"
                                })
                        if component_costs:
                            df_component_costs = pd.DataFrame(component_costs)
                            st.dataframe(df_component_costs, width='stretch')
                        else:
                            st.info("No component cost data available.")
                    else:
                        st.info("No component breakdown available for this category.")
                
                # Overall avoidable costs trend
                st.markdown("#### Overall Avoidable Costs Trend")
                all_categories_df = pd.DataFrame()
                for category, details in results.items():
                    if 'daily_data' in details and details['daily_data'] is not None and not details['daily_data'].empty:
                        df_temp = details['daily_data'].copy()
                        df_temp['Date'] = pd.to_datetime(df_temp['Entry Dt'])
                        df_temp['Category'] = category
                        # Calculate total cost for each day by summing all component columns
                        component_cols = [col for col in df_temp.columns if col not in ['Entry Dt', 'Date', 'Category', 'Total']]
                        df_temp['Total_Category_Cost'] = df_temp[component_cols].sum(axis=1)
                        all_categories_df = pd.concat([all_categories_df, df_temp[['Date', 'Category', 'Total_Category_Cost']]])
                
                if not all_categories_df.empty:
                    trend_fig = px.area(
                        all_categories_df,
                        x='Date',
                        y='Total_Category_Cost',
                        color='Category',
                        title="Overall Avoidable Costs Trend by Category",
                        labels={'Total_Category_Cost': 'Total Cost (₹)'},
                        color_discrete_sequence=px.colors.qualitative.Set2
                    )
                    trend_fig.update_layout(
                        xaxis_title="Date",
                        yaxis_title="Cost (₹)",
                        height=500,
                        hovermode='x unified'
                    )
                    trend_fig.update_yaxes(tickformat=',.2f', tickprefix='₹')
                    st.plotly_chart(trend_fig, width='stretch')
                else:
                    st.info("No overall trend data available.")
            else:
                st.info("No avoidable cost data to display.")
        else:
            st.warning("Unable to load avoidable costs data. Please ensure the required Excel files are available.")
    except Exception as e:
        st.error(f"Error loading avoidable costs analysis: {str(e)}")
        st.info("This feature requires 'type_of_costs.xlsx' file in the data directory.")


def show_vendor_comparison(data):
    """Enhanced Vendor Comparison Tab"""
    st.header("🏭 Vendor Comparison")
    st.markdown("Comprehensive analysis of vendor performance across multiple dimensions")
    
    if data is None:
        st.error("No data available for analysis")
        return
    
    coal_receipt = data['coal_receipt']
    
    # Filter out Sell transactions - only consider Purchase transactions (Customer Name is empty/NaN)
    if 'Customer Name' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Customer Name'].isna()]
    
    gcv_data = data.get('gcv_data')
    
    if 'Coal Vendor' not in coal_receipt.columns:
        st.error("Vendor information not available in the data")
        return
    
    # 1. NTPC vs Other Vendors Cost Comparison
    st.subheader("💰 1. NTPC vs Other Vendors - Cost per Tonne Analysis")
    
    # Vendor performance metrics
    vendor_metrics = coal_receipt.groupby('Coal Vendor').agg({
        'GR Qty': 'sum',
        'Gross Total (Coal_Z_TOT) P Val': 'sum',
        'Gross Total (Rail_Z_TOT) P Val': 'sum'
    }).reset_index()
    
    vendor_metrics['Total Cost'] = vendor_metrics['Gross Total (Coal_Z_TOT) P Val'] + vendor_metrics['Gross Total (Rail_Z_TOT) P Val']
    vendor_metrics['Cost per Ton'] = vendor_metrics['Total Cost'] / vendor_metrics['GR Qty']
    vendor_metrics['Market Share'] = (vendor_metrics['GR Qty'] / vendor_metrics['GR Qty'].sum()) * 100
    vendor_metrics['Cost per Ton'] = vendor_metrics['Cost per Ton'].round(2)
    vendor_metrics['Market Share'] = vendor_metrics['Market Share'].round(2)
    
    # Identify NTPC vs Others
    vendor_metrics['Vendor Type'] = vendor_metrics['Coal Vendor'].apply(
        lambda x: 'NTPC' if 'NTPC' in str(x).upper() else 'Other Vendors'
    )
    
    # NTPC vs Others comparison
    col1, col2, col3 = st.columns(3)
    
    ntpc_data = vendor_metrics[vendor_metrics['Vendor Type'] == 'NTPC']
    other_data = vendor_metrics[vendor_metrics['Vendor Type'] == 'Other Vendors']
    
    if not ntpc_data.empty and not other_data.empty:
        ntpc_avg_cost = ntpc_data['Cost per Ton'].mean()
        ntpc_volume = ntpc_data['GR Qty'].sum()
        ntpc_share = ntpc_data['Market Share'].sum()
        
        other_avg_cost = other_data['Cost per Ton'].mean()
        other_volume = other_data['GR Qty'].sum()
        other_share = other_data['Market Share'].sum()
        
        # Calculate cost difference for color coding
        cost_diff = ntpc_avg_cost - other_avg_cost
        delta_color = "inverse" if cost_diff > 0 else "normal"
        
        with col1:
            st.metric(
                "NTPC Avg Cost/Ton", 
                f"₹{ntpc_avg_cost:,.2f}",
                delta=f"{cost_diff:,.2f} vs Others",
                delta_color=delta_color,
                help="Red indicates NTPC cost is higher than other vendors"
            )
        with col2:
            st.metric("NTPC Volume", f"{ntpc_volume:,.0f} Tons")
        with col3:
            st.metric("NTPC Market Share", f"{ntpc_share:.1f}%")
        
        with col1:
            st.metric("Other Vendors Avg Cost/Ton", f"₹{other_avg_cost:,.2f}")
        with col2:
            st.metric("Other Vendors Volume", f"{other_volume:,.0f} Tons")
        with col3:
            st.metric("Other Vendors Market Share", f"{other_share:.1f}%")
    elif not ntpc_data.empty:
        ntpc_avg_cost = ntpc_data['Cost per Ton'].mean()
        ntpc_volume = ntpc_data['GR Qty'].sum()
        ntpc_share = ntpc_data['Market Share'].sum()
        
        with col1:
            st.metric("NTPC Avg Cost/Ton", f"₹{ntpc_avg_cost:,.2f}")
        with col2:
            st.metric("NTPC Volume", f"{ntpc_volume:,.0f} Tons")
        with col3:
            st.metric("NTPC Market Share", f"{ntpc_share:.1f}%")
    elif not other_data.empty:
        other_avg_cost = other_data['Cost per Ton'].mean()
        other_volume = other_data['GR Qty'].sum()
        other_share = other_data['Market Share'].sum()
        
        with col1:
            st.metric("Other Vendors Avg Cost/Ton", f"₹{other_avg_cost:,.2f}")
        with col2:
            st.metric("Other Vendors Volume", f"{other_volume:,.0f} Tons")
        with col3:
            st.metric("Other Vendors Market Share", f"{other_share:.1f}%")
    
    # Cost comparison chart
    fig = px.box(
        vendor_metrics,
        x='Vendor Type',
        y='Cost per Ton',
        title="Cost per Tonne Distribution: NTPC vs Other Vendors",
        color='Vendor Type',
        color_discrete_map={'NTPC': '#1f77b4', 'Other Vendors': '#ff7f0e'}
    )
    fig.update_yaxes(tickformat=',.0f', tickprefix='₹')
    st.plotly_chart(fig, width='stretch')
    
    # 2. Cost per Unit of Calorific Value Analysis
    st.subheader("🔥 2. Cost per Unit of Calorific Value Analysis")
    
    if gcv_data is not None:
        # Check for GCV column (it's called "Gross Calorific Value" in the data)
        gcv_column = None
        if 'Gross Calorific Value' in gcv_data.columns:
            gcv_column = 'Gross Calorific Value'
        elif 'GCV' in gcv_data.columns:
            gcv_column = 'GCV'
        elif 'Billed GCV' in gcv_data.columns:
            gcv_column = 'Billed GCV'
        
        if gcv_column and 'Entry Dt' in gcv_data.columns and 'Entry Dt' in coal_receipt.columns:
            # Create a common key for merging
            gcv_data['Date'] = pd.to_datetime(gcv_data['Entry Dt'])
            coal_receipt['Date'] = pd.to_datetime(coal_receipt['Entry Dt'])
            
            # Calculate total cost for coal receipt data
            coal_receipt['Total Cost'] = coal_receipt['Gross Total (Coal_Z_TOT) P Val'] + coal_receipt['Gross Total (Rail_Z_TOT) P Val']
            coal_receipt['Coal Cost'] = coal_receipt['Gross Total (Coal_Z_TOT) P Val']
            coal_receipt['Freight Cost'] = coal_receipt['Gross Total (Rail_Z_TOT) P Val']
            
            # Merge data
            merged_data = pd.merge(coal_receipt, gcv_data, on='Date', how='left')
            
            # Filter out rows with zero or null GCV values
            merged_data = merged_data[merged_data[gcv_column] > 0]
            
            if not merged_data.empty:
                # Calculate cost per unit of calorific value
                merged_data['Cost per GCV'] = merged_data['Total Cost'] / merged_data[gcv_column]
                merged_data['Coal Cost per GCV'] = merged_data['Coal Cost'] / merged_data[gcv_column]
                merged_data['Freight Cost per GCV'] = merged_data['Freight Cost'] / merged_data[gcv_column]
                
                # Deep Analysis - Vendor-wise GCV analysis
                # Use GR Qty_x (from coal receipt data) for quantity analysis
                gcv_vendor_metrics = merged_data.groupby('Coal Vendor').agg({
                    'GR Qty_x': 'sum',  # Use the coal receipt quantity
                    'Total Cost': 'sum',
                    'Coal Cost': 'sum',
                    'Freight Cost': 'sum',
                    gcv_column: ['mean', 'min', 'max', 'std'],
                    'Cost per GCV': ['mean', 'min', 'max', 'std'],
                    'Coal Cost per GCV': 'mean',
                    'Freight Cost per GCV': 'mean'
                }).reset_index()
                
                # Flatten column names
                gcv_vendor_metrics.columns = ['Coal Vendor', 'Total Qty', 'Total Cost', 'Coal Cost', 'Freight Cost', 
                                            'Avg GCV', 'Min GCV', 'Max GCV', 'GCV Std', 
                                            'Avg Cost per GCV', 'Min Cost per GCV', 'Max Cost per GCV', 'Cost per GCV Std',
                                            'Avg Coal Cost per GCV', 'Avg Freight Cost per GCV']
                
                gcv_vendor_metrics['Vendor Type'] = gcv_vendor_metrics['Coal Vendor'].apply(
                    lambda x: 'NTPC' if 'NTPC' in str(x).upper() else 'Other Vendors'
                )
                
                # Calculate additional metrics
                gcv_vendor_metrics['GCV Range'] = gcv_vendor_metrics['Max GCV'] - gcv_vendor_metrics['Min GCV']
                gcv_vendor_metrics['Cost per GCV Range'] = gcv_vendor_metrics['Max Cost per GCV'] - gcv_vendor_metrics['Min Cost per GCV']
                gcv_vendor_metrics['GCV CV'] = (gcv_vendor_metrics['GCV Std'] / gcv_vendor_metrics['Avg GCV']) * 100
                gcv_vendor_metrics['Cost per GCV CV'] = (gcv_vendor_metrics['Cost per GCV Std'] / gcv_vendor_metrics['Avg Cost per GCV']) * 100
                
                # Round values
                for col in ['Avg GCV', 'Min GCV', 'Max GCV', 'GCV Std', 'Avg Cost per GCV', 'Min Cost per GCV', 
                           'Max Cost per GCV', 'Cost per GCV Std', 'Avg Coal Cost per GCV', 'Avg Freight Cost per GCV',
                           'GCV Range', 'Cost per GCV Range', 'GCV CV', 'Cost per GCV CV']:
                    gcv_vendor_metrics[col] = gcv_vendor_metrics[col].round(2)
                
                # 1. Overall GCV Analysis Summary
                st.markdown("##### 📊 GCV Analysis Summary")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    avg_gcv = merged_data[gcv_column].mean()
                    st.metric("Overall Avg GCV", f"{avg_gcv:.0f} kcal/kg")
                
                with col2:
                    avg_cost_per_gcv = merged_data['Cost per GCV'].mean()
                    st.metric("Overall Avg Cost/GCV", f"₹{avg_cost_per_gcv:.4f}/kcal")
                
                with col3:
                    total_energy = (merged_data['GR Qty_x'] * merged_data[gcv_column]).sum()
                    st.metric("Total Energy Content", f"{total_energy:,.0f} kcal")
                
                with col4:
                    energy_efficiency = (merged_data['Total Cost'].sum() / total_energy) * 1000
                    st.metric("Energy Cost Efficiency", f"₹{energy_efficiency:.2f}/1000kcal")
                
                # 2. GCV Distribution Analysis
                st.markdown("##### 🔥 GCV Distribution Analysis")
                
                # GCV distribution chart
                fig_gcv_dist = px.histogram(
                    merged_data, 
                    x=gcv_column, 
                    nbins=20,
                    title="GCV Distribution Across All Receipts",
                    labels={gcv_column: 'GCV (kcal/kg)', 'count': 'Number of Receipts'}
                )
                fig_gcv_dist.add_vline(x=avg_gcv, line_dash="dash", line_color="red", 
                                     annotation_text=f"Avg: {avg_gcv:.0f}")
                st.plotly_chart(fig_gcv_dist, width='stretch')
                
                # 3. Cost per GCV vs GCV Scatter Plot
                st.markdown("##### 💰 Cost per GCV vs GCV Analysis")
                
                fig_gcv_scatter = px.scatter(
                    merged_data,
                    x=gcv_column,
                    y='Cost per GCV',
                    color='Coal Vendor',
                    size='GR Qty_x',
                    hover_data=['Entry Dt_x', 'GR Qty_x', 'Total Cost'],
                    title="Cost per GCV vs GCV by Vendor",
                    labels={gcv_column: 'GCV (kcal/kg)', 'Cost per GCV': 'Cost per GCV (₹/kcal)'}
                )
                fig_gcv_scatter.update_yaxes(tickformat=',.4f', tickprefix='₹')
                st.plotly_chart(fig_gcv_scatter, width='stretch')
                
                # 4. Vendor-wise GCV Performance
                st.markdown("##### 🏭 Vendor-wise GCV Performance")
                
                # Vendor comparison chart
                fig_vendor_gcv = px.scatter(
                    gcv_vendor_metrics,
                    x='Avg GCV',
                    y='Avg Cost per GCV',
                    color='Vendor Type',
                    size='Total Qty',
                    hover_name='Coal Vendor',
                    hover_data=['Min GCV', 'Max GCV', 'GCV CV', 'Cost per GCV CV'],
                    title="Vendor GCV Performance Matrix",
                    color_discrete_map={'NTPC': '#1f77b4', 'Other Vendors': '#ff7f0e'}
                )
                fig_vendor_gcv.update_xaxes(title="Average GCV (kcal/kg)")
                fig_vendor_gcv.update_yaxes(title="Average Cost per GCV (₹/kcal)", tickformat=',.4f', tickprefix='₹')
                st.plotly_chart(fig_vendor_gcv, width='stretch')
                
                # 5. GCV Quality Analysis
                st.markdown("##### 🎯 GCV Quality Analysis")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # GCV consistency analysis
                    fig_gcv_consistency = px.bar(
                        gcv_vendor_metrics.sort_values('GCV CV'),
                        x='Coal Vendor',
                        y='GCV CV',
                        title="GCV Consistency by Vendor (Lower is Better)",
                        color='GCV CV',
                        color_continuous_scale='RdYlGn_r'
                    )
                    fig_gcv_consistency.update_yaxes(title="GCV Coefficient of Variation (%)")
                    st.plotly_chart(fig_gcv_consistency, width='stretch')
                
                with col2:
                    # Cost per GCV consistency analysis
                    fig_cost_consistency = px.bar(
                        gcv_vendor_metrics.sort_values('Cost per GCV CV'),
                        x='Coal Vendor',
                        y='Cost per GCV CV',
                        title="Cost per GCV Consistency by Vendor (Lower is Better)",
                        color='Cost per GCV CV',
                        color_continuous_scale='RdYlGn_r'
                    )
                    fig_cost_consistency.update_yaxes(title="Cost per GCV CV (%)")
                    st.plotly_chart(fig_cost_consistency, width='stretch')
                
                # 6. Detailed Vendor Performance Table
                st.markdown("##### 📋 Detailed Vendor GCV Performance")
                
                # Prepare display table
                display_cols = ['Coal Vendor', 'Vendor Type', 'Total Qty', 'Avg GCV', 'Min GCV', 'Max GCV', 
                              'GCV Range', 'GCV CV', 'Avg Cost per GCV', 'Min Cost per GCV', 'Max Cost per GCV',
                              'Cost per GCV Range', 'Cost per GCV CV', 'Avg Coal Cost per GCV', 'Avg Freight Cost per GCV']
                
                gcv_display = gcv_vendor_metrics[display_cols].copy()
                gcv_display['Total Qty'] = gcv_display['Total Qty'].apply(lambda x: f"{x:,.0f}")
                gcv_display = gcv_display.sort_values('Avg Cost per GCV')
                
                st.dataframe(gcv_display, width='stretch')
                
                # 7. GCV Efficiency Insights
                st.markdown("##### 💡 GCV Efficiency Insights")
                
                # Find best and worst performers
                best_gcv_vendor = gcv_vendor_metrics.loc[gcv_vendor_metrics['Avg GCV'].idxmax()]
                best_cost_efficiency = gcv_vendor_metrics.loc[gcv_vendor_metrics['Avg Cost per GCV'].idxmin()]
                most_consistent_gcv = gcv_vendor_metrics.loc[gcv_vendor_metrics['GCV CV'].idxmin()]
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                    <div class="success-alert">
                    <h4>🏆 Highest GCV Quality</h4>
                    <p><strong>Vendor:</strong> {best_gcv_vendor['Coal Vendor']}</p>
                    <p><strong>Avg GCV:</strong> {best_gcv_vendor['Avg GCV']:.0f} kcal/kg</p>
                    <p><strong>GCV Range:</strong> {best_gcv_vendor['GCV Range']:.0f} kcal/kg</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="success-alert">
                    <h4>💰 Best Cost Efficiency</h4>
                    <p><strong>Vendor:</strong> {best_cost_efficiency['Coal Vendor']}</p>
                    <p><strong>Cost per GCV:</strong> ₹{best_cost_efficiency['Avg Cost per GCV']:.4f}/kcal</p>
                    <p><strong>Total Volume:</strong> {best_cost_efficiency['Total Qty']:,.0f} tons</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="success-alert">
                    <h4>🎯 Most Consistent GCV</h4>
                    <p><strong>Vendor:</strong> {most_consistent_gcv['Coal Vendor']}</p>
                    <p><strong>GCV CV:</strong> {most_consistent_gcv['GCV CV']:.1f}%</p>
                    <p><strong>Avg GCV:</strong> {most_consistent_gcv['Avg GCV']:.0f} kcal/kg</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # 8. Time-based GCV Analysis
                st.markdown("##### 📅 Time-based GCV Trends")
                
                # Monthly GCV trends
                merged_data['Month'] = merged_data['Date'].dt.to_period('M')
                monthly_gcv = merged_data.groupby('Month').agg({
                    gcv_column: 'mean',
                    'Cost per GCV': 'mean',
                    'GR Qty_x': 'sum'
                }).reset_index()
                monthly_gcv['Month'] = monthly_gcv['Month'].astype(str)
                
                fig_monthly = px.line(
                    monthly_gcv,
                    x='Month',
                    y=[gcv_column, 'Cost per GCV'],
                    title="Monthly GCV and Cost per GCV Trends",
                    labels={'value': 'Value', 'variable': 'Metric'}
                )
                fig_monthly.update_yaxes(tickformat=',.2f')
                st.plotly_chart(fig_monthly, width='stretch')
                
            else:
                st.warning("No valid GCV data found after filtering")
        else:
            st.warning(f"Required columns not found. GCV column: {gcv_column}, Date columns: {'Entry Dt' in gcv_data.columns and 'Entry Dt' in coal_receipt.columns}")
    else:
        st.warning("GCV data not available for calorific value analysis")
    
    # 3. Additional Analytics
    st.subheader("📊 3. Additional Vendor Analytics")
    
    # Market concentration analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### Market Concentration")
        # Calculate Herfindahl-Hirschman Index (HHI)
        market_shares = vendor_metrics['Market Share'] / 100
        hhi = (market_shares ** 2).sum() * 10000
        
        if hhi < 1500:
            concentration_level = "Low Concentration"
            concentration_color = "green"
        elif hhi < 2500:
            concentration_level = "Moderate Concentration"
            concentration_color = "orange"
        else:
            concentration_level = "High Concentration"
            concentration_color = "red"
        
        st.metric("HHI Index", f"{hhi:.0f}")
        st.markdown(f"**Market Structure:** <span style='color:{concentration_color}'>{concentration_level}</span>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("##### Cost Variability Analysis")
        cost_std = vendor_metrics['Cost per Ton'].std()
        cost_mean = vendor_metrics['Cost per Ton'].mean()
        cv = (cost_std / cost_mean) * 100
        
        st.metric("Cost Coefficient of Variation", f"{cv:.1f}%")
        if cv < 10:
            st.success("Low cost variability - consistent pricing")
        elif cv < 20:
            st.warning("Moderate cost variability")
        else:
            st.error("High cost variability - pricing inconsistency")
    
    # Vendor performance matrix
    st.markdown("##### Vendor Performance Matrix")
    
    # Calculate performance scores
    vendor_metrics['Volume Score'] = (vendor_metrics['GR Qty'] / vendor_metrics['GR Qty'].max()) * 100
    vendor_metrics['Cost Score'] = 100 - ((vendor_metrics['Cost per Ton'] - vendor_metrics['Cost per Ton'].min()) / 
                                        (vendor_metrics['Cost per Ton'].max() - vendor_metrics['Cost per Ton'].min()) * 100)
    vendor_metrics['Performance Score'] = (vendor_metrics['Volume Score'] * 0.4 + vendor_metrics['Cost Score'] * 0.6)
    
    # Performance matrix chart
    fig_matrix = px.scatter(
        vendor_metrics,
        x='Volume Score',
        y='Cost Score',
        size='Market Share',
        color='Performance Score',
        hover_name='Coal Vendor',
        title="Vendor Performance Matrix (Volume vs Cost Efficiency)",
        color_continuous_scale='RdYlGn'
    )
    fig_matrix.update_xaxes(title="Volume Score (%)")
    fig_matrix.update_yaxes(title="Cost Efficiency Score (%)")
    st.plotly_chart(fig_matrix, width='stretch')
    
    # Top performers table
    st.markdown("##### Top Performing Vendors")
    top_performers = vendor_metrics.nlargest(10, 'Performance Score')[['Coal Vendor', 'Vendor Type', 'GR Qty', 'Cost per Ton', 'Market Share', 'Performance Score']].copy()
    top_performers['GR Qty'] = top_performers['GR Qty'].apply(lambda x: f"{x:,.0f}")
    top_performers['Cost per Ton'] = top_performers['Cost per Ton'].apply(lambda x: f"₹{x:,.2f}")
    top_performers['Market Share'] = top_performers['Market Share'].apply(lambda x: f"{x:.1f}%")
    top_performers['Performance Score'] = top_performers['Performance Score'].apply(lambda x: f"{x:.1f}")
    st.dataframe(top_performers, width='stretch')
    
    # Recommendations
    st.subheader("💡 Vendor Optimization Recommendations")
    
    if not ntpc_data.empty and not other_data.empty:
        cost_diff = ntpc_avg_cost - other_avg_cost
        if cost_diff > 0:
            st.warning(f"⚠️ NTPC costs are ₹{cost_diff:,.2f}/ton higher than other vendors. Consider vendor diversification.")
        else:
            st.success(f"✅ NTPC costs are ₹{abs(cost_diff):,.2f}/ton lower than other vendors. Good cost management!")
    
    # Best vendor recommendations
    best_cost_vendor = vendor_metrics.loc[vendor_metrics['Cost per Ton'].idxmin()]
    best_volume_vendor = vendor_metrics.loc[vendor_metrics['GR Qty'].idxmax()]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div class="success-alert">
        <h4>🏆 Best Cost Performance</h4>
        <p><strong>Vendor:</strong> {best_cost_vendor['Coal Vendor']}</p>
        <p><strong>Cost per Ton:</strong> ₹{best_cost_vendor['Cost per Ton']:,.2f}</p>
        <p><strong>Volume:</strong> {best_cost_vendor['GR Qty']:,.0f} Tons</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="success-alert">
        <h4>📈 Highest Volume Supplier</h4>
        <p><strong>Vendor:</strong> {best_volume_vendor['Coal Vendor']}</p>
        <p><strong>Volume:</strong> {best_volume_vendor['GR Qty']:,.0f} Tons</p>
        <p><strong>Cost per Ton:</strong> ₹{best_volume_vendor['Cost per Ton']:,.2f}</p>
        </div>
        """, unsafe_allow_html=True)

def show_ai_suggestions(data):
    """AI Suggestions Tab"""
    st.header("🤖 AI-Powered Suggestions")
    st.markdown("AI-driven insights for anomaly detection and scenario planning")
    
    if data is None:
        st.error("No data available for analysis")
        return
    
    coal_receipt = data['coal_receipt']
    
    # Anomaly Detection
    st.subheader("🔍 Anomaly Detection")
    
    # Select columns for anomaly detection
    numeric_columns = coal_receipt.select_dtypes(include=[np.number]).columns.tolist()
    key_columns = [col for col in numeric_columns if any(keyword in col.lower() for keyword in ['cost', 'qty', 'value', 'total'])]
    
    if key_columns:
        selected_columns = st.multiselect(
            "Select columns for anomaly detection:",
            key_columns,
            default=key_columns[:5] if len(key_columns) >= 5 else key_columns
        )
        
        if selected_columns:
            # Detect anomalies
            anomalies = detect_anomalies(coal_receipt, selected_columns)
            
            if len(anomalies) > 0:
                anomaly_count = anomalies['anomaly'].sum()
                total_records = len(anomalies)
                
                anomaly_pct = (anomaly_count / total_records * 100) if total_records > 0 else 0
                st.metric("Anomalies Detected", f"{anomaly_count} out of {total_records} records ({anomaly_pct:.2f}%)")
                
                # Show anomaly details
                if anomaly_count > 0:
                    anomaly_data = anomalies[anomalies['anomaly'] == True]
                    
                    st.subheader("🚨 Detected Anomalies")
                    
                    # Display key columns for anomalies
                    display_cols = ['Entry Dt', 'Coal Vendor', 'GR Qty'] + selected_columns[:3]
                    available_cols = [col for col in display_cols if col in anomaly_data.columns]
                    
                    # Remove duplicate columns
                    available_cols = list(dict.fromkeys(available_cols))  # Preserves order while removing duplicates
                    
                    if available_cols:
                        st.dataframe(anomaly_data[available_cols].head(10), width='stretch')
                    
                    # Anomaly visualization
                    if len(selected_columns) >= 2:
                        fig = px.scatter(
                            anomalies,
                            x=selected_columns[0],
                            y=selected_columns[1],
                            color='anomaly',
                            title="Anomaly Detection Visualization",
                            hover_data=['Coal Vendor'] if 'Coal Vendor' in anomalies.columns else None
                        )
                        st.plotly_chart(fig, width='stretch')
    
    # Scenario Planning
    st.subheader("📊 Scenario Planning")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Time-based Planning")
        
        # Cost projection
        if 'Entry Dt' in coal_receipt.columns and 'Gross Total (Coal_Z_TOT) P Val' in coal_receipt.columns:
            # Calculate daily averages
            daily_avg = coal_receipt.groupby('Entry Dt')['Gross Total (Coal_Z_TOT) P Val'].mean().reset_index()
            
            # Simple trend analysis
            if len(daily_avg) > 1:
                # Calculate trend
                x = np.arange(len(daily_avg))
                y = daily_avg['Gross Total (Coal_Z_TOT) P Val'].values
                trend = np.polyfit(x, y, 1)[0]
                
                # Project next 30 days
                future_dates = pd.date_range(start=daily_avg['Entry Dt'].max() + pd.Timedelta(days=1), periods=30)
                future_costs = y[-1] + trend * np.arange(1, 31)
                
                # Create projection chart
                fig = go.Figure()
                
                # Historical data
                fig.add_trace(go.Scatter(
                    x=daily_avg['Entry Dt'],
                    y=daily_avg['Gross Total (Coal_Z_TOT) P Val'],
                    mode='lines+markers',
                    name='Historical',
                    line=dict(color='#1f77b4')
                ))
                
                # Projected data
                fig.add_trace(go.Scatter(
                    x=future_dates,
                    y=future_costs,
                    mode='lines+markers',
                    name='Projected',
                    line=dict(color='#ff7f0e', dash='dash')
                ))
                
                fig.update_layout(
                    title="Cost Projection (Next 30 Days)",
                    xaxis_title="Date",
                    yaxis_title="Average Cost"
                )
                st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("### Optimization Recommendations")
        
        # Generate recommendations based on data analysis
        recommendations = []
        
        # Calculate cost metrics for recommendations
        cost_metrics = calculate_cost_metrics(data)
        
        if cost_metrics:
            current_cost = cost_metrics.get('avg_cost_per_ton', 0)
            benchmark_data = get_benchmarks()
            improvement_target = benchmark_data.get_cost_reduction_target()
            target_cost = current_cost * (1 - improvement_target / 100)
            
            if current_cost > target_cost:
                savings_potential = (current_cost - target_cost) / current_cost * 100
                recommendations.append(f"💰 Cost Reduction Potential: {savings_potential:.2f}% savings possible with {improvement_target}% improvement target")
            
            # Compare with domestic coal average
            domestic_avg = benchmark_data.get_domestic_coal_average()
            if current_cost > domestic_avg:
                domestic_savings = (current_cost - domestic_avg) / current_cost * 100
                recommendations.append(f"🏭 Domestic Coal Gap: {domestic_savings:.2f}% above domestic average (₹{domestic_avg:,.2f}/ton)")
            
            # Compare with national average
            national_avg = benchmark_data.get_national_average()
            if current_cost > national_avg:
                national_savings = (current_cost - national_avg) / current_cost * 100
                recommendations.append(f"🇮🇳 National Benchmark Gap: {national_savings:.2f}% above national average (₹{national_avg:,.2f}/ton)")
            
            # Vendor optimization
            if 'Coal Vendor' in coal_receipt.columns:
                vendor_costs = coal_receipt.groupby('Coal Vendor').apply(
                    lambda x: (x['Gross Total (Coal_Z_TOT) P Val'].sum() / x['GR Qty'].sum()) if x['GR Qty'].sum() > 0 else 0
                )
                
                if len(vendor_costs) > 1:
                    best_vendor = vendor_costs.idxmin()
                    worst_vendor = vendor_costs.idxmax()
                    cost_diff = vendor_costs[worst_vendor] - vendor_costs[best_vendor]
                    
                    recommendations.append(f"🏭 Vendor Optimization: Switch from {worst_vendor} to {best_vendor} for ₹{cost_diff:.2f}/ton savings")
        
        # Display recommendations
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"**{i}.** {rec}")
        
        if not recommendations:
            st.info("No specific recommendations available with current data. Please ensure data quality and completeness.")

def show_operations(data):
    """Operations Tab"""
    st.header("⚙️ Operations Dashboard")
    st.markdown("Real-time anomaly detection and optimal procurement insights")
    
    if data is None:
        st.error("No data available for analysis")
        return
    
    coal_receipt = data['coal_receipt']
    coal_stock = data['coal_stock']
    coal_consumption = data['coal_consumption']
    
    # Real-time monitoring
    st.subheader("📡 Real-time Monitoring")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Current stock level
        if len(coal_stock) > 0:
            latest_stock = coal_stock.iloc[0]['Dom']  # Assuming latest date is first
            st.metric("Current Stock (Tons)", f"{latest_stock:,.2f}")
    
    with col2:
        # Daily consumption
        if len(coal_consumption) > 0:
            avg_consumption = coal_consumption['Consp'].mean()
            st.metric("Avg Daily Consumption", f"{avg_consumption:,.2f} Tons")
    
    with col3:
        # Stock days remaining
        if len(coal_stock) > 0 and len(coal_consumption) > 0:
            latest_stock = coal_stock.iloc[0]['Dom']
            avg_consumption = coal_consumption['Consp'].mean()
            days_remaining = latest_stock / avg_consumption if avg_consumption > 0 else 0
            st.metric("Stock Days Remaining", f"{days_remaining:.2f} Days")
    
    # Procurement optimization
    st.subheader("🎯 Procurement Optimization")
    
    if 'Entry Dt' in coal_receipt.columns and 'GR Qty' in coal_receipt.columns:
        # Analyze procurement patterns
        procurement_analysis = coal_receipt.groupby('Entry Dt').agg({
            'GR Qty': 'sum',
            'Gross Total (Coal_Z_TOT) P Val': 'sum'
        }).reset_index()
        
        procurement_analysis['Cost per Ton'] = procurement_analysis['Gross Total (Coal_Z_TOT) P Val'] / procurement_analysis['GR Qty']
        
        # Optimal procurement timing
        st.markdown("### 📅 Optimal Procurement Timing")
        
        # Find best and worst procurement days
        best_day = procurement_analysis.loc[procurement_analysis['Cost per Ton'].idxmin()]
        worst_day = procurement_analysis.loc[procurement_analysis['Cost per Ton'].idxmax()]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div class="success-alert">
            <h4>✅ Best Procurement Day</h4>
            <p><strong>Date:</strong> {best_day['Entry Dt'].strftime('%Y-%m-%d')}</p>
            <p><strong>Cost per Ton:</strong> ₹{best_day['Cost per Ton']:,.2f}</p>
            <p><strong>Quantity:</strong> {best_day['GR Qty']:,.2f} Tons</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="anomaly-alert">
            <h4>⚠️ Avoid This Day</h4>
            <p><strong>Date:</strong> {worst_day['Entry Dt'].strftime('%Y-%m-%d')}</p>
            <p><strong>Cost per Ton:</strong> ₹{worst_day['Cost per Ton']:,.2f}</p>
            <p><strong>Quantity:</strong> {worst_day['GR Qty']:,.2f} Tons</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Procurement trend analysis
        fig = px.line(
            procurement_analysis,
            x='Entry Dt',
            y='Cost per Ton',
            title="Procurement Cost Trend",
            markers=True
        )
        fig.add_hline(y=procurement_analysis['Cost per Ton'].mean(), 
                     line_dash="dash", 
                     annotation_text="Average Cost")
        st.plotly_chart(fig, width='stretch')
    
    # Inventory optimization
    st.subheader("📦 Inventory Optimization")
    
    if len(coal_stock) > 0 and len(coal_consumption) > 0:
        # Calculate inventory metrics
        stock_data = coal_stock.copy()
        consumption_data = coal_consumption[coal_consumption['Coal Type'] == 'Dom'].copy()
        
        # Merge stock and consumption data
        stock_data['Date'] = pd.to_datetime(stock_data['Date'])
        consumption_data['Date'] = pd.to_datetime(consumption_data['Date'])
        
        # Calculate daily stock levels and consumption
        daily_analysis = stock_data.merge(
            consumption_data[['Date', 'Consp']], 
            on='Date', 
            how='left'
        )
        daily_analysis['Consp'] = daily_analysis['Consp'].fillna(0)
        
        # Calculate stock turnover
        daily_analysis['Stock_Turnover'] = daily_analysis['Consp'] / daily_analysis['Dom']
        
        # Inventory optimization chart
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Stock Levels vs Consumption', 'Stock Turnover Rate'),
            vertical_spacing=0.1
        )
        
        fig.add_trace(
            go.Scatter(x=daily_analysis['Date'], y=daily_analysis['Dom'], 
                      mode='lines+markers', name='Stock Level', line=dict(color='#1f77b4')),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=daily_analysis['Date'], y=daily_analysis['Consp'], 
                      mode='lines+markers', name='Consumption', line=dict(color='#ff7f0e')),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=daily_analysis['Date'], y=daily_analysis['Stock_Turnover'], 
                      mode='lines+markers', name='Turnover Rate', line=dict(color='#2ca02c')),
            row=2, col=1
        )
        
        fig.update_layout(height=600, showlegend=True)
        st.plotly_chart(fig, width='stretch')
        
        # Inventory recommendations
        avg_turnover = daily_analysis['Stock_Turnover'].mean()
        if avg_turnover > 0.05:  # High turnover
            st.success("✅ Good inventory turnover rate - efficient stock management")
        elif avg_turnover < 0.02:  # Low turnover
            st.warning("⚠️ Low inventory turnover - consider reducing stock levels")
        else:
            st.info("ℹ️ Moderate inventory turnover - monitor for optimization opportunities")

def show_vendor_comparison_new(data):
    """Vendor Comparison New Tab - Advanced vendor analysis with cost optimization"""
    st.header("🏢 Vendor Comparison New")
    st.markdown("Advanced vendor analysis to identify cost optimization opportunities and cheaper coal sources")
    
    if data is None:
        st.error("No data available for analysis")
        return
    
    coal_receipt = data['coal_receipt']
    
    # Filter out Sell transactions - only consider Purchase transactions (Customer Name is empty/NaN)
    if 'Customer Name' in coal_receipt.columns:
        coal_receipt = coal_receipt[coal_receipt['Customer Name'].isna()]
    
    # Vendor Performance Analysis
    st.subheader("📊 Vendor Performance Analysis")
    
    # Calculate vendor metrics
    vendor_metrics = []
    if 'Coal Vendor' in coal_receipt.columns and 'GR Qty' in coal_receipt.columns:
        vendor_groups = coal_receipt.groupby('Coal Vendor').agg({
            'GR Qty': ['sum', 'count', 'mean'],
            'Gross Total (Coal_Z_TOT) P Val': 'sum',
            'Gross Total (Rail_Z_TOT) P Val': 'sum'
        }).round(2)
        
        # Flatten column names
        vendor_groups.columns = ['Total_Volume', 'Transaction_Count', 'Avg_Volume_Per_Transaction', 'Total_Coal_Cost', 'Total_Freight_Cost']
        
        # Calculate additional metrics
        vendor_groups['Total_Cost'] = vendor_groups['Total_Coal_Cost'] + vendor_groups['Total_Freight_Cost']
        vendor_groups['Cost_per_Ton'] = vendor_groups['Total_Cost'] / vendor_groups['Total_Volume']
        vendor_groups['Coal_Cost_per_Ton'] = vendor_groups['Total_Coal_Cost'] / vendor_groups['Total_Volume']
        vendor_groups['Freight_Cost_per_Ton'] = vendor_groups['Total_Freight_Cost'] / vendor_groups['Total_Volume']
        vendor_groups['Market_Share'] = (vendor_groups['Total_Volume'] / vendor_groups['Total_Volume'].sum() * 100).round(2)
        
        # Sort by cost per ton (ascending - cheapest first)
        vendor_groups = vendor_groups.sort_values('Cost_per_Ton')
        
        # Display top vendors by cost efficiency
        st.markdown("#### 💰 Cost Efficiency Ranking (Cheapest to Most Expensive)")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Most Cost-Effective Vendor",
                f"{vendor_groups.index[0]}",
                f"₹{vendor_groups.iloc[0]['Cost_per_Ton']:,.2f}/ton",
                help="Vendor with lowest cost per ton"
            )
        
        with col2:
            st.metric(
                "Highest Volume Vendor",
                f"{vendor_groups.sort_values('Total_Volume', ascending=False).index[0]}",
                f"{vendor_groups.sort_values('Total_Volume', ascending=False).iloc[0]['Total_Volume']:,.0f} tons",
                help="Vendor with highest total volume"
            )
        
        with col3:
            st.metric(
                "Most Expensive Vendor",
                f"{vendor_groups.index[-1]}",
                f"₹{vendor_groups.iloc[-1]['Cost_per_Ton']:,.2f}/ton",
                help="Vendor with highest cost per ton"
            )
        
        with col4:
            cost_range = vendor_groups['Cost_per_Ton'].max() - vendor_groups['Cost_per_Ton'].min()
            st.metric(
                "Cost Range",
                f"₹{cost_range:,.2f}/ton",
                f"{vendor_groups['Cost_per_Ton'].std():,.2f} std dev",
                help="Difference between most and least expensive vendors"
            )
        
        # Vendor comparison chart
        st.markdown("#### 📈 Vendor Cost Comparison")
        
        # Create color scale based on cost values
        fig = px.bar(
            x=vendor_groups.index,
            y=vendor_groups['Cost_per_Ton'],
            title="Vendor Cost per Ton Comparison (Color Scale: Lower=Green, Higher=Red)",
            color=vendor_groups['Cost_per_Ton'],
            color_continuous_scale='RdYlGn_r',  # Red-Yellow-Green reversed (green for low, red for high)
            text=[f"₹{v:,.0f}" for v in vendor_groups['Cost_per_Ton']]
        )
        
        fig.update_layout(
            xaxis_title="Vendor",
            yaxis_title="Cost per Ton (₹)",
            xaxis_tickangle=45,
            showlegend=False
        )
        
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
        
        # Detailed vendor analysis table
        st.markdown("#### 📋 Detailed Vendor Analysis")
        
        # Create a more detailed table with additional insights
        vendor_analysis = vendor_groups.copy()
        vendor_analysis['Cost_Rank'] = range(1, len(vendor_analysis) + 1)
        vendor_analysis['Cost_Category'] = pd.cut(
            vendor_analysis['Cost_per_Ton'], 
            bins=3, 
            labels=['Low Cost', 'Medium Cost', 'High Cost']
        )
        
        # Calculate cost savings potential
        cheapest_cost = vendor_analysis['Cost_per_Ton'].min()
        vendor_analysis['Savings_Potential'] = vendor_analysis['Cost_per_Ton'] - cheapest_cost
        vendor_analysis['Savings_Percentage'] = (vendor_analysis['Savings_Potential'] / vendor_analysis['Cost_per_Ton'] * 100).round(2)
        
        # Display the analysis table
        st.dataframe(
            vendor_analysis[['Cost_Rank', 'Cost_per_Ton', 'Total_Volume', 'Market_Share', 'Cost_Category', 'Savings_Potential', 'Savings_Percentage']].round(2),
            use_container_width=True
        )
        
        # Cost Optimization Recommendations
        st.subheader("🎯 Cost Optimization Recommendations")
        
        # Identify optimization opportunities
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 💡 Immediate Cost Savings")
            
            # Find vendors with high costs and significant volume
            high_cost_vendors = vendor_analysis[
                (vendor_analysis['Cost_Category'] == 'High Cost') & 
                (vendor_analysis['Total_Volume'] > vendor_analysis['Total_Volume'].median())
            ]
            
            if not high_cost_vendors.empty:
                for vendor in high_cost_vendors.index:
                    savings = high_cost_vendors.loc[vendor, 'Savings_Potential']
                    volume = high_cost_vendors.loc[vendor, 'Total_Volume']
                    total_savings = savings * volume
                    
                    st.markdown(f"""
                    **{vendor}**
                    - Current Cost: ₹{high_cost_vendors.loc[vendor, 'Cost_per_Ton']:,.2f}/ton
                    - Potential Savings: ₹{savings:,.2f}/ton
                    - Total Savings: ₹{total_savings:,.2f}
                    - Volume: {volume:,.0f} tons
                    """)
            else:
                st.info("No high-cost vendors with significant volume found")
        
        with col2:
            st.markdown("#### 🏆 Best Performing Vendors")
            
            # Find best performing vendors
            best_vendors = vendor_analysis[
                (vendor_analysis['Cost_Category'] == 'Low Cost') & 
                (vendor_analysis['Total_Volume'] > vendor_analysis['Total_Volume'].quantile(0.25))
            ]
            
            if not best_vendors.empty:
                for vendor in best_vendors.index:
                    cost = best_vendors.loc[vendor, 'Cost_per_Ton']
                    volume = best_vendors.loc[vendor, 'Total_Volume']
                    market_share = best_vendors.loc[vendor, 'Market_Share']
                    
                    st.markdown(f"""
                    **{vendor}**
                    - Cost: ₹{cost:,.2f}/ton
                    - Volume: {volume:,.0f} tons
                    - Market Share: {market_share:.1f}%
                    """)
            else:
                st.info("No low-cost vendors with significant volume found")
        
        # Strategic Recommendations
        st.markdown("#### 🎯 Strategic Recommendations")
        
        # Calculate potential total savings
        total_volume = vendor_analysis['Total_Volume'].sum()
        weighted_avg_cost = (vendor_analysis['Cost_per_Ton'] * vendor_analysis['Total_Volume']).sum() / total_volume
        cheapest_cost = vendor_analysis['Cost_per_Ton'].min()
        potential_savings = (weighted_avg_cost - cheapest_cost) * total_volume
        
        st.markdown(f"""
        **📊 Cost Optimization Summary:**
        - **Current Weighted Average Cost**: ₹{weighted_avg_cost:,.2f}/ton
        - **Cheapest Vendor Cost**: ₹{cheapest_cost:,.2f}/ton
        - **Potential Total Savings**: ₹{potential_savings:,.2f}
        - **Savings Percentage**: {((weighted_avg_cost - cheapest_cost) / weighted_avg_cost * 100):.1f}%
        """)
        
        # Vendor diversification analysis
        st.markdown("#### 📈 Vendor Diversification Analysis")
        
        # Calculate concentration risk
        top_3_share = vendor_analysis.head(3)['Market_Share'].sum()
        hhi_index = (vendor_analysis['Market_Share'] ** 2).sum()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Top 3 Vendors Market Share",
                f"{top_3_share:.1f}%",
                help="Percentage of total volume from top 3 vendors"
            )
        
        with col2:
            st.metric(
                "HHI Concentration Index",
                f"{hhi_index:.0f}",
                help="Higher values indicate more concentration risk"
            )
        
        with col3:
            concentration_level = "High" if hhi_index > 2500 else "Medium" if hhi_index > 1500 else "Low"
            st.metric(
                "Concentration Risk",
                concentration_level,
                help="Risk level based on vendor concentration"
            )
        
        # Recommendations based on analysis
        if hhi_index > 2500:
            st.warning("⚠️ **High Concentration Risk**: Consider diversifying vendor base to reduce dependency on few suppliers")
        elif hhi_index > 1500:
            st.info("ℹ️ **Medium Concentration Risk**: Monitor vendor relationships and consider adding backup suppliers")
        else:
            st.success("✅ **Low Concentration Risk**: Good vendor diversification")
        
        # Volume vs Cost Analysis
        st.markdown("#### 📊 Volume vs Cost Efficiency Analysis")
        
        fig_scatter = px.scatter(
            vendor_analysis,
            x='Total_Volume',
            y='Cost_per_Ton',
            size='Market_Share',
            color='Cost_Category',
            title="Vendor Volume vs Cost Efficiency (Size = Market Share)",
            hover_data=['Cost_Rank', 'Savings_Potential']
        )
        
        fig_scatter.update_layout(
            xaxis_title="Total Volume (Tons)",
            yaxis_title="Cost per Ton (₹)"
        )
        
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Time-based analysis if date column exists
        if 'Entry Dt' in coal_receipt.columns:
            st.markdown("#### 📅 Time-based Cost Trends")
            
            # Convert date column
            coal_receipt['Date'] = pd.to_datetime(coal_receipt['Entry Dt'], errors='coerce')
            
            # Calculate monthly costs by vendor
            monthly_costs = coal_receipt.groupby(['Coal Vendor', coal_receipt['Date'].dt.to_period('M')]).agg({
                'GR Qty': 'sum',
                'Gross Total (Coal_Z_TOT) P Val': 'sum',
                'Gross Total (Rail_Z_TOT) P Val': 'sum'
            })
            
            monthly_costs['Total_Cost'] = monthly_costs['Gross Total (Coal_Z_TOT) P Val'] + monthly_costs['Gross Total (Rail_Z_TOT) P Val']
            monthly_costs['Cost_per_Ton'] = monthly_costs['Total_Cost'] / monthly_costs['GR Qty']
            
            # Reset index for plotting
            monthly_costs = monthly_costs.reset_index()
            monthly_costs['Date'] = monthly_costs['Date'].astype(str)
            
            # Plot time series for top vendors
            top_vendors = vendor_analysis.head(5).index
            monthly_top = monthly_costs[monthly_costs['Coal Vendor'].isin(top_vendors)]
            
            if not monthly_top.empty:
                fig_trends = px.line(
                    monthly_top,
                    x='Date',
                    y='Cost_per_Ton',
                    color='Coal Vendor',
                    title="Monthly Cost Trends for Top 5 Vendors",
                    markers=True
                )
                
                fig_trends.update_layout(
                    xaxis_title="Month",
                    yaxis_title="Cost per Ton (₹)"
                )
                
                st.plotly_chart(fig_trends, use_container_width=True)
    
    else:
        st.error("Required columns (Coal Vendor, GR Qty) not found in the data")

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
    benchmarks = get_benchmarks()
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
    import pandas as pd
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
    
    # Detailed Cost Analysis Section
    st.markdown("---")
    st.subheader("🔍 Detailed Cost Analysis")
    st.markdown("**Interactive cost breakdown and trend analysis**")
    
    if 'Gross Total (Coal_Z_TOT) P Val' in ntpc_coal_receipt.columns and 'Gross Total (Rail_Z_TOT) P Val' in ntpc_coal_receipt.columns:
        # Calculate cost components for NTPC vendors only
        # Use the detailed breakdown instead of just gross totals
        coal_columns = ['Gross Total (Coal_Z_TOT) P Val'] # [col for col in ntpc_coal_receipt.columns if 'Coal_' in col and 'P Val' in col and col != 'Gross Total (Coal_Z_TOT) P Val']
        rail_columns = ['Gross Total (Rail_Z_TOT) P Val'] # [col for col in ntpc_coal_receipt.columns if 'Rail_' in col and 'P Val' in col and col != 'Gross Total (Rail_Z_TOT) P Val']
        
        # Calculate total costs from all components
        total_coal_cost = sum(ntpc_coal_receipt[col].sum() for col in coal_columns if col in ntpc_coal_receipt.columns)
        total_freight_cost = sum(ntpc_coal_receipt[col].sum() for col in rail_columns if col in ntpc_coal_receipt.columns)
        total_cost = total_coal_cost + total_freight_cost
        
        # Debug: Display cost breakdown for verification
        st.write("**Cost Breakdown Verification:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Coal Cost", f"₹{total_coal_cost:,.2f}")
        with col2:
            st.metric("Total Freight Cost", f"₹{total_freight_cost:,.2f}")
        with col3:
            st.metric("Total Cost", f"₹{total_cost:,.2f}")
        
        # Calculate percentages
        if total_cost > 0:
            coal_pct = (total_coal_cost / total_cost * 100)
            freight_pct = (total_freight_cost / total_cost * 100)
            st.write(f"**Percentage Breakdown:**")
            st.write(f"- Coal Cost: {coal_pct:.1f}%")
            st.write(f"- Freight Cost: {freight_pct:.1f}%")
            st.write(f"- **Total: {coal_pct + freight_pct:.1f}%**")
        
        # Prepare data for sunburst visualization
        sunburst_data = {
            "name": "Total Costs",
            "value": float(total_cost),
            "children": []
        }
        
        # Coal cost components (NTPC vendors only)
        coal_components = []
        coal_columns = [col for col in ntpc_coal_receipt.columns if 'Coal_' in col and 'P Val' in col and col != 'Gross Total (Coal_Z_TOT) P Val']
        for col in coal_columns:
            if col in ntpc_coal_receipt.columns:
                component_total = float(ntpc_coal_receipt[col].sum())
                if component_total > 0:
                    coal_components.append({
                        "name": col.replace(' (Coal_', ' (').replace(') P Val', ')'),
                        "value": component_total
                    })
        
        # Freight cost components (NTPC vendors only)
        freight_components = []
        freight_columns = [col for col in ntpc_coal_receipt.columns if 'Rail_' in col and 'P Val' in col and col != 'Gross Total (Rail_Z_TOT) P Val']
        for col in freight_columns:
            if col in ntpc_coal_receipt.columns:
                component_total = float(ntpc_coal_receipt[col].sum())
                if component_total > 0:
                    freight_components.append({
                        "name": col.replace(' (Rail_', ' (').replace(') P Val', ')'),
                        "value": component_total
                    })
        
        # Add Coal and Freight as main categories with their components
        if coal_components and total_coal_cost > 0:
            sunburst_data["children"].append({
                "name": "Coal Costs",
                "value": float(total_coal_cost),
                "children": coal_components
            })
        
        if freight_components and total_freight_cost > 0:
            sunburst_data["children"].append({
                "name": "Freight Costs", 
                "value": float(total_freight_cost),
                "children": freight_components
            })
        
        # Ensure we have at least some data
        if not sunburst_data["children"]:
            sunburst_data["children"].append({
                "name": "No Data Available",
                "value": 1.0
            })
        
        # Debug: Print the data structure to verify percentages
        # st.write("**Debug: Sunburst Data Structure**")
        # st.json(sunburst_data)
        
        # Convert Python data to JSON for JavaScript
        import json
        sunburst_json = json.dumps(sunburst_data)
        
        # Create D3.js sunburst visualization
        sunburst_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <script src="https://d3js.org/d3.v7.min.js"></script>
            <style>
                .sunburst-container {{
                    width: 100%;
                    height: 600px;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    position: relative;
                }}
                .legend {{
                    position: absolute;
                    top: 20px;
                    right: 20px;
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    max-width: 200px;
                }}
                .legend-freight {{
                    position: absolute;
                    top: 20px;
                    left: 20px;
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    max-width: 200px;
                }}
                .legend-item {{
                    display: flex;
                    align-items: center;
                    margin: 5px 0;
                    cursor: pointer;
                    padding: 3px;
                    border-radius: 3px;
                    transition: background-color 0.2s;
                }}
                .legend-item:hover {{
                    background-color: #f0f0f0;
                }}
                .legend-color {{
                    width: 15px;
                    height: 15px;
                    margin-right: 8px;
                    border-radius: 2px;
                }}
                .legend-category {{
                    font-weight: bold;
                    margin: 10px 0 5px 0;
                    padding: 5px;
                    background-color: #f8f9fa;
                    border-radius: 4px;
                    border-left: 4px solid #007bff;
                }}
                .legend-subcategory {{
                    margin-left: 15px;
                    margin: 3px 0 3px 15px;
                    font-size: 11px;
                }}
                .legend-percentage {{
                    margin-left: auto;
                    font-weight: bold;
                    color: #666;
                }}
                .sunburst {{
                    font-family: Arial, sans-serif;
                }}
                .sunburst text {{
                    font-size: 11px;
                    fill: #333;
                }}
                .sunburst .arc {{
                    stroke: #fff;
                    stroke-width: 1px;
                }}
                .sunburst .arc:hover {{
                    stroke: #000;
                    stroke-width: 2px;
                }}
                .tooltip {{
                    position: absolute;
                    text-align: center;
                    padding: 8px;
                    font: 12px sans-serif;
                    background: rgba(0, 0, 0, 0.8);
                    color: white;
                    border: 0px;
                    border-radius: 8px;
                    pointer-events: none;
                    opacity: 0;
                }}
            </style>
        </head>
        <body>
            <div class="sunburst-container">
                <div id="sunburst"></div>
                <div class="legend" id="legend"></div>
                <div class="legend-freight" id="legend-freight"></div>
            </div>
            
            <script>
                const data = {sunburst_json};
                
                // Validate data
                if (!data || !data.children || data.children.length === 0) {{
                    document.getElementById("sunburst").innerHTML = "<p>No data available for visualization</p>";
                }} else {{
                
                const width = 600;
                const height = 600;
                const radius = Math.min(width, height) / 2;
                
                const svg = d3.select("#sunburst")
                    .append("svg")
                    .attr("width", width)
                    .attr("height", height)
                    .append("g")
                    .attr("transform", `translate(${{width/2}},${{height/2}})`);
                
                const tooltip = d3.select("body").append("div")
                    .attr("class", "tooltip");
                
                const partition = d3.partition()
                    .size([2 * Math.PI, radius]);
                
                const root = d3.hierarchy(data)
                    .sum(d => d.value || 0)
                    .sort((a, b) => (b.value || 0) - (a.value || 0));
                
                partition(root);
                
                // Use separate color scales for Coal and Freight
                const coalColors = ['#1f77b4', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22'];
                const freightColors = ['#ff7f0e', '#17becf', '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3'];
                
                const coalColorScale = d3.scaleOrdinal().range(coalColors);
                const freightColorScale = d3.scaleOrdinal().range(freightColors);
                
                // Function to get color based on category
                function getColor(d) {{
                    if (d.depth === 0) return "#ddd";
                    if (d.depth === 1) {{
                        // Main categories
                        if (d.data.name === "Coal Costs") return "#1f77b4";
                        if (d.data.name === "Freight Costs") return "#ff7f0e";
                        return "#999";
                    }}
                    // Components - use appropriate color scale
                    const parent = d.parent;
                    if (parent && parent.data.name === "Coal Costs") {{
                        return coalColorScale(d.data.name);
                    }} else if (parent && parent.data.name === "Freight Costs") {{
                        return freightColorScale(d.data.name);
                    }}
                    return "#999";
                }}
                
                const arc = d3.arc()
                    .startAngle(d => d.x0)
                    .endAngle(d => d.x1)
                    .padAngle(d => Math.min((d.x1 - d.x0) / 2, 0.005))
                    .padRadius(radius / 3)
                    .innerRadius(d => d.y0)
                    .outerRadius(d => d.y1 - 1);
                
                const paths = svg.selectAll("path")
                    .data(root.descendants())
                    .enter().append("path")
                    .attr("d", arc)
                    .style("fill", d => getColor(d))
                    .style("opacity", 0.8)
                    .on("mouseover", function(event, d) {{
                        tooltip.transition()
                            .duration(200)
                            .style("opacity", .9);
                        tooltip.html(`${{d.data.name}}<br/>₹${{d.value.toLocaleString('en-IN')}}<br/>${{((d.value / root.value) * 100).toFixed(2)}}%`)
                            .style("left", (event.pageX + 10) + "px")
                            .style("top", (event.pageY - 28) + "px");
                    }})
                    .on("mouseout", function(d) {{
                        tooltip.transition()
                            .duration(500)
                            .style("opacity", 0);
                    }});
                
                // Add labels for main categories
                svg.selectAll("text.label")
                    .data(root.descendants().filter(d => d.depth === 1 && d.x1 - d.x0 > 0.1))
                    .enter().append("text")
                    .attr("class", "label")
                    .attr("transform", d => {{
                        const x = (d.x0 + d.x1) / 2 * 180 / Math.PI;
                        const y = (d.y0 + d.y1) / 2;
                        return `rotate(${{x - 90}}) translate(${{y}}) rotate(${{x < 180 ? 0 : 180}})`;
                    }})
                    .attr("text-anchor", "middle")
                    .style("font-size", "14px")
                    .style("font-weight", "bold")
                    .text(d => d.data.name);
                
                // Create legends
                const legend = d3.select("#legend");
                const legendFreight = d3.select("#legend-freight");
                
                // Calculate total for percentage calculations
                const totalValue = root.value;
                
                // Process main categories (Coal Costs, Freight Costs)
                const mainCategories = root.children || [];
                
                // Coal Costs Legend (Right side)
                const coalCategory = mainCategories.find(cat => cat.data.name === "Coal Costs");
                if (coalCategory) {{
                    legend.append("div")
                        .style("font-weight", "bold")
                        .style("margin-bottom", "10px")
                        .style("font-size", "14px")
                        .text("Coal Costs");
                    
                    const coalPercentage = ((coalCategory.value / totalValue) * 100).toFixed(1);
                    
                    // Add main category header
                    const categoryDiv = legend.append("div")
                        .attr("class", "legend-category")
                        .style("display", "flex")
                        .style("justify-content", "space-between")
                        .style("align-items", "center");
                    
                    categoryDiv.append("span")
                        .text(coalCategory.data.name);
                    
                    categoryDiv.append("span")
                        .attr("class", "legend-percentage")
                        .text(coalPercentage + "%");
                    
                    // Add coal components
                    if (coalCategory.children) {{
                        coalCategory.children.forEach(component => {{
                            const componentPercentage = ((component.value / totalValue) * 100).toFixed(1);
                            
                            const componentDiv = legend.append("div")
                                .attr("class", "legend-item legend-subcategory")
                                .style("display", "flex")
                                .style("justify-content", "space-between")
                                .style("align-items", "center");
                            
                            // Add color square
                            componentDiv.append("div")
                                .attr("class", "legend-color")
                                .style("background-color", coalColorScale(component.data.name));
                            
                            // Add component name
                            componentDiv.append("span")
                                .text(component.data.name);
                            
                            // Add percentage
                            componentDiv.append("span")
                                .attr("class", "legend-percentage")
                                .text(componentPercentage + "%");
                            
                            // Add hover effects
                            componentDiv
                                .on("mouseover", function() {{
                                    // Dim all other chords
                                    paths.style("opacity", 0.3);
                                    // Keep current chord at full opacity
                                    paths.filter(d => d.data.name === component.data.name)
                                        .style("opacity", 1);
                                }})
                                .on("mouseout", function() {{
                                    // Reset all chords to normal opacity
                                    paths.style("opacity", 0.8);
                                }});
                        }});
                    }}
                }}
                
                // Freight Costs Legend (Left side)
                const freightCategory = mainCategories.find(cat => cat.data.name === "Freight Costs");
                if (freightCategory) {{
                    legendFreight.append("div")
                        .style("font-weight", "bold")
                        .style("margin-bottom", "10px")
                        .style("font-size", "14px")
                        .text("Freight Costs");
                    
                    const freightPercentage = ((freightCategory.value / totalValue) * 100).toFixed(1);
                    
                    // Add main category header
                    const categoryDiv = legendFreight.append("div")
                        .attr("class", "legend-category")
                        .style("display", "flex")
                        .style("justify-content", "space-between")
                        .style("align-items", "center");
                    
                    categoryDiv.append("span")
                        .text(freightCategory.data.name);
                    
                    categoryDiv.append("span")
                        .attr("class", "legend-percentage")
                        .text(freightPercentage + "%");
                    
                    // Add freight components
                    if (freightCategory.children) {{
                        freightCategory.children.forEach(component => {{
                            const componentPercentage = ((component.value / totalValue) * 100).toFixed(1);
                            
                            const componentDiv = legendFreight.append("div")
                                .attr("class", "legend-item legend-subcategory")
                                .style("display", "flex")
                                .style("justify-content", "space-between")
                                .style("align-items", "center");
                            
                            // Add color square
                            componentDiv.append("div")
                                .attr("class", "legend-color")
                                .style("background-color", freightColorScale(component.data.name));
                            
                            // Add component name
                            componentDiv.append("span")
                                .text(component.data.name);
                            
                            // Add percentage
                            componentDiv.append("span")
                                .attr("class", "legend-percentage")
                                .text(componentPercentage + "%");
                            
                            // Add hover effects
                            componentDiv
                                .on("mouseover", function() {{
                                    // Dim all other chords
                                    paths.style("opacity", 0.3);
                                    // Keep current chord at full opacity
                                    paths.filter(d => d.data.name === component.data.name)
                                        .style("opacity", 1);
                                }})
                                .on("mouseout", function() {{
                                    // Reset all chords to normal opacity
                                    paths.style("opacity", 0.8);
                                }});
                        }});
                    }}
                }}
                }}
            </script>
        </body>
        </html>
        """
        
        st.markdown("#### NTPC Total Cost Breakdown - Sunburst Visualization")
        import streamlit.components.v1 as components
        # components.html(sunburst_html, height=650)
        
    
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
        from plotly.subplots import make_subplots
        import plotly.graph_objects as go
        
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
    
    benchmark_data = get_benchmarks()
    comprehensive_data = benchmark_data.get_comprehensive_comparison()
    comprehensive_data['ntpc_current'] = cost_metrics.get('avg_cost_per_ton', 0)
    
    # Create comprehensive comparison chart with color scaling
    ntpc_current = comprehensive_data['ntpc_current']
    
    # Create DataFrame for color scaling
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

if __name__ == "__main__":
    main()
