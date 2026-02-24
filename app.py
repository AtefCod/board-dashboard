import streamlit as st
import pandas as pd
from pathlib import Path
import sys
import plotly.graph_objects as go

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.data_processor import load_and_process_csvs, load_from_local_directory
from utils.validators import validate_csv_structure
from components.metrics import calculate_portfolio_metrics, identify_risk_areas
from components.charts import create_cost_breakdown_chart, create_budget_vs_actual_chart
from components.exports import export_to_powerpoint, export_to_pdf

# Page configuration
st.set_page_config(
    layout="wide",
    page_title="Board Weekly Project Review",
    page_icon="📊"
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .header-title {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if 'master_df' not in st.session_state:
    st.session_state.master_df = None
if 'project_list' not in st.session_state:
    st.session_state.project_list = []

# ============================================================================
# SIDEBAR - Weekly Data Upload & Directory Loading
# ============================================================================
st.sidebar.header("📁 Weekly Data Upload")

col_local, col_upload = st.sidebar.columns(2)

with col_local:
    if st.button("📂 Load Local Data", key="load_local"):
        with st.spinner("Loading from /data folder..."):
            try:
                master_df = load_from_local_directory("./data")
                if not master_df.empty:
                    st.session_state.master_df = master_df
                    st.session_state.project_list = master_df['Prime Contract #'].unique().tolist() if 'Prime Contract #' in master_df.columns else []
                    st.sidebar.success(f"✅ Loaded {len(master_df)} records from local folder!")
                else:
                    st.sidebar.warning("No CSV files found in /data folder")
            except Exception as e:
                st.sidebar.error(f"❌ Error: {str(e)}")

with col_upload:
    st.write("")  # Spacer

uploaded_csvs = st.sidebar.file_uploader(
    "Or upload CSV files",
    type=['csv', 'xlsx'],
    accept_multiple_files=True,
    key="csv_uploader"
)

uploaded_mpps = st.sidebar.file_uploader(
    "Upload Project Schedules (MPP)",
    type=['mpp'],
    accept_multiple_files=True,
    key="mpp_uploader"
)

# Process uploaded files
if uploaded_csvs:
    with st.spinner("Processing uploaded files..."):
        try:
            master_df = load_and_process_csvs(uploaded_csvs)
            st.session_state.master_df = master_df
            st.session_state.project_list = master_df['Prime Contract #'].unique().tolist() if 'Prime Contract #' in master_df.columns else []
            st.sidebar.success("✅ Files processed successfully!")
        except Exception as e:
            st.sidebar.error(f"❌ Error processing files: {str(e)}")

# ============================================================================
# MAIN DASHBOARD - EXECUTIVE SUMMARY
# ============================================================================
st.markdown("<div class='header-title'>📊 Board of Directors: Weekly Progress Report</div>", unsafe_allow_html=True)

if st.session_state.master_df is not None:
    master_df = st.session_state.master_df
    
    # Calculate portfolio metrics
    metrics = calculate_portfolio_metrics(master_df)
    
    # Display key metrics
    st.subheader("💰 Financial Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Portfolio Revenue",
            f"${metrics['total_revenue']:,.2f}",
            delta=f"{metrics['revenue_variance']:.1f}%" if metrics['revenue_variance'] != 0 else None
        )
    
    with col2:
        st.metric(
            "Total Cost To Date",
            f"${metrics['total_cost']:,.2f}",
            delta=f"{metrics['cost_variance']:.1f}%" if metrics['cost_variance'] != 0 else None
        )
    
    with col3:
        st.metric(
            "Net Cash Flow",
            f"${metrics['net_cash_flow']:,.2f}",
            delta_color="inverse" if metrics['net_cash_flow'] < 0 else "normal"
        )
    
    with col4:
        st.metric(
            "Portfolio Health",
            f"{metrics['portfolio_health']}%"
        )
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Cost Analysis",
        "🏗️ Project Details",
        "📅 Schedule",
        "🎯 Critical Issues",
        "📤 Export Reports"
    ])
    
    # ========================================================================
    # TAB 1: Cost Analysis
    # ========================================================================
    with tab1:
        st.subheader("📊 Cost & Financial Analysis")
        
        # Financial Summary by Project
        st.markdown("### Portfolio Summary by Project")
        
        if 'Prime Contract #' in master_df.columns:
            project_summary = master_df.groupby('Prime Contract #').agg({
                'Revised Contract Total': 'first',
                'Cost To Date Total': 'sum',
                'Prime Invoice Total': 'sum',
                'Cash Flow Total': 'sum'
            }).reset_index()
            
            project_summary.columns = ['Project ID', 'Contract Total', 'Cost to Date', 'Invoiced', 'Cash Flow']
            project_summary['Status'] = project_summary.apply(
                lambda x: '🔴 Critical' if x['Cash Flow'] < -1000 else '🟡 Monitor' if x['Cash Flow'] < 0 else '🟢 Healthy',
                axis=1
            )
            
            st.dataframe(project_summary, use_container_width=True, height=200)
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("### Cost Breakdown by Job Code")
            # Cost by Job Code
            if 'Job Cost Code Description' in master_df.columns:
                cost_by_code = master_df.groupby('Job Cost Code Description')['Cost To Date Total'].sum().sort_values(ascending=False).head(10)
                fig_cost = create_cost_breakdown_chart(cost_by_code)
                st.plotly_chart(fig_cost, use_container_width=True)
        
        with col_right:
            st.markdown("### Budget vs Actual by Project")
            # Budget vs Actual by Project
            if 'Prime Contract #' in master_df.columns:
                budget_actual = master_df.groupby('Prime Contract #').agg({
                    'Revised Contract Total': 'first',
                    'Cost To Date Total': 'sum'
                }).reset_index()
                fig_budget = create_budget_vs_actual_chart(budget_actual)
                st.plotly_chart(fig_budget, use_container_width=True)
        
        # Detailed Analysis
        st.markdown("### Detailed Cost Codes Analysis")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            selected_project_analysis = st.selectbox(
                "Filter by Project for detailed analysis:",
                ['All Projects'] + sorted(master_df['Prime Contract #'].unique().tolist()) if 'Prime Contract #' in master_df.columns else ['All'],
                key="analysis_project_filter"
            )
        
        if selected_project_analysis == 'All Projects':
            detail_df = master_df
        else:
            detail_df = master_df[master_df['Prime Contract #'] == selected_project_analysis]
        
        # Show detailed table
        display_cols = [col for col in [
            'Prime Contract #', 
            'Job Cost Code',
            'Job Cost Code Description', 
            'Revised Contract Total',
            'Prime Invoice Total',
            'Cost To Date Total',
            'Cash Flow Total',
            'Markup %',
            'Margin %'
        ] if col in detail_df.columns]
        
        st.dataframe(detail_df[display_cols].sort_values('Cost To Date Total', ascending=False), 
                    use_container_width=True, height=400)
    
    # ========================================================================
    # TAB 2: Project Details
    # ========================================================================
    with tab2:
        st.subheader("🏗️ Individual Project Deep Dive")
        
        if st.session_state.project_list:
            selected_project = st.selectbox(
                "Select Project",
                st.session_state.project_list,
                key="project_selector"
            )
            
            project_data = master_df[master_df['Prime Contract #'] == selected_project]
            
            if not project_data.empty:
                # Project Summary Cards
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    contract_total = project_data['Revised Contract Total'].iloc[0] if 'Revised Contract Total' in project_data.columns else 0
                    st.metric("Contract Total", f"${contract_total:,.0f}")
                
                with col2:
                    cost_total = project_data['Cost To Date Total'].sum() if 'Cost To Date Total' in project_data.columns else 0
                    st.metric("Total Cost to Date", f"${cost_total:,.0f}")
                
                with col3:
                    invoiced = project_data['Prime Invoice Total'].sum() if 'Prime Invoice Total' in project_data.columns else 0
                    st.metric("Total Invoiced", f"${invoiced:,.0f}")
                
                with col4:
                    cash_flow = project_data['Cash Flow Total'].sum() if 'Cash Flow Total' in project_data.columns else 0
                    status_color = "🔴" if cash_flow < 0 else "🟢"
                    st.metric(f"{status_color} Cash Flow", f"${cash_flow:,.0f}")
                
                # Cost Breakdown by Job Cost Code
                st.markdown("### Cost Breakdown by Job Code")
                job_breakdown = project_data.groupby('Job Cost Code Description').agg({
                    'Revised Contract Total': 'first',
                    'Cost To Date Total': 'sum',
                    'Prime Invoice Total': 'sum',
                    'Cash Flow Total': 'sum'
                }).reset_index()
                
                job_breakdown.columns = ['Job Code', 'Budget', 'Cost to Date', 'Invoiced', 'Cash Flow']
                job_breakdown = job_breakdown.sort_values('Cost to Date', ascending=False)
                
                st.dataframe(job_breakdown, use_container_width=True)
                
                # Issues on this project
                st.markdown("### Project Issues")
                
                col_risk1, col_risk2 = st.columns(2)
                
                with col_risk1:
                    negative_codes = job_breakdown[job_breakdown['Cash Flow'] < -100]
                    if not negative_codes.empty:
                        st.warning(f"⚠️ {len(negative_codes)} cost codes with negative cash flow")
                        st.dataframe(negative_codes[['Job Code', 'Cash Flow']], use_container_width=True)
                    else:
                        st.success("✅ No negative cash flow issues")
                
                with col_risk2:
                    overruns = job_breakdown[job_breakdown['Cost to Date'] > job_breakdown['Budget']]
                    if not overruns.empty:
                        st.error(f"🔴 {len(overruns)} cost codes over budget")
                        st.dataframe(overruns[['Job Code', 'Budget', 'Cost to Date']], use_container_width=True)
                    else:
                        st.success("✅ No cost overruns")
                
                # Detailed view
                st.markdown("### All Cost Codes - Detailed View")
                display_cols = [col for col in [
                    'Job Cost Code',
                    'Job Cost Code Description',
                    'Revised Contract Total',
                    'Prime Invoice Total',
                    'Cost To Date Total',
                    'Cash Flow Total',
                    'Markup %',
                    'Margin %'
                ] if col in project_data.columns]
                
                st.dataframe(project_data[display_cols], use_container_width=True)
        else:
            st.info("No projects available. Please upload CSV files.")
    
    # ========================================================================
    # TAB 3: Schedule
    # ========================================================================
    with tab3:
        st.subheader("📅 Schedule: Next 14 Days")
        
        if uploaded_mpps:
            st.info("📌 MPP file parsing functionality to be implemented")
            st.write("Upload project schedule files to view upcoming tasks and critical path items.")
        else:
            st.warning("⚠️ No MPP files uploaded. Upload project schedules to view upcoming tasks.")
        
        # Placeholder for schedule data
        st.markdown("""
            **Expected Information:**
            - Critical Path Tasks
            - Upcoming Milestones
            - Resource Allocation
            - Schedule Risks
        """)
    
    # ========================================================================
    # TAB 4: Critical Issues
    # ========================================================================
    with tab4:
        st.subheader("🎯 Critical Issues & Highlights")
        
        # Get risk areas
        risks = identify_risk_areas(master_df)
        
        # Display risks in tabs
        risk_tab1, risk_tab2, risk_tab3 = st.tabs([
            f"🔴 Negative Cash Flow ({len(risks['negative_cash_flow'])})",
            f"⚠️ Cost Overruns ({len(risks['cost_overruns'])})",
            "📊 Portfolio Health"
        ])
        
        with risk_tab1:
            if risks['negative_cash_flow']:
                st.warning(f"⚠️ {len(risks['negative_cash_flow'])} cost codes showing negative cash flow - PRIORITY ACTION REQUIRED")
                
                # Create dataframe for display
                negative_cf_data = []
                for issue in risks['negative_cash_flow']:
                    negative_cf_data.append({
                        'Project': issue['project'],
                        'Job Cost Code': issue['cost_code'],
                        'Cash Flow': f"${issue['cash_flow']:,.2f}"
                    })
                
                df_negative = pd.DataFrame(negative_cf_data)
                st.dataframe(df_negative, use_container_width=True)
                
                st.markdown("""
                **Action Items:**
                - Review project schedule for delays
                - Verify invoice status and billing opportunities
                - Check for scope creep or change orders
                - Consider cost mitigation strategies
                """)
            else:
                st.success("✅ No negative cash flow issues detected.")
        
        with risk_tab2:
            if risks['cost_overruns']:
                st.error(f"🔴 {len(risks['cost_overruns'])} cost codes exceeding contract total - IMMEDIATE ESCALATION REQUIRED")
                
                # Create dataframe for display
                overrun_data = []
                for issue in risks['cost_overruns']:
                    overrun_data.append({
                        'Project': issue['project'],
                        'Job Cost Code': issue['cost_code'],
                        'Overrun Amount': f"${issue['overage_amount']:,.2f}"
                    })
                
                df_overruns = pd.DataFrame(overrun_data)
                st.dataframe(df_overruns, use_container_width=True)
                
                st.markdown("""
                **Immediate Actions Required:**
                - Request change order approval
                - Meet with project manager and client
                - Document scope changes
                - Adjust project budget if necessary
                """)
            else:
                st.success("✅ No cost overruns detected.")
        
        with risk_tab3:
            health_score = metrics.get('portfolio_health', 50)
            cost_ratio = metrics.get('cost_to_revenue_ratio', 50)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Health gauge
                fig_gauge = go.Figure(go.Indicator(
                    mode='gauge+number',
                    value=health_score,
                    title={'text': 'Portfolio Health'},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': 'darkblue'},
                        'steps': [
                            {'range': [0, 40], 'color': '#ff6b6b'},
                            {'range': [40, 70], 'color': '#ffd93d'},
                            {'range': [70, 100], 'color': '#6bcf7f'}
                        ]
                    }
                ))
                fig_gauge.update_layout(height=400)
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            with col2:
                st.metric("Cost-to-Revenue Ratio", f"{cost_ratio:.1f}%", 
                         delta="Healthy" if cost_ratio < 75 else "Watch" if cost_ratio < 90 else "Critical")
                
                st.markdown(f"""
                **Health Assessment:**
                - Ratio Target: 70-80% (25-30% margin)
                - Current Ratio: {cost_ratio:.1f}%
                - Status: {"🟢 Healthy" if cost_ratio < 75 else "🟡 Monitor" if cost_ratio < 90 else "🔴 Critical"}
                
                **Recommended Actions:**
                {
                    "- Continue current cost management practices" if cost_ratio < 75 
                    else "- Review labor allocation and productivity"
                    if cost_ratio < 90
                    else "- Immediate cost reduction plan required"
                }
                """)
        
    
    # ========================================================================
    # TAB 5: Export Reports
    # ========================================================================
    with tab5:
        st.subheader("📤 Generate Board Reports")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Export to PowerPoint", key="ppt_export"):
                with st.spinner("Generating PowerPoint report..."):
                    try:
                        ppt_file = export_to_powerpoint(master_df, metrics)
                        if ppt_file:
                            with open(ppt_file, "rb") as f:
                                st.download_button(
                                    label="⬇️ Download PowerPoint",
                                    data=f.read(),
                                    file_name="Board_Weekly_Report.pptx",
                                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                                )
                            st.success("✅ PowerPoint generated successfully!")
                        else:
                            st.error("Failed to generate PowerPoint")
                    except Exception as e:
                        st.error(f"Error creating PowerPoint: {str(e)}")
        
        with col2:
            if st.button("📄 Export to PDF", key="pdf_export"):
                with st.spinner("Generating PDF report..."):
                    try:
                        pdf_file = export_to_pdf(master_df, metrics)
                        if pdf_file:
                            with open(pdf_file, "rb") as f:
                                st.download_button(
                                    label="⬇️ Download PDF",
                                    data=f.read(),
                                    file_name="Board_Weekly_Report.pdf",
                                    mime="application/pdf"
                                )
                            st.success("✅ PDF generated successfully!")
                        else:
                            st.error("Failed to generate PDF")
                    except Exception as e:
                        st.error(f"Error creating PDF: {str(e)}")
        
        st.info("""
            📌 **Report Contents:**
            - Executive Summary with key metrics
            - Financial overview and cash flow analysis
            - Project-by-project breakdown
            - Critical issues and recommendations
        """)

