"""
Streamlit interface for Procore Budget App
"""
import streamlit as st
import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any

# Import our modules
from src.main import ProcoreBudgetApp
from config import settings

# Page configuration
st.set_page_config(
    page_title="Procore Budget Consolidation App",
    page_icon="📊",
    layout="wide"
)

def main():
    """Main Streamlit application"""
    
    st.title("📊 Procore Budget Consolidation App")
    st.markdown("Consolidate budget data from multiple Procore projects and export to CSV")
    
    # Initialize session state
    if 'app' not in st.session_state:
        st.session_state.app = ProcoreBudgetApp()
    
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if 'companies' not in st.session_state:
        st.session_state.companies = []
    
    if 'projects' not in st.session_state:
        st.session_state.projects = []
    
    if 'selected_company_id' not in st.session_state:
        st.session_state.selected_company_id = None
    
    if 'consolidated_data' not in st.session_state:
        st.session_state.consolidated_data = None
    
    # Sidebar for authentication
    with st.sidebar:
        st.header("🔐 Authentication")
        
        if not st.session_state.authenticated:
            st.info("Enter your Procore authorization code to get started")
            
            # Configuration
            st.subheader("Configuration")
            environment = st.selectbox(
                "Environment",
                ["sandbox", "production"],
                index=0,
                help="Choose between sandbox (testing) or production environment"
            )
            
            # Update settings
            settings.ENVIRONMENT = environment
            
            # Authorization code input
            auth_code = st.text_input(
                "Authorization Code",
                type="password",
                help="Get this from the Procore OAuth authorization URL"
            )
            
            if st.button("Authenticate"):
                if auth_code:
                    try:
                        with st.spinner("Authenticating..."):
                            token_data = st.session_state.app.authenticate_with_code(auth_code)
                        
                        st.success("✅ Authentication successful!")
                        st.session_state.authenticated = True
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Authentication failed: {str(e)}")
                else:
                    st.warning("Please enter an authorization code")
            
            # Show OAuth URL for getting authorization code
            st.subheader("Get Authorization Code")
            st.markdown("1. Click the button below to get your authorization code")
            st.markdown("2. Log in to Procore and authorize the app")
            st.markdown("3. Copy the authorization code and paste it above")
            
            client_id = settings.PROCORE_CLIENT_ID
            if client_id and client_id != "your_client_id_here":
                auth_url = f"https://login.procore.com/oauth/authorize?response_type=code&client_id={client_id}&redirect_uri={settings.PROCORE_REDIRECT_URI}"
                
                if st.button("🔗 Get Authorization Code"):
                    st.markdown(f"[Click here to authorize]({auth_url})")
                    st.code(auth_url)
            else:
                st.warning("⚠️ Please set your PROCORE_CLIENT_ID in the .env file")
        
        else:
            st.success("✅ Authenticated")
            if st.button("🔄 Re-authenticate"):
                st.session_state.authenticated = False
                st.session_state.projects = []
                st.session_state.consolidated_data = None
                st.rerun()
    
    # Main content
    if st.session_state.authenticated:
        
        # Company and Project Selection
        st.header("🏢 Company Selection")
        
        if st.button("🔄 Load Companies"):
            try:
                with st.spinner("Loading companies..."):
                    st.session_state.companies = st.session_state.app.get_available_companies()
                st.success(f"✅ Loaded {len(st.session_state.companies)} companies")
            except Exception as e:
                st.error(f"❌ Failed to load companies: {str(e)}")
        
        if st.session_state.companies:
            # Company selection
            company_options = {
                f"{c['name']} (ID: {c['id']})": c['id'] 
                for c in st.session_state.companies
            }
            
            selected_company_name = st.selectbox(
                "Select a company:",
                options=[""] + list(company_options.keys()),
                help="Select the company to load projects from"
            )
            
            if selected_company_name:
                st.session_state.selected_company_id = company_options[selected_company_name]
                
                # Load projects for selected company
                st.header("📋 Project Selection")
                
                if st.button("🔄 Load Projects"):
                    try:
                        with st.spinner("Loading projects..."):
                            st.session_state.projects = st.session_state.app.get_available_projects(st.session_state.selected_company_id)
                        st.success(f"✅ Loaded {len(st.session_state.projects)} projects")
                        
                        # Show first few projects as preview
                        if st.session_state.projects:
                            st.subheader("Project Preview")
                            preview_df = pd.DataFrame(st.session_state.projects[:5])  # Show first 5 projects
                            if 'name' in preview_df.columns and 'id' in preview_df.columns:
                                st.dataframe(preview_df[['id', 'name']], use_container_width=True)
                            
                    except Exception as e:
                        st.error(f"❌ Failed to load projects: {str(e)}")
                        st.error("This might be due to:")
                        st.error("• Insufficient permissions for the selected company")
                        st.error("• The company_id format is incorrect")
                        st.error("• Your OAuth token doesn't have access to this company")
                        
                        # Try without company_id as fallback
                        if st.button("🔄 Try Loading All Projects (No Company Filter)"):
                            try:
                                with st.spinner("Loading all projects..."):
                                    st.session_state.projects = st.session_state.app.get_available_projects()
                                st.success(f"✅ Loaded {len(st.session_state.projects)} projects (all companies)")
                            except Exception as e2:
                                st.error(f"❌ Also failed without company filter: {str(e2)}")
            else:
                st.info("Please select a company first to load projects")
        
        if st.session_state.projects:
            # Display projects in a table
            projects_df = pd.DataFrame(st.session_state.projects)
            st.subheader("Available Projects")
            st.dataframe(projects_df[['id', 'name', 'project_number']], use_container_width=True)
            
            # Project selection
            st.subheader("Select Projects to Consolidate")
            
            # Create multiselect for project selection
            project_options = {
                f"{p['name']} (ID: {p['id']})": p['id'] 
                for p in st.session_state.projects
            }
            
            selected_project_names = st.multiselect(
                "Choose up to 6 projects:",
                options=list(project_options.keys()),
                max_selections=6,
                help="Select the projects you want to consolidate budget data from"
            )
            
            selected_project_ids = [project_options[name] for name in selected_project_names]
            
            if selected_project_ids:
                st.info(f"Selected {len(selected_project_ids)} projects")
                
                # Consolidate Data Button
                if st.button("🔄 Consolidate Budget Data", type="primary"):
                    try:
                        with st.spinner("Consolidating budget data from selected projects..."):
                            st.session_state.consolidated_data = st.session_state.app.consolidate_budget_data(selected_project_ids)
                        
                        st.success("✅ Budget data consolidated successfully!")
                        
                    except Exception as e:
                        st.error(f"❌ Failed to consolidate data: {str(e)}")
        
        # Data Display and Export
        if st.session_state.consolidated_data:
            st.header("📊 Consolidated Data")
            
            consolidated_data = st.session_state.consolidated_data
            summary_stats = consolidated_data.get('summary_stats', {})
            aggregated_data = consolidated_data.get('aggregated_data', {})
            
            # Summary Statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Projects Processed", summary_stats.get('total_projects', 0))
            with col2:
                budget_items = summary_stats.get('budget_line_items', {}).get('total_items', 0)
                st.metric("Budget Line Items", budget_items)
            with col3:
                commitments = summary_stats.get('commitments', {}).get('total_commitments', 0)
                st.metric("Commitments", commitments)
            
            # Data Preview Tabs
            tab1, tab2, tab3 = st.tabs(["Budget Line Items", "Commitments", "Prime Contracts"])
            
            with tab1:
                budget_df = aggregated_data.get('budget_line_items')
                if not budget_df.empty:
                    st.dataframe(budget_df, use_container_width=True)
                    st.info(f"Total budget line items: {len(budget_df)}")
                else:
                    st.info("No budget line items data available")
            
            with tab2:
                commitments_df = aggregated_data.get('commitments')
                if not commitments_df.empty:
                    st.dataframe(commitments_df, use_container_width=True)
                    st.info(f"Total commitments: {len(commitments_df)}")
                else:
                    st.info("No commitments data available")
            
            with tab3:
                contracts_df = aggregated_data.get('prime_contracts')
                if not contracts_df.empty:
                    st.dataframe(contracts_df, use_container_width=True)
                    st.info(f"Total prime contracts: {len(contracts_df)}")
                else:
                    st.info("No prime contracts data available")
            
            # Export Section
            st.header("📥 Export Data")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                if st.button("💾 Export to CSV", type="primary"):
                    try:
                        with st.spinner("Exporting data to CSV..."):
                            exported_files = st.session_state.app.export_consolidated_data()
                        
                        st.success("✅ Data exported successfully!")
                        
                        # Display download links
                        for data_type, file_path in exported_files.items():
                            if os.path.exists(file_path):
                                with open(file_path, 'rb') as f:
                                    st.download_button(
                                        label=f"📄 Download {data_type.replace('_', ' ').title()}",
                                        data=f.read(),
                                        file_name=os.path.basename(file_path),
                                        mime="text/csv"
                                    )
                    
                    except Exception as e:
                        st.error(f"❌ Failed to export data: {str(e)}")
            
            with col2:
                st.info("💡 Files will be saved to the output directory")
                st.code(settings.OUTPUT_DIR)
    
    else:
        # Welcome screen
        st.markdown("""
        ## Welcome to Procore Budget Consolidation App
        
        This application helps you:
        - 🔐 Authenticate with Procore API
        - 📋 Select up to 6 projects
        - 📊 Consolidate budget, commitments, and prime contract data
        - 📥 Export consolidated data to CSV files
        
        ### Getting Started:
        1. **Set up your Procore API credentials** in the `.env` file
        2. **Get an authorization code** using the link in the sidebar
        3. **Authenticate** with your authorization code
        4. **Select projects** to consolidate
        5. **Export** your data to CSV
        
        ### Required API Credentials:
        - `PROCORE_CLIENT_ID`: Your Procore OAuth Client ID
        - `PROCORE_CLIENT_SECRET`: Your Procore OAuth Client Secret
        
        Get these from: https://developers.procore.com/
        """)

if __name__ == "__main__":
    main()
