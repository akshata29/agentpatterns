"""
Streamlit Dashboard Launcher for Agent Framework Patterns

This script provides a proper entry point for the Streamlit dashboard
with correct asyncio handling and error management.
"""

import streamlit as st
import asyncio
import sys
import os
from pathlib import Path

# Add the parent directory to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import after path setup
try:
    from web_ui.dashboard_core import AgentFrameworkDashboard
except ImportError as e:
    st.error(f"Failed to import dashboard components: {e}")
    st.info("Make sure you've installed all dependencies: pip install -r requirements.txt")
    st.stop()

# Configure Streamlit
st.set_page_config(
    page_title="🤖 Agent Framework Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main entry point for the Streamlit app."""
    try:
        dashboard = AgentFrameworkDashboard()
        dashboard.run()
    except Exception as e:
        st.error(f"❌ Dashboard startup error: {str(e)}")
        with st.expander("🔍 Error Details"):
            st.exception(e)

if __name__ == "__main__":
    main()