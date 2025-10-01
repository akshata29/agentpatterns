"""
Microsoft Agent Framework - Interactive Web Dashboard

A modern, interactive web interface for running multi-agent orchestration patterns
with real-time progress tracking and beautiful visualizations.
"""

import streamlit as st
import asyncio
import time
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from typing import Dict, List, Any, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent_framework_patterns.sequential.step1_sequential import run_sequential_orchestration
from agent_framework_patterns.concurrent.step2_concurrent import run_concurrent_orchestration
from agent_framework_patterns.group_chat.step3_group_chat import run_group_chat_orchestration
from agent_framework_patterns.handoff.step4_handoff import run_handoff_orchestration
from agent_framework_patterns.magentic.step5_magentic import run_magentic_orchestration

# Configure Streamlit page
st.set_page_config(
    page_title="Agent Framework Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #0078D4 0%, #106EBE 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    .pattern-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #0078D4;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .progress-container {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .agent-status {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        color: white;
        font-weight: bold;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .status-running { background-color: #FFA500; }
    .status-completed { background-color: #28A745; }
    .status-pending { background-color: #6C757D; }
    .status-error { background-color: #DC3545; }
</style>
""", unsafe_allow_html=True)

class OrchestrationRunner:
    """Handles running orchestration patterns and tracking progress."""
    
    def __init__(self):
        self.pattern_functions = {
            "Sequential": run_sequential_orchestration,
            "Concurrent": run_concurrent_orchestration,
            "Group Chat": run_group_chat_orchestration,
            "Handoff": run_handoff_orchestration,
            "Magentic": run_magentic_orchestration,
        }
        
        self.pattern_descriptions = {
            "Sequential": "Agents work in a defined sequence: Planner → Researcher → Writer → Reviewer",
            "Concurrent": "Multiple agents work in parallel: Summarizer ⟺ ProsCons ⟺ RiskAssessor", 
            "Group Chat": "Iterative conversation: Writer ⟷ Reviewer ⟷ Moderator",
            "Handoff": "Dynamic routing: Router → Specialist Agents (Status/Returns/Support)",
            "Magentic": "Plan-driven collaboration with tool integration and task ledger"
        }
        
        self.pattern_icons = {
            "Sequential": "🔄",
            "Concurrent": "⚡", 
            "Group Chat": "💬",
            "Handoff": "🤝",
            "Magentic": "🎯"
        }
    
    async def run_pattern(self, pattern_name: str, task: str) -> Dict[str, Any]:
        """Run a specific orchestration pattern and return results."""
        if pattern_name not in self.pattern_functions:
            return {"success": False, "error": f"Unknown pattern: {pattern_name}"}
        
        try:
            start_time = time.time()
            
            # Capture stdout to get the pattern output
            import io
            import contextlib
            
            captured_output = io.StringIO()
            
            with contextlib.redirect_stdout(captured_output):
                await self.pattern_functions[pattern_name](task)
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            output_text = captured_output.getvalue()
            
            return {
                "success": True,
                "output": output_text,
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

def render_header():
    """Render the main dashboard header."""
    st.markdown("""
    <div class="main-header">
        <h1 style="color: white; margin: 0;">🤖 Microsoft Agent Framework Dashboard</h1>
        <p style="color: #E3F2FD; margin: 0.5rem 0 0 0;">
            Interactive Multi-Agent Orchestration Patterns with Real-time Progress Tracking
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render the sidebar with controls and information."""
    st.sidebar.markdown("## 🎯 Pattern Selection")
    
    runner = OrchestrationRunner()
    
    # Pattern selection
    selected_pattern = st.sidebar.selectbox(
        "Choose Orchestration Pattern:",
        options=list(runner.pattern_functions.keys()),
        index=0,
        help="Select which multi-agent orchestration pattern to execute"
    )
    
    # Display pattern info
    if selected_pattern:
        icon = runner.pattern_icons.get(selected_pattern, "🤖")
        description = runner.pattern_descriptions.get(selected_pattern, "")
        
        st.sidebar.markdown(f"""
        ### {icon} {selected_pattern}
        {description}
        """)
    
    st.sidebar.markdown("---")
    
    # Task input
    st.sidebar.markdown("## 📝 Task Configuration")
    
    # Predefined tasks for quick selection
    predefined_tasks = {
        "Business Strategy": "Develop a comprehensive digital transformation strategy for a mid-size company looking to modernize operations and improve customer experience.",
        "Product Launch": "Create a go-to-market plan for launching an AI-powered personal finance app targeting millennials and Gen Z users.",
        "Customer Service": "I received a damaged product in my order and need help with returning it for a full refund.",
        "Technical Support": "My smart home device isn't connecting to WiFi and I've tried the basic troubleshooting steps.",
        "Market Analysis": "Analyze the feasibility and market potential for a sustainable packaging startup in the food industry.",
        "Custom Task": ""
    }
    
    task_selection = st.sidebar.selectbox(
        "Quick Task Templates:",
        options=list(predefined_tasks.keys()),
        help="Choose a predefined task or select 'Custom Task' to enter your own"
    )
    
    if task_selection == "Custom Task":
        custom_task = st.sidebar.text_area(
            "Enter your custom task:",
            height=100,
            placeholder="Describe the task you want the agents to work on..."
        )
        final_task = custom_task
    else:
        final_task = predefined_tasks[task_selection]
        st.sidebar.text_area(
            "Selected Task:",
            value=final_task,
            height=100,
            disabled=True
        )
    
    # Execution button
    execute_button = st.sidebar.button(
        f"🚀 Execute {selected_pattern} Pattern",
        type="primary",
        use_container_width=True
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("## ℹ️ System Status")
    
    # Check environment
    import os
    azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
    deployment_name = os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT_NAME')
    
    if azure_endpoint and deployment_name:
        st.sidebar.success("✅ Azure OpenAI configured")
    else:
        st.sidebar.warning("⚠️ Azure OpenAI not configured")
        st.sidebar.markdown("Set environment variables:")
        st.sidebar.code("""
AZURE_OPENAI_ENDPOINT=your-endpoint
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=your-deployment
        """)
    
    return selected_pattern, final_task, execute_button

def render_pattern_overview():
    """Render overview of all available patterns."""
    st.markdown("## 🎯 Available Orchestration Patterns")
    
    runner = OrchestrationRunner()
    
    # Create columns for pattern cards
    cols = st.columns(3)
    patterns = list(runner.pattern_functions.keys())
    
    for i, pattern in enumerate(patterns):
        with cols[i % 3]:
            icon = runner.pattern_icons.get(pattern, "🤖")
            description = runner.pattern_descriptions.get(pattern, "")
            
            st.markdown(f"""
            <div class="pattern-card">
                <h4>{icon} {pattern}</h4>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

def render_execution_progress(pattern_name: str, task: str):
    """Render real-time execution progress."""
    st.markdown("## 🔄 Execution Progress")
    
    # Progress container
    progress_container = st.container()
    
    with progress_container:
        # Progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Agent status indicators
        st.markdown("### Agent Status")
        agent_status_container = st.container()
        
        # Execution metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>⏱️ Execution Time</h3>
                <p id="execution-time">Starting...</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>🤖 Active Agents</h3>
                <p id="active-agents">Initializing...</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>📊 Progress</h3>
                <p id="progress-percent">0%</p>
            </div>
            """, unsafe_allow_html=True)
        
        return progress_bar, status_text, agent_status_container

def render_results(result: Dict[str, Any], pattern_name: str):
    """Render execution results with visualizations."""
    st.markdown("## 📊 Execution Results")
    
    if result["success"]:
        # Success metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Execution Status",
                "✅ Success",
                delta="Completed"
            )
        
        with col2:
            st.metric(
                "Execution Time", 
                f"{result['execution_time']:.2f}s",
                delta=f"Pattern: {pattern_name}"
            )
        
        with col3:
            st.metric(
                "Timestamp",
                datetime.fromisoformat(result['timestamp']).strftime("%H:%M:%S"),
                delta="Latest Run"
            )
        
        # Output display
        st.markdown("### 📋 Detailed Output")
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📝 Full Output", "🎯 Key Insights", "📊 Analytics"])
        
        with tab1:
            st.text_area(
                "Complete Execution Output:",
                value=result["output"],
                height=400,
                disabled=True
            )
        
        with tab2:
            # Extract key insights (simple parsing)
            output_lines = result["output"].split('\n')
            insights = [line for line in output_lines if any(keyword in line.lower() for keyword in ['✓', '✅', 'completed', 'result', 'summary'])]
            
            if insights:
                st.markdown("**Key Execution Milestones:**")
                for insight in insights[:10]:  # Show top 10
                    if insight.strip():
                        st.markdown(f"• {insight.strip()}")
            else:
                st.info("No specific insights extracted from output.")
        
        with tab3:
            # Create simple analytics
            execution_data = {
                'Metric': ['Execution Time', 'Output Length', 'Lines Generated'],
                'Value': [
                    result['execution_time'],
                    len(result['output']),
                    len(result['output'].split('\n'))
                ]
            }
            
            df = pd.DataFrame(execution_data)
            
            fig = px.bar(
                df, 
                x='Metric', 
                y='Value',
                title=f"{pattern_name} Pattern - Execution Analytics",
                color='Value',
                color_continuous_scale='Blues'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Download option
        st.download_button(
            label="📥 Download Results",
            data=json.dumps(result, indent=2),
            file_name=f"{pattern_name.lower()}_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    else:
        # Error display
        st.error(f"❌ Execution failed: {result.get('error', 'Unknown error')}")
        
        with st.expander("🔍 Error Details"):
            st.code(result.get('error', 'No error details available'))

async def main():
    """Main dashboard application."""
    render_header()
    
    # Sidebar controls
    selected_pattern, task, execute_button = render_sidebar()
    
    # Main content area
    if not execute_button:
        render_pattern_overview()
        
        st.markdown("## 🚀 Getting Started")
        st.info("""
        1. **Select a pattern** from the sidebar
        2. **Choose or enter a task** to process  
        3. **Click Execute** to run the orchestration
        4. **Monitor progress** and view results in real-time
        """)
        
        # Show example tasks
        st.markdown("### 💡 Example Tasks")
        
        examples = [
            "Develop a marketing strategy for a new product launch",
            "Analyze the pros and cons of remote work policies", 
            "Help with a customer service inquiry about returns",
            "Create a comprehensive business transformation plan"
        ]
        
        for example in examples:
            st.markdown(f"• {example}")
    
    else:
        if not task.strip():
            st.warning("⚠️ Please enter a task to execute.")
            return
        
        # Show execution details
        st.markdown(f"## 🎯 Executing: {selected_pattern} Pattern")
        st.markdown(f"**Task:** {task}")
        
        # Progress tracking
        progress_bar, status_text, agent_status_container = render_execution_progress(selected_pattern, task)
        
        # Simulate progress updates
        progress_steps = [
            "Initializing agents...",
            "Starting orchestration...", 
            "Agents processing task...",
            "Generating responses...",
            "Finalizing results..."
        ]
        
        for i, step in enumerate(progress_steps):
            progress_bar.progress((i + 1) / len(progress_steps))
            status_text.text(step)
            time.sleep(0.5)  # Simulate work
        
        # Execute the actual pattern
        runner = OrchestrationRunner()
        
        with st.spinner("🤖 Running Agent Framework orchestration..."):
            result = await runner.run_pattern(selected_pattern, task)
        
        # Update progress to complete
        progress_bar.progress(1.0)
        status_text.success("✅ Execution completed!")
        
        # Display results
        render_results(result, selected_pattern)

def run_dashboard():
    """Entry point for the Streamlit dashboard."""
    try:
        # Run the async main function
        asyncio.run(main())
    except Exception as e:
        st.error(f"❌ Dashboard error: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    run_dashboard()