else:
    st.info("👈 Upload CSV files in the sidebar or click 'Load Local Data'")
    st.markdown("""
        ## 🚀 Getting Started
        
        ### Option 1: Upload CSV Files
        1. Click **Upload** in the sidebar
        2. Select your "Details By Project, Prime Contr.csv" files
        3. Dashboard updates automatically
        
        ### Option 2: Load from /data Folder (Recommended for Weekly Updates)
        1. Create a `/data` folder in the same directory as this app
        2. Copy your weekly "Details By Project, Prime Contr.csv" files into it
        3. Click **Load Local Data** in the sidebar
        4. Each week, simply replace the files and click to refresh!
        
        ### Expected CSV Columns
        Your CSV files should include:
        - **Prime Contract #** - Project identifier (e.g., 134-04-001)
        - **Job Cost Code** - Code for the work section
        - **Job Cost Code Description** - Description (e.g., "Site Work and Excavation")
        - **Revised Contract Total** - Total project/section budget
        - **Prime Invoice Total** - Amount billed to date
        - **Cost To Date Total** - Actual costs incurred
        - **Cash Flow Total** - Invoice Total minus Cost to Date
        - **Markup %** - Markup percentage
        - **Margin %** - Margin percentage
        
        ### Dashboard Features
        📊 **Cost Analysis** - View spending by project and job code
        🏗️ **Project Details** - Deep dive into individual projects
        📅 **Schedule** - View upcoming milestones (when MPP files are uploaded)
        🎯 **Critical Issues** - See negative cash flow and cost overruns
        📤 **Export Reports** - Generate PowerPoint and PDF for board presentations
        
        ### Financial Status Overview (Sample)
        | Project | Contract | Cost to Date | Invoiced | Cash Flow | Status |
        |---------|----------|-------------|----------|-----------|--------|
        | 5258 | $1,632,325 | $36,658 | $0 | -$36,658 | 🔴 Incurring Costs |
        | 5262 | $1,886,024 | $55,550 | $164,239 | +$108,689 | 🟢 Positive |
        | 5266 | $1,974,825 | $169,983 | $154,090 | -$15,893 | 🟡 Monitor |
    """)
