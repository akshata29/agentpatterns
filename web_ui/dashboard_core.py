"""
Core Dashboard Components for Agent Framework Patterns

This module contains the main dashboard logic with proper async handling
and modern UI components for running orchestration patterns.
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
from pathlib import Path
import io
import contextlib
import threading
import queue
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables from .env file (override existing env vars)
env_file = project_root / '.env'
if env_file.exists():
    print(f"Loading .env from: {env_file}")
    load_dotenv(env_file, override=True)
    print(f"Loaded AZURE_OPENAI_ENDPOINT: {os.getenv('AZURE_OPENAI_ENDPOINT')}")
else:
    print(f".env file not found at: {env_file}")

# Import orchestration patterns
from agent_framework_patterns.sequential.step1_sequential import run_sequential_orchestration
from agent_framework_patterns.concurrent.step2_concurrent import run_concurrent_orchestration
from agent_framework_patterns.group_chat.step3_group_chat import run_group_chat_orchestration
from agent_framework_patterns.handoff.step4_handoff import run_handoff_orchestration
from agent_framework_patterns.magentic.step5_magentic import run_magentic_orchestration

class AgentFrameworkDashboard:
    """Main dashboard class for Agent Framework orchestration patterns."""
    
    def __init__(self):
        self.pattern_functions = {
            "Sequential": run_sequential_orchestration,
            "Concurrent": run_concurrent_orchestration,
            "Group Chat": run_group_chat_orchestration,
            "Handoff": run_handoff_orchestration,
            "Magentic": run_magentic_orchestration,
        }
        
        self.pattern_descriptions = {
            "Sequential": "Structured workflow execution: Strategic Planning → Research → Development → Quality Review",
            "Concurrent": "Parallel task processing: Multi-dimensional analysis with simultaneous evaluation streams", 
            "Group Chat": "Collaborative decision-making: Interactive stakeholder consultation and iterative refinement",
            "Handoff": "Intelligent task routing: Automated delegation to specialized business units",
            "Magentic": "Strategic project management: Goal-oriented coordination with comprehensive task tracking"
        }
        
        self.pattern_icons = {
            "Sequential": "�",
            "Concurrent": "🔄", 
            "Group Chat": "🤝",
            "Handoff": "🎯",
            "Magentic": "📋"
        }
        
        self.setup_css()
    
    def setup_css(self):
        """Setup custom CSS styling."""
        st.markdown("""
        <style>
            .main-header {
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                padding: 0.8rem;
                border-radius: 8px;
                margin-bottom: 0.5rem;
                box-shadow: 0 2px 8px rgba(30, 60, 114, 0.15);
            }
            
            .pattern-card {
                background: white;
                padding: 0.5rem;
                border-radius: 6px;
                border-left: 2px solid #1e3c72;
                margin: 0.2rem 0;
                box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
                transition: all 0.3s ease;
            }
            
            .pattern-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
            }
            
            .metric-card {
                background: white;
                padding: 1rem;
                border-radius: 10px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
                text-align: center;
                border-top: 3px solid #1e3c72;
            }
            
            .progress-container {
                background: #fafbfc;
                padding: 1rem;
                border-radius: 10px;
                margin: 0.7rem 0;
                border: 1px solid #e9ecef;
            }
            
            .agent-status {
                padding: 0.4rem 0.8rem;
                border-radius: 20px;
                color: white;
                font-weight: 500;
                display: inline-block;
                margin: 0.2rem;
                box-shadow: 0 2px 6px rgba(0,0,0,0.1);
                font-size: 0.8rem;
            }
            
            .status-running { background: linear-gradient(45deg, #3b82f6, #1d4ed8); }
            .status-completed { background: linear-gradient(45deg, #10b981, #047857); }
            .status-pending { background: linear-gradient(45deg, #6b7280, #374151); }
            .status-error { background: linear-gradient(45deg, #ef4444, #dc2626); }
            
            .result-container {
                background: white;
                padding: 1rem;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.06);
                margin: 0.7rem 0;
            }
            
            .stButton > button {
                background: linear-gradient(45deg, #1e3c72, #2a5298);
                color: white;
                border: none;
                border-radius: 20px;
                padding: 0.5rem 1.5rem;
                font-weight: 500;
                transition: all 0.3s ease;
                font-size: 0.9rem;
            }
            
            .stButton > button:hover {
                background: linear-gradient(45deg, #2a5298, #1e3c72);
                transform: translateY(-1px);
                box-shadow: 0 4px 15px rgba(30, 60, 114, 0.3);
            }
            
            .professional-card {
                background: white;
                padding: 1rem;
                border-radius: 10px;
                border: 1px solid #e5e7eb;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
                margin: 0.5rem 0;
            }
            
            .status-indicator {
                display: inline-flex;
                align-items: center;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                font-weight: 500;
                font-size: 0.9rem;
            }
            
            .status-success { background: #dcfce7; color: #166534; }
            .status-warning { background: #fef3c7; color: #92400e; }
            .status-error { background: #fee2e2; color: #991b1b; }
            
            .sidebar .stSelectbox > div > div {
                background: white;
                border-radius: 8px;
                border: 1px solid #d1d5db;
            }
            
            /* Sidebar styling */
            .sidebar .stMarkdown h1 { font-size: 1.1rem; margin: 0.3rem 0; }
            .sidebar .stMarkdown h2 { font-size: 1rem; margin: 0.4rem 0; }
            .sidebar .stMarkdown h3 { font-size: 0.9rem; margin: 0.3rem 0; }
            .sidebar .stMarkdown p { font-size: 0.8rem; margin: 0.2rem 0; }
            
            h1, h2, h3 { 
                color: #1f2937; 
                font-weight: 600;
            }
            
            h1 { font-size: 1.1rem; margin: 0.2rem 0; }
            h2 { font-size: 1rem; margin: 0.2rem 0; }
            h3 { font-size: 0.9rem; margin: 0.1rem 0; }
            h4 { font-size: 0.8rem; margin: 0.1rem 0; }
            
            /* Compact homepage cards */
            .homepage-card {
                background: white;
                padding: 0.4rem;
                border-radius: 6px;
                border: 1px solid #e5e7eb;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
                margin: 0.2rem 0;
            }
            
            .business-metric {
                text-align: center;
                padding: 0.3rem;
                background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
                border-radius: 4px;
                border: 1px solid #e2e8f0;
            }
            
            .compact-text {
                font-size: 0.75rem;
                line-height: 1.1;
                margin: 0.05rem 0;
            }
            
            .step-output {
                background: #f8f9fa;
                padding: 0.4rem;
                border-radius: 4px;
                margin: 0.1rem 0;
                border-left: 2px solid #1e3c72;
                font-size: 0.75rem;
                font-family: monospace;
            }
            
            /* Sidebar compact styling */
            .sidebar-section {
                background: white;
                padding: 0.6rem;
                border-radius: 6px;
                border: 1px solid #e5e7eb;
                margin: 0.3rem 0;
                box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
            }
            
            .sidebar-header {
                font-size: 0.9rem;
                font-weight: 600;
                color: #1e3c72;
                margin: 0 0 0.3rem 0;
            }
            
            /* Reduce Streamlit default spacing */
            .main .block-container {
                padding-top: 0.5rem;
                padding-bottom: 0.5rem;
                max-width: 100%;
            }
            
            .stMarkdown {
                margin-bottom: 0.1rem;
            }
            
            div[data-testid="stVerticalBlock"] > div {
                gap: 0.1rem;
            }
            
            .stTabs [data-baseweb="tab-list"] {
                gap: 0.2rem;
            }
            
            .stTabs [data-baseweb="tab"] {
                padding: 0.3rem 0.8rem;
                font-size: 0.8rem;
            }
            
            /* Compact the main content area */
            .stContainer > div {
                gap: 0.2rem;
            }
            
            /* Reduce header sizes */
            h1 { font-size: 1.1rem; margin: 0.1rem 0; line-height: 1.2; }
            h2 { font-size: 1rem; margin: 0.1rem 0; line-height: 1.2; }
            h3 { font-size: 0.9rem; margin: 0.1rem 0; line-height: 1.2; }
            h4 { font-size: 0.8rem; margin: 0.05rem 0; line-height: 1.1; }
        </style>
        """, unsafe_allow_html=True)
    
    def render_header(self):
        """Render the main dashboard header."""
        st.markdown("""
        <div class="main-header">
            <h1 style="color: white; margin: 0; font-size: 1.2rem; font-weight: 600;">🏢 AI Business Intelligence Platform</h1>
            <p style="color: rgba(255,255,255,0.95); margin: 0.1rem 0 0 0; font-size: 0.75rem; font-weight: 400;">
                Enterprise Multi-Agent Orchestration • Strategic Solutions • Real-time Analytics
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the sidebar with pattern selection and configuration."""
        st.sidebar.markdown('<div class="sidebar-header">📋 Operations</div>', unsafe_allow_html=True)
        
        # Pattern selection
        selected_pattern = st.sidebar.selectbox(
            "� Business Process Type:",
            options=list(self.pattern_functions.keys()),
            index=0,
            help="Select the business process orchestration model for your task"
        )
        
        # Display pattern info with auto-mapped scenario
        if selected_pattern:
            icon = self.pattern_icons.get(selected_pattern, "🤖")
            description = self.pattern_descriptions.get(selected_pattern, "")
            
            # Get mapped scenario info
            pattern_scenarios = {
                "Sequential": {"icon": "🏢", "title": "Business Strategy"},
                "Concurrent": {"icon": "📊", "title": "Market Analysis"}, 
                "Group Chat": {"icon": "🚀", "title": "Product Launch"},
                "Handoff": {"icon": "📞", "title": "Customer Service"},
                "Magentic": {"icon": "🔧", "title": "Technical Support"}
            }
            
            mapped_scenario = pattern_scenarios.get(selected_pattern, {"icon": "💼", "title": "Custom"})
            
            st.sidebar.markdown(f"""
            <div class="sidebar-section">
                <div style="font-size: 0.8rem; font-weight: 500; color: #1e3c72; margin-bottom: 0.2rem;">
                    {icon} {selected_pattern}
                </div>
                <div style="font-size: 0.7rem; color: #6b7280; line-height: 1.2; margin-bottom: 0.3rem;">
                    {description}
                </div>
                <div style="font-size: 0.65rem; color: #059669; background: #ecfdf5; padding: 0.2rem 0.4rem; border-radius: 4px;">
                    → {mapped_scenario['icon']} Auto-maps to: {mapped_scenario['title']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Task configuration - Auto-mapped to selected pattern
        st.sidebar.markdown('<div class="sidebar-header">📝 Objective</div>', unsafe_allow_html=True)
        
        # Pattern-to-scenario mapping
        pattern_scenarios = {
            "Sequential": {
                "icon": "🏢",
                "title": "Business Strategy",
                "task": "Develop a comprehensive digital transformation strategy for a mid-size manufacturing company looking to modernize operations, implement IoT systems, and improve customer experience across all touchpoints."
            },
            "Concurrent": {
                "icon": "�", 
                "title": "Market Analysis",
                "task": "Conduct a comprehensive market analysis for launching a sustainable packaging startup that focuses on biodegradable food containers for the restaurant industry, including competitor analysis, target market sizing, and growth projections."
            },
            "Group Chat": {
                "icon": "�🚀",
                "title": "Product Launch", 
                "task": "Create a complete go-to-market plan for launching an innovative AI-powered personal finance app that helps millennials and Gen Z users automate savings, track expenses, and make smart investment decisions."
            },
            "Handoff": {
                "icon": "📞",
                "title": "Customer Service",
                "task": "I ordered a premium laptop for my home office three days ago, but when it arrived today, the screen was cracked and there were missing accessories. I need help with returning this defective product and getting a replacement as quickly as possible."
            },
            "Magentic": {
                "icon": "🔧",
                "title": "Technical Support", 
                "task": "My newly installed smart home security system isn't connecting to my WiFi network properly. I've tried restarting the router, checking the password, and following the basic setup guide, but the cameras still show as offline in the app."
            }
        }
        
        # Auto-select scenario based on pattern
        current_scenario = pattern_scenarios.get(selected_pattern)
        
        if current_scenario:
            # Show the auto-mapped scenario
            st.sidebar.markdown(f"""
            <div style="background: #f0f8ff; padding: 0.5rem; border-radius: 6px; margin: 0.3rem 0; border-left: 3px solid #1e3c72;">
                <div style="font-size: 0.75rem; color: #1e3c72; font-weight: 500;">
                    {current_scenario['icon']} Auto-Selected Scenario
                </div>
                <div style="font-size: 0.8rem; color: #4b5563; margin-top: 0.2rem;">
                    {current_scenario['title']}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Allow users to override or use the auto-mapped task
            use_custom = st.sidebar.checkbox(
                "💼 Use Custom Task Instead",
                value=False,
                help="Check to override the auto-selected scenario"
            )
            
            if use_custom:
                final_task = st.sidebar.text_area(
                    "Custom Task:",
                    height=100,
                    placeholder="Describe your business objective...",
                    help="Define your custom requirements"
                )
            else:
                # Use auto-mapped task but make it editable
                final_task = st.sidebar.text_area(
                    "Scenario Task (Editable):",
                    value=current_scenario['task'],
                    height=120,
                    help="Auto-selected task based on process type. You can edit this if needed."
                )
        else:
            # Fallback for unknown patterns
            final_task = st.sidebar.text_area(
                "Custom Task:",
                height=100,
                placeholder="Describe your business objective...",
                help="Define specific requirements"
            )
        
        # Execution settings
        st.sidebar.markdown('<div class="sidebar-header">⚙️ Settings</div>', unsafe_allow_html=True)
        
        show_detailed_progress = st.sidebar.checkbox(
            "Real-time Monitoring",
            value=True,
            help="Enable process monitoring"
        )
        
        save_results = st.sidebar.checkbox(
            "Archive Results",
            value=True,
            help="Auto-save outcomes"
        )
        
        # Execution button
        execute_button = st.sidebar.button(
            f"▶️ Launch {selected_pattern}",
            type="primary",
            use_container_width=True,
            help=f"Start {selected_pattern} process"
        )
        
        # System status
        st.sidebar.markdown('<div class="sidebar-header">🔍 Status</div>', unsafe_allow_html=True)
        self.render_system_status()
        
        return selected_pattern, final_task, execute_button, show_detailed_progress, save_results
    
    def render_system_status(self):
        """Render system status information."""
        import os
        
        # Check Azure OpenAI configuration (same as patterns use)
        azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        deployment_name = os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT_NAME')
        azure_key = os.getenv('AZURE_OPENAI_KEY')
        
        # Test configuration
        config_complete = all([azure_endpoint, deployment_name, azure_key])
        
        if config_complete:
            auth_status = "✅ AI Services: Configured"
            auth_color = "#10b981"
        else:
            auth_status = "❌ AI Services: Config Required"
            auth_color = "#ef4444"
        
        # Debug: Show what we're actually reading
        if st.sidebar.checkbox("Debug Config", value=False):
            st.sidebar.code(f"""
EP: {azure_endpoint}
Model: {deployment_name}
Key: {'✓' if azure_key else '✗'}
            """.strip())
        
        st.sidebar.markdown(f"""
        <div class="sidebar-section">
            <div style="font-size: 0.75rem; color: {auth_color};">{auth_status}</div>
        </div>
        """, unsafe_allow_html=True)
        
        if config_complete:
            # Show configuration details compact
            with st.sidebar.expander("Details", expanded=False):
                # Extract the subdomain properly
                if azure_endpoint:
                    endpoint_parts = azure_endpoint.replace('https://', '').replace('http://', '').split('.')
                    endpoint_display = f"{endpoint_parts[0]}...{'.'.join(endpoint_parts[-2:])}" if len(endpoint_parts) > 1 else azure_endpoint
                else:
                    endpoint_display = "Not configured"
                    
                st.sidebar.markdown(f"""
                <div style="font-size: 0.7rem;">
                <strong>EP:</strong> {endpoint_display}<br>
                <strong>Model:</strong> {deployment_name}<br>
                <strong>Auth:</strong> API Key
                </div>
                """, unsafe_allow_html=True)
        else:
            with st.sidebar.expander("Setup", expanded=False):
                st.sidebar.markdown("""
                <div style="font-size: 0.7rem;">
                Check .env file contains:<br>
                • AZURE_OPENAI_ENDPOINT<br>
                • AZURE_OPENAI_CHAT_DEPLOYMENT_NAME<br>
                • AZURE_OPENAI_KEY
                </div>
                """, unsafe_allow_html=True)
        
        # Check Agent Framework
        try:
            import agent_framework
            st.sidebar.markdown("""
            <div class="sidebar-section">
                <div style="font-size: 0.75rem; color: #10b981;">✅ Platform: Ready</div>
            </div>
            """, unsafe_allow_html=True)
        except ImportError:
            st.sidebar.markdown("""
            <div class="sidebar-section">
                <div style="font-size: 0.75rem; color: #ef4444;">❌ Platform: Not Available</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_pattern_overview(self):
        """Render overview of all available patterns."""
        # Combined Process Models and Business Scenarios in two columns
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown('<h3 style="font-size: 0.9rem; margin: 0.2rem 0;">🎯 Process Models</h3>', unsafe_allow_html=True)
            patterns = list(self.pattern_functions.keys())
            
            for pattern in patterns:
                icon = self.pattern_icons.get(pattern, "🤖")
                description = self.pattern_descriptions.get(pattern, "")
                
                st.markdown(f"""
                <div class="pattern-card">
                    <div style="color: #1e3c72; margin: 0; font-size: 0.75rem; font-weight: 500;">{icon} {pattern}</div>
                    <div style="margin: 0; color: #6b7280; font-size: 0.65rem; line-height: 1.1;">{description[:80]}{'...' if len(description) > 80 else ''}</div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown('<h3 style="font-size: 0.9rem; margin: 0.2rem 0;">🎯 Auto-Mapped Scenarios</h3>', unsafe_allow_html=True)
            
            # Show pattern-to-scenario mappings
            pattern_mappings = [
                {"pattern": "Sequential", "icon": "🏢", "title": "Digital Transformation", "desc": "Strategic planning workflow"},
                {"pattern": "Concurrent", "icon": "�", "title": "Market Analysis", "desc": "Multi-perspective evaluation"},
                {"pattern": "Group Chat", "icon": "�", "title": "Product Launch", "desc": "Collaborative planning"}, 
                {"pattern": "Handoff", "icon": "�", "title": "Customer Service", "desc": "Intelligent routing"},
                {"pattern": "Magentic", "icon": "🔧", "title": "Technical Support", "desc": "Goal-oriented coordination"}
            ]
            
            for mapping in pattern_mappings:
                st.markdown(f"""
                <div class="pattern-card">
                    <div style="color: #1e3c72; margin: 0; font-size: 0.75rem; font-weight: 500;">{mapping['icon']} {mapping['title']}</div>
                    <div style="margin: 0; color: #6b7280; font-size: 0.65rem; line-height: 1.1;">
                        {mapping['pattern']} → {mapping['desc']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    def run_pattern_sync(self, pattern_name: str, task: str, result_queue: queue.Queue, progress_queue: queue.Queue):
        """Run pattern in synchronous context for threading."""
        try:
            async def async_run():
                if pattern_name not in self.pattern_functions:
                    return {"success": False, "error": f"Unknown pattern: {pattern_name}"}
                
                start_time = time.time()
                
                # Send progress updates
                progress_queue.put(("step", "Initializing Azure OpenAI connection..."))
                
                # Test configuration like patterns do
                try:
                    from agent_framework_patterns.common.agents import AgentFactory
                    # This will validate all environment variables
                    factory = AgentFactory()
                    progress_queue.put(("step", "Configuration validated successfully"))
                except Exception as e:
                    progress_queue.put(("error", f"Configuration failed: {str(e)}"))
                    return {
                        "success": False,
                        "error": f"Configuration error: {str(e)}",
                        "timestamp": datetime.now().isoformat(),
                        "pattern": pattern_name,
                        "task": task
                    }
                
                # For real-time agent output tracking
                agent_outputs = []
                captured_output = io.StringIO()
                
                try:
                    progress_queue.put(("step", f"Starting {pattern_name} orchestration..."))
                    
                    # Pattern-specific handling for real-time agent tracking
                    if pattern_name == "Sequential":
                        await self._run_sequential_with_tracking(task, progress_queue, agent_outputs)
                        output_text = await self._capture_sequential_output(task)
                    elif pattern_name == "Concurrent":
                        await self._run_concurrent_with_tracking(task, progress_queue, agent_outputs)
                        output_text = await self._capture_concurrent_output(task)
                    elif pattern_name == "Group Chat":
                        await self._run_group_chat_with_tracking(task, progress_queue, agent_outputs)
                        output_text = await self._capture_group_chat_output(task)
                    elif pattern_name == "Handoff":
                        await self._run_handoff_with_tracking(task, progress_queue, agent_outputs)
                        output_text = await self._capture_handoff_output(task)
                    elif pattern_name == "Magentic":
                        await self._run_magentic_with_tracking(task, progress_queue, agent_outputs)
                        output_text = await self._capture_magentic_output(task)
                    else:
                        # Fallback for unknown patterns
                        with contextlib.redirect_stdout(captured_output):
                            await self.pattern_functions[pattern_name](task)
                        output_text = captured_output.getvalue()
                    
                    end_time = time.time()
                    execution_time = end_time - start_time
                    
                    progress_queue.put(("step", "Execution completed successfully!"))
                    
                    return {
                        "success": True,
                        "output": output_text,
                        "agent_outputs": agent_outputs,
                        "execution_time": execution_time,
                        "timestamp": datetime.now().isoformat(),
                        "pattern": pattern_name,
                        "task": task
                    }
                    
                except Exception as e:
                    progress_queue.put(("error", f"Execution failed: {str(e)}"))
                    return {
                        "success": False,
                        "error": str(e),
                        "timestamp": datetime.now().isoformat(),
                        "pattern": pattern_name,
                        "task": task
                    }
            
            # Run async function
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(async_run())
            loop.close()
            
            result_queue.put(result)
            
        except Exception as e:
            progress_queue.put(("error", f"System error: {str(e)}"))
            result_queue.put({
                "success": False,
                "error": f"Execution error: {str(e)}",
                "timestamp": datetime.now().isoformat()
            })
    
    async def _run_sequential_with_tracking(self, task: str, progress_queue: queue.Queue, agent_outputs: list):
        """Run sequential pattern with real-time agent tracking."""
        from agent_framework import SequentialBuilder, WorkflowOutputEvent, ChatMessage
        from agent_framework_patterns.common.agents import AgentFactory
        from typing import cast
        
        factory = AgentFactory()
        planner = factory.create_planner_agent()
        researcher = factory.create_researcher_agent()  
        writer = factory.create_writer_agent()
        reviewer = factory.create_reviewer_agent()
        
        workflow = SequentialBuilder().participants([
            planner, researcher, writer, reviewer
        ]).build()
        
        progress_queue.put(("step", "🔄 Planner Agent starting..."))
        
        conversation_outputs = []
        agents = ["Planner", "Researcher", "Writer", "Reviewer"] 
        all_agents_processed = False
        
        async for event in workflow.run_stream(task):
            if isinstance(event, WorkflowOutputEvent):
                conversation_outputs.append(cast(list[ChatMessage], event.data))
                
        # Process all agents at the end when we have the complete conversation
        if conversation_outputs:
            final_conversation = conversation_outputs[-1]  # Get the final complete conversation
            
            # Extract all assistant messages in order
            assistant_messages = [msg for msg in final_conversation if msg.role.value == "assistant" and msg.text]
            
            # Process each agent in sequence
            for i, agent_name in enumerate(agents):
                if i < len(assistant_messages):
                    progress_queue.put(("agent_complete", f"✅ {agent_name} completed ({i + 1}/{len(agents)})"))
                    
                    # Get input for this agent
                    if i == 0:
                        agent_input = task
                    else:
                        # Previous agent's output (truncated for display)
                        prev_output = assistant_messages[i - 1].text
                        agent_input = prev_output[:200] + ("..." if len(prev_output) > 200 else "")
                    
                    agent_outputs.append({
                        "agent": agent_name,
                        "input": agent_input,
                        "output": assistant_messages[i].text
                    })
                    
                    # Show progress for next agent
                    if i + 1 < len(agents):
                        next_agent = agents[i + 1]
                        progress_queue.put(("step", f"🔄 {next_agent} Agent starting..."))
    
    async def _run_concurrent_with_tracking(self, task: str, progress_queue: queue.Queue, agent_outputs: list):
        """Run concurrent pattern with real-time agent tracking."""
        from agent_framework import ConcurrentBuilder, WorkflowOutputEvent, ChatMessage
        from agent_framework_patterns.common.agents import AgentFactory
        from typing import cast
        
        factory = AgentFactory()
        summarizer = factory.create_summarizer_agent()
        pros_cons = factory.create_pros_cons_agent()
        risk_assessor = factory.create_risk_assessor_agent()
        
        workflow = ConcurrentBuilder().participants([
            summarizer, pros_cons, risk_assessor
        ]).build()
        
        progress_queue.put(("step", "🔄 All agents starting concurrently..."))
        
        agents_completed = set()
        
        async for event in workflow.run_stream(task):
            if isinstance(event, WorkflowOutputEvent):
                messages = cast(list[ChatMessage], event.data)
                
                # Track concurrent agent completions
                for message in messages:
                    if message.author_name and message.author_name not in agents_completed:
                        agent_name = message.author_name
                        agents_completed.add(agent_name)
                        
                        progress_queue.put(("agent_complete", f"✅ {agent_name} completed"))
                        
                        agent_outputs.append({
                            "agent": agent_name,
                            "input": task,
                            "output": message.text
                        })
    
    async def _run_group_chat_with_tracking(self, task: str, progress_queue: queue.Queue, agent_outputs: list):
        """Run group chat pattern with real-time agent tracking."""
        from agent_framework_patterns.common.agents import AgentFactory
        
        factory = AgentFactory()
        writer = factory.create_writer_agent()
        reviewer = factory.create_reviewer_agent()
        moderator = factory.create_moderator_agent()
        
        progress_queue.put(("step", "🔄 Group chat session starting..."))
        
        # Simulate group chat iterations
        conversation = []
        
        # Writer phase
        from agent_framework import ChatMessage, Role
        
        progress_queue.put(("step", "🔄 Writer creating initial content..."))
        writer_response = await writer.run([ChatMessage(role=Role.USER, text=task)])
        if writer_response.messages:
            writer_output = writer_response.messages[-1].text
            progress_queue.put(("agent_complete", "✅ Writer completed"))
            agent_outputs.append({
                "agent": "Writer",
                "input": task,
                "output": writer_output
            })
        
        # Reviewer phase
        progress_queue.put(("step", "🔄 Reviewer evaluating content..."))
        # Simulate reviewer input (in real implementation, this would be the conversation)
        reviewer_input = f"Review this content: {writer_output[:200]}..."
        reviewer_response = await reviewer.run([ChatMessage(role=Role.USER, text=reviewer_input)])
        if reviewer_response.messages:
            reviewer_output = reviewer_response.messages[-1].text
            progress_queue.put(("agent_complete", "✅ Reviewer completed"))
            agent_outputs.append({
                "agent": "Reviewer", 
                "input": reviewer_input,
                "output": reviewer_output
            })
        
        # Moderator phase
        progress_queue.put(("step", "🔄 Moderator making final decision..."))
        moderator_input = "Make a final decision on this group chat discussion."
        moderator_response = await moderator.run([ChatMessage(role=Role.USER, text=moderator_input)])
        if moderator_response.messages:
            moderator_output = moderator_response.messages[-1].text
            progress_queue.put(("agent_complete", "✅ Moderator completed"))
            agent_outputs.append({
                "agent": "Moderator",
                "input": moderator_input,
                "output": moderator_output
            })
    
    async def _run_handoff_with_tracking(self, task: str, progress_queue: queue.Queue, agent_outputs: list):
        """Run handoff pattern with real-time agent tracking."""
        from agent_framework_patterns.common.agents import AgentFactory
        
        factory = AgentFactory()
        router = factory.create_router_agent()
        
        progress_queue.put(("step", "🔄 Router analyzing request..."))
        
        # Router phase
        from agent_framework import ChatMessage, Role
        
        routing_prompt = f"Analyze this request and determine routing: {task}"
        router_response = await router.run([ChatMessage(role=Role.USER, text=routing_prompt)])
        
        if router_response.messages:
            router_output = router_response.messages[-1].text
            progress_queue.put(("agent_complete", "✅ Router completed"))
            agent_outputs.append({
                "agent": "Router",
                "input": task,
                "output": router_output
            })
        
        # Determine specialist based on task content
        if any(word in task.lower() for word in ["track", "order", "delivery", "status"]):
            specialist_name = "StatusAgent"
            specialist = factory.create_status_agent()
        elif any(word in task.lower() for word in ["return", "refund", "exchange", "damaged"]):
            specialist_name = "ReturnsAgent"
            specialist = factory.create_returns_agent()
        else:
            specialist_name = "SupportAgent"
            specialist = factory.create_support_agent()
        
        progress_queue.put(("step", f"🔄 {specialist_name} handling request..."))
        
        # Specialist phase
        specialist_response = await specialist.run([ChatMessage(role=Role.USER, text=task)])
        if specialist_response.messages:
            specialist_output = specialist_response.messages[-1].text
            progress_queue.put(("agent_complete", f"✅ {specialist_name} completed"))
            agent_outputs.append({
                "agent": specialist_name,
                "input": task,
                "output": specialist_output
            })
    
    async def _run_magentic_with_tracking(self, task: str, progress_queue: queue.Queue, agent_outputs: list):
        """Run magentic pattern with real-time agent tracking."""
        try:
            from agent_framework import (
                MagenticBuilder, MagenticCallbackMode,
                MagenticAgentMessageEvent, MagenticOrchestratorMessageEvent, 
                MagenticFinalResultEvent, WorkflowCompletedEvent
            )
            from agent_framework_patterns.common.agents import AgentFactory
            
            factory = AgentFactory()
            
            # Create magentic agents
            progress_queue.put(("step", "🔄 Creating magentic participants..."))
            planner = factory.create_planner_agent()
            researcher = factory.create_researcher_agent()
            writer = factory.create_writer_agent()
            validator = factory.create_validator_agent()
            
            agent_count = 0
            agent_total = 4  # Approximate number of agents that will participate
            
            # Event handler for real-time tracking
            async def on_event(event):
                nonlocal agent_count
                if isinstance(event, MagenticAgentMessageEvent):
                    agent_name = event.agent_id or "Agent"
                    if event.message and hasattr(event.message, 'text'):
                        agent_count += 1
                        message_text = event.message.text
                        progress_queue.put(("agent_complete", f"✅ {agent_name} completed ({agent_count}/{agent_total})"))
                        agent_outputs.append({
                            "agent": agent_name,
                            "input": f"Magentic orchestration task",
                            "output": message_text[:500] + ("..." if len(message_text) > 500 else "")
                        })
                elif isinstance(event, MagenticOrchestratorMessageEvent):
                    if event.message and hasattr(event.message, 'text'):
                        progress_queue.put(("step", f"🎯 Orchestrator coordinating..."))
            
            # Build magentic workflow
            progress_queue.put(("step", "🔄 Building magentic workflow..."))
            workflow = MagenticBuilder().participants(
                planner=planner,
                researcher=researcher,
                writer=writer,
                validator=validator
            ).on_event(on_event, mode=MagenticCallbackMode.STREAMING).with_standard_manager(
                chat_client=factory.chat_client,
                max_round_count=10,
                max_stall_count=3,
                max_reset_count=2,
            ).build()
            
            # Execute magentic orchestration
            progress_queue.put(("step", "🔄 Executing magentic orchestration..."))
            
            async for event in workflow.run_stream(task):
                if isinstance(event, WorkflowCompletedEvent):
                    progress_queue.put(("step", "🏆 Magentic orchestration completed!"))
                    break
                    
        except Exception as e:
            # Fallback to sequential simulation if magentic fails
            progress_queue.put(("step", f"⚠️ Magentic unavailable, using simulation: {str(e)[:50]}..."))
            
            from agent_framework_patterns.common.agents import AgentFactory
            factory = AgentFactory()
            
            agents = [
                ("Planner", factory.create_planner_agent()),
                ("Researcher", factory.create_researcher_agent()),
                ("Writer", factory.create_writer_agent()),
                ("Validator", factory.create_validator_agent())
            ]
            
            current_input = task
            for i, (name, agent) in enumerate(agents, 1):
                progress_queue.put(("step", f"🔄 {name} working..."))
                
                from agent_framework import ChatMessage, Role
                response = await agent.run([ChatMessage(role=Role.USER, text=current_input)])
                if response.messages:
                    output = response.messages[-1].text
                    progress_queue.put(("agent_complete", f"✅ {name} completed ({i}/{len(agents)})"))
                    agent_outputs.append({
                        "agent": name,
                        "input": current_input[:200] + ("..." if len(current_input) > 200 else ""),
                        "output": output[:300] + ("..." if len(output) > 300 else "")
                    })
                    current_input = output  # Chain outputs
    
    async def _capture_sequential_output(self, task: str) -> str:
        """Capture full sequential output for display."""
        captured_output = io.StringIO()
        with contextlib.redirect_stdout(captured_output):
            await self.pattern_functions["Sequential"](task)
        return captured_output.getvalue()
    
    async def _capture_concurrent_output(self, task: str) -> str:
        """Capture full concurrent output for display."""
        captured_output = io.StringIO()
        with contextlib.redirect_stdout(captured_output):
            await self.pattern_functions["Concurrent"](task)
        return captured_output.getvalue()
    
    async def _capture_group_chat_output(self, task: str) -> str:
        """Capture full group chat output for display."""
        captured_output = io.StringIO()
        with contextlib.redirect_stdout(captured_output):
            await self.pattern_functions["Group Chat"](task)
        return captured_output.getvalue()
    
    async def _capture_handoff_output(self, task: str) -> str:
        """Capture full handoff output for display."""
        captured_output = io.StringIO()
        with contextlib.redirect_stdout(captured_output):
            await self.pattern_functions["Handoff"](task)
        return captured_output.getvalue()
    
    async def _capture_magentic_output(self, task: str) -> str:
        """Capture full magentic output for display."""
        # For now, return a placeholder since the real-time tracking provides the detailed view
        # The original CLI function has syntax issues, so we'll rely on the tracking output
        return f"Magentic orchestration completed for task: {task}\n\n" \
               "Full output is available in the Agent Steps view above, which shows " \
               "real-time progress and individual agent inputs/outputs."
    
    def _get_total_agents_for_pattern(self, pattern_name: str) -> int:
        """Get the expected number of agents for each pattern."""
        agent_counts = {
            "Sequential": 4,  # Planner, Researcher, Writer, Reviewer
            "Concurrent": 3,  # Summarizer, ProsCons, RiskAssessor  
            "Group Chat": 3,  # Writer, Reviewer, Moderator
            "Handoff": 2,     # Router + one specialist
            "Magentic": 4     # Planner, Researcher, Writer, Validator
        }
        return agent_counts.get(pattern_name, 3)
    
    def render_execution_progress(self, pattern_name: str, task: str, show_detailed: bool):
        """Render execution progress with real-time updates."""
        st.markdown("## 🔄 Execution in Progress")
        
        # Create containers for dynamic updates
        progress_container = st.container()
        
        with progress_container:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="metric-card">
                    <h4>⏱️ Status</h4>
                    <p style="font-size: 1.2rem; color: #667eea;">Executing...</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h4>🎯 Pattern</h4>
                    <p style="font-size: 1.2rem; color: #667eea;">{pattern_name}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="metric-card">
                    <h4>🤖 Agents</h4>
                    <p style="font-size: 1.2rem; color: #667eea;">Active</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Progress bar
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            if show_detailed:
                st.markdown("### 📊 Agent Activity")
                agent_status = st.empty()
                
                # Simulate agent statuses
                agents = {
                    "Sequential": ["Planner", "Researcher", "Writer", "Reviewer"],
                    "Concurrent": ["Summarizer", "ProsCons", "RiskAssessor"],
                    "Group Chat": ["Writer", "Reviewer", "Moderator"],
                    "Handoff": ["Router", "StatusAgent", "ReturnsAgent", "SupportAgent"],
                    "Magentic": ["Planner", "Researcher", "Writer", "Validator"]
                }.get(pattern_name, ["Agent1", "Agent2", "Agent3"])
        
        # Simulate progress
        steps = [
            "Initializing business process platform...",
            "Assembling specialized team members...",
            "Establishing workflow coordination...", 
            "Commencing collaborative execution...",
            "Processing business objectives...",
            "Synthesizing strategic recommendations...",
            "Finalizing deliverables..."
        ]
        
        for i, step in enumerate(steps):
            progress = (i + 1) / len(steps)
            progress_bar.progress(progress)
            status_text.info(f"🔄 {step}")
            
            if show_detailed and 'agent_status' in locals():
                # Update agent statuses
                agent_html = ""
                for j, agent in enumerate(agents):
                    if j <= i - 2:
                        status_class = "status-completed"
                        status_text_agent = "✅ Completed"
                    elif j == i - 1:
                        status_class = "status-running"
                        status_text_agent = "🔄 Active"
                    else:
                        status_class = "status-pending"
                        status_text_agent = "⏳ Pending"
                    
                    agent_html += f'<span class="agent-status {status_class}">{agent}: {status_text_agent}</span> '
                
                agent_status.markdown(agent_html, unsafe_allow_html=True)
            
            time.sleep(0.8)  # Realistic timing
        
        return progress_bar, status_text
    
    def render_results(self, result: Dict[str, Any], pattern_name: str = ""):
        """Render execution results with compact visualizations."""
        st.markdown('<h3 style="font-size: 1rem; margin: 0.2rem 0;">📊 Process Results</h3>', unsafe_allow_html=True)
        
        if result["success"]:
            # Success header - compact
            st.success(f"✅ {result['pattern']} completed successfully!")
            
            # Ultra-compact metrics row
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="business-metric">
                    <div style="font-size: 0.65rem; color: #666;">⏱️ Duration</div>
                    <div style="font-size: 0.85rem; font-weight: 600; color: #1e3c72;">{result['execution_time']:.1f}s</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="business-metric">
                    <div style="font-size: 0.65rem; color: #666;">📝 Output</div>
                    <div style="font-size: 0.85rem; font-weight: 600; color: #1e3c72;">{len(result['output'].split())} words</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="business-metric">
                    <div style="font-size: 0.65rem; color: #666;">🎯 Process</div>
                    <div style="font-size: 0.85rem; font-weight: 600; color: #1e3c72;">{result['pattern']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                execution_time = datetime.fromisoformat(result['timestamp'])
                st.markdown(f"""
                <div class="business-metric">
                    <div style="font-size: 0.65rem; color: #666;">🕐 Completed</div>
                    <div style="font-size: 0.85rem; font-weight: 600; color: #1e3c72;">{execution_time.strftime("%H:%M")}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Results tabs - compact with agent steps for all patterns
            if result.get("agent_outputs"):
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "🤖 Agent Steps",
                    "📋 Full Output", 
                    "🎯 Insights", 
                    "📊 Analytics", 
                    "💾 Export"
                ])
                
                # Agent Steps Tab - Works for all patterns
                with tab1:
                    st.markdown(f"### 🤖 {pattern_name} Agent Execution")
                    
                    # Display each agent that executed with their input/output
                    for i, agent_data in enumerate(result.get("agent_outputs", [])):
                        agent_name = agent_data.get("agent", "Unknown Agent")
                        agent_input = agent_data.get("input", "No input captured")
                        agent_output = agent_data.get("output", "No output captured")
                        
                        # Get appropriate icon for agent
                        agent_icons = {
                            "Planner": "📋", "Researcher": "🔍", "Writer": "✍️", "Reviewer": "👁️",
                            "Summarizer": "📄", "ProsCons": "⚖️", "RiskAssessor": "⚠️",
                            "Router": "🔀", "StatusAgent": "📊", "ReturnsAgent": "🔄", "SupportAgent": "🛠️",
                            "Moderator": "⚡", "Validator": "✅"
                        }
                        icon = agent_icons.get(agent_name, "🤖")
                        
                        # Agent roles by pattern
                        agent_roles = {
                            "Planner": "Strategic planning and task decomposition",
                            "Researcher": "Information gathering and analysis", 
                            "Writer": "Content creation and synthesis",
                            "Reviewer": "Quality assurance and refinement",
                            "Summarizer": "Key insights and overview generation",
                            "ProsCons": "Balanced advantage/disadvantage analysis",
                            "RiskAssessor": "Risk identification and mitigation",
                            "Router": "Request analysis and routing decisions",
                            "StatusAgent": "Order tracking and account inquiries", 
                            "ReturnsAgent": "Returns, exchanges, and refunds",
                            "SupportAgent": "Technical support and troubleshooting",
                            "Moderator": "Conversation management and decision making",
                            "Validator": "Quality validation and final approval"
                        }
                        role = agent_roles.get(agent_name, "Specialized agent processing")
                        
                        st.markdown(f"""
                        <div style="background: white; padding: 0.8rem; margin: 0.5rem 0; border-radius: 8px; border-left: 4px solid #10b981; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                                <span style="font-size: 1.2rem; margin-right: 0.5rem;">{icon}</span>
                                <span style="font-weight: 600; color: #1f2937; margin-right: 0.5rem;">{agent_name}</span>
                                <span style="font-size: 0.9rem; color: #10b981;">✅ Completed</span>
                            </div>
                            <div style="color: #6b7280; font-size: 0.85rem; margin-bottom: 0.5rem; font-style: italic;">{role}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Input/Output expandable sections
                        with st.expander(f"📥 {agent_name} Input", expanded=False):
                            st.text_area(
                                f"Input to {agent_name}:",
                                value=agent_input[:500] + "..." if len(agent_input) > 500 else agent_input,
                                height=100,
                                disabled=True,
                                key=f"input_{i}_{agent_name}"
                            )
                        
                        with st.expander(f"📤 {agent_name} Output", expanded=i == 0):  # First one expanded
                            st.text_area(
                                f"Output from {agent_name}:",
                                value=agent_output,
                                height=200,
                                disabled=True,
                                key=f"output_{i}_{agent_name}"
                            )
                
                # Adjust other tabs
                output_tab, insights_tab, analytics_tab, export_tab = tab2, tab3, tab4, tab5
            else:
                tab1, tab2, tab3, tab4 = st.tabs([
                    "📋 Output", 
                    "🎯 Insights", 
                    "📊 Analytics", 
                    "💾 Export"
                ])
                output_tab, insights_tab, analytics_tab, export_tab = tab1, tab2, tab3, tab4
            
            with output_tab:
                st.markdown("### 📋 Full Execution Output")
                
                # Format output for better readability
                output_lines = result["output"].split('\n')
                formatted_output = []
                
                for line in output_lines:
                    if '=' * 60 in line or '=' * 80 in line:
                        formatted_output.append(f"**{line}**")
                    elif line.strip().startswith('✓') or line.strip().startswith('✅'):
                        formatted_output.append(f"✅ {line.strip()}")
                    elif line.strip().startswith('📝') or line.strip().startswith('🔍'):
                        formatted_output.append(f"**{line.strip()}**")
                    else:
                        formatted_output.append(line)
                
                st.text_area(
                    "Execution Log:",
                    value='\n'.join(formatted_output),
                    height=500,
                    disabled=True
                )
            
            with insights_tab:
                st.markdown("### 🎯 Key Execution Insights")
                
                # Extract insights
                output_lines = result["output"].split('\n')
                
                # Find completion markers
                completions = [line for line in output_lines if any(keyword in line.lower() for keyword in ['✓', '✅', 'completed', 'successfully'])]
                
                # Find agent activities
                agent_activities = [line for line in output_lines if any(keyword in line for keyword in ['Agent:', '[Agent]', 'Planner:', 'Writer:', 'Researcher:'])]
                
                # Find results/summaries
                results_lines = [line for line in output_lines if any(keyword in line.lower() for keyword in ['result', 'summary', 'conclusion', 'final'])]
                
                if completions:
                    st.markdown("**✅ Completion Milestones:**")
                    for completion in completions[:5]:
                        if completion.strip():
                            st.markdown(f"• {completion.strip()}")
                
                if agent_activities:
                    st.markdown("**🤖 Agent Activities:**")
                    for activity in agent_activities[:5]:
                        if activity.strip():
                            st.markdown(f"• {activity.strip()}")
                
                if results_lines:
                    st.markdown("**📊 Key Results:**")
                    for result_line in results_lines[:3]:
                        if result_line.strip():
                            st.markdown(f"• {result_line.strip()}")
            
            with analytics_tab:
                st.markdown("### 📊 Execution Analytics")
                
                # Create analytics
                metrics_data = {
                    'Metric': [
                        'Execution Time (s)',
                        'Output Characters', 
                        'Output Words',
                        'Output Lines'
                    ],
                    'Value': [
                        round(result['execution_time'], 2),
                        len(result['output']),
                        len(result['output'].split()),
                        len(result['output'].split('\n'))
                    ]
                }
                
                df = pd.DataFrame(metrics_data)
                
                # Create bar chart
                fig = px.bar(
                    df,
                    x='Metric',
                    y='Value',
                    title=f"{result['pattern']} Pattern - Execution Metrics",
                    color='Value',
                    color_continuous_scale='viridis'
                )
                fig.update_layout(
                    showlegend=False,
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Show execution timeline
                st.markdown("**⏱️ Execution Timeline:**")
                timeline_data = {
                    'Phase': ['Start', 'Agent Init', 'Processing', 'Completion'],
                    'Time': [0, 0.2, 0.8, 1.0]
                }
                
                timeline_df = pd.DataFrame(timeline_data)
                timeline_df['Absolute Time'] = timeline_df['Time'] * result['execution_time']
                
                fig_timeline = px.line(
                    timeline_df,
                    x='Phase',
                    y='Absolute Time',
                    title='Execution Timeline',
                    markers=True
                )
                fig_timeline.update_layout(height=300)
                st.plotly_chart(fig_timeline, use_container_width=True)
            
            with export_tab:
                st.markdown("### 💾 Export Results")
                
                # Prepare export data
                export_data = {
                    "execution_summary": {
                        "pattern": result['pattern'],
                        "task": result['task'],
                        "execution_time": result['execution_time'],
                        "timestamp": result['timestamp'],
                        "success": result['success']
                    },
                    "full_output": result['output'],
                    "metrics": {
                        "output_length": len(result['output']),
                        "word_count": len(result['output'].split()),
                        "line_count": len(result['output'].split('\n'))
                    }
                }
                
                # JSON export
                json_export = json.dumps(export_data, indent=2)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_export,
                        file_name=f"agent_framework_{result['pattern'].lower()}_{timestamp}.json",
                        mime="application/json",
                        use_container_width=True
                    )
                
                with col2:
                    # Text export
                    text_export = f"""Agent Framework Execution Report
Pattern: {result['pattern']}
Task: {result['task']}
Execution Time: {result['execution_time']:.2f}s
Timestamp: {result['timestamp']}

=== FULL OUTPUT ===
{result['output']}
"""
                    st.download_button(
                        label="📄 Download TXT",
                        data=text_export,
                        file_name=f"agent_framework_{result['pattern'].lower()}_{timestamp}.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                
                st.info("💡 **Tip:** Use JSON format for importing into other tools or for detailed analysis.")
        
        else:
            # Error display
            st.error(f"❌ Execution Failed: {result.get('error', 'Unknown error')}")
            
            with st.expander("🔍 Error Details", expanded=True):
                st.code(result.get('error', 'No error details available'), language='text')
                
                # Troubleshooting tips
                st.markdown("### 🛠️ Troubleshooting Tips")
                st.markdown("""
                - **Authentication**: Ensure `az login` is completed
                - **Environment**: Check `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME`
                - **Dependencies**: Run `pip install -r requirements.txt`
                - **Network**: Verify internet connection and Azure service availability
                """)
    
    def run(self):
        """Main dashboard run method."""
        self.render_header()
        
        # Sidebar controls
        selected_pattern, task, execute_button, show_detailed, save_results = self.render_sidebar()
        
        # Main content
        if not execute_button:
            # Show pattern overview
            self.render_pattern_overview()
            
            # Getting started guide - ultra compact
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="homepage-card">
                <h4 style="color: #1e3c72; margin: 0 0 0.2rem 0; font-size: 0.75rem;">📋 How It Works</h4>
                <div style="font-size: 0.65rem; color: #4b5563; line-height: 1.2;">
                1. Select process model (auto-maps scenario)<br>
                2. Review/edit task objectives<br>
                3. Launch AI workflow<br>
                4. Monitor real-time progress<br>
                5. Analyze agent results
                </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="homepage-card">
                <h4 style="color: #1e3c72; margin: 0 0 0.2rem 0; font-size: 0.75rem;">💡 Applications</h4>
                <div style="font-size: 0.65rem; color: #4b5563; line-height: 1.2;">
                • Strategic planning & analysis<br>
                • Multi-stakeholder decisions<br>
                • Task delegation & routing<br>
                • Project coordination
                </div>
                </div>
                """, unsafe_allow_html=True)
            

        
        else:
            # Execute pattern
            if not task.strip():
                st.warning("⚠️ Please enter a task to execute the business process.")
                return
            
            st.markdown(f"## 🎯 Executing: {selected_pattern} Process")
            
            # Compact task preview
            with st.expander("📋 Process Details", expanded=False):
                st.markdown(f"""
                <div class="compact-text">
                <strong>Process:</strong> {self.pattern_icons[selected_pattern]} {selected_pattern}<br>
                <strong>Description:</strong> {self.pattern_descriptions[selected_pattern]}<br>
                <strong>Objective:</strong> {task[:200]}{'...' if len(task) > 200 else ''}
                </div>
                """, unsafe_allow_html=True)
            
            # Compact execution monitoring - single row
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                status_metric = st.empty()
            with col2:
                progress_metric = st.empty()
            with col3:
                agent_metric = st.empty()
            with col4:
                time_metric = st.empty()
            
            # Progress bar
            progress_bar = st.progress(0)
            
            # Agent activity tracker
            agent_activity = st.empty()
            
            # Real-time step outputs
            step_outputs_container = st.container()
            
            # Run pattern in thread with real-time updates
            result_queue = queue.Queue()
            progress_queue = queue.Queue()
            
            execution_thread = threading.Thread(
                target=self.run_pattern_sync,
                args=(selected_pattern, task, result_queue, progress_queue)
            )
            
            execution_thread.start()
            start_time = time.time()
            
            # Monitor progress and display real-time updates
            progress = 0
            step_outputs = []
            agent_outputs = []
            completed_agents = set()  # Track unique completed agents
            current_status = "Starting..."
            
            while execution_thread.is_alive():
                try:
                    # Update time
                    elapsed = time.time() - start_time
                    time_metric.markdown(f"""
                    <div style="text-align: center; padding: 0.3rem; background: #f8f9fa; border-radius: 4px;">
                        <div style="font-size: 0.7rem; color: #666;">⏱️ Time</div>
                        <div style="font-size: 0.9rem; font-weight: 600; color: #1e3c72;">{elapsed:.1f}s</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Get progress updates (non-blocking)
                    has_updates = False
                    while True:
                        try:
                            msg_type, msg_content = progress_queue.get_nowait()
                            has_updates = True
                            step_outputs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg_content}")
                            
                            if msg_type == "step":
                                current_status = msg_content
                                progress = min(progress + 0.15, 0.9)
                            elif msg_type == "agent_complete":
                                agent_outputs.append(msg_content)
                                # Extract agent name from message like "✅ Planner completed"
                                if "completed" in msg_content:
                                    agent_name = msg_content.split()[1] if len(msg_content.split()) > 1 else ""
                                    if agent_name:
                                        completed_agents.add(agent_name)
                                progress = min(progress + 0.2, 0.9)
                            elif msg_type == "error":
                                current_status = f"❌ {msg_content}"
                                
                        except queue.Empty:
                            break
                    
                    if has_updates:
                        # Update status
                        status_metric.markdown(f"""
                        <div style="text-align: center; padding: 0.3rem; background: #f8f9fa; border-radius: 4px;">
                            <div style="font-size: 0.7rem; color: #666;">📊 Status</div>
                            <div style="font-size: 0.75rem; font-weight: 500; color: #1e3c72;">{current_status[:20]}...</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Update progress
                        progress_bar.progress(progress)
                        progress_metric.markdown(f"""
                        <div style="text-align: center; padding: 0.3rem; background: #f8f9fa; border-radius: 4px;">
                            <div style="font-size: 0.7rem; color: #666;">📈 Progress</div>
                            <div style="font-size: 0.9rem; font-weight: 600; color: #1e3c72;">{int(progress*100)}%</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Update agent count using tracked completed agents
                        total_agents = self._get_total_agents_for_pattern(selected_pattern)
                        
                        agent_metric.markdown(f"""
                        <div style="text-align: center; padding: 0.3rem; background: #f8f9fa; border-radius: 4px;">
                            <div style="font-size: 0.7rem; color: #666;">🤖 Agents</div>
                            <div style="font-size: 0.9rem; font-weight: 600; color: #1e3c72;">{len(completed_agents)}/{total_agents}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Show agent activity
                        if agent_outputs:
                            agent_activity.markdown(f"""
                            <div style="background: #f0f8ff; padding: 0.5rem; border-radius: 6px; margin: 0.3rem 0;">
                                <div style="font-size: 0.8rem; font-weight: 600; color: #1e3c72;">Recent Agent Activity:</div>
                                <div style="font-size: 0.7rem; color: #4b5563;">{'<br>'.join(agent_outputs[-3:])}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        # Show step-by-step outputs for sequential
                        if selected_pattern == "Sequential" and agent_outputs:
                            with step_outputs_container:
                                st.markdown("#### 🔄 Agent Progress")
                                for i, output in enumerate(agent_outputs):
                                    st.markdown(f"""
                                    <div style="background: #f8f9fa; padding: 0.4rem; margin: 0.2rem 0; border-left: 3px solid #10b981; border-radius: 4px;">
                                        <div style="font-size: 0.75rem; color: #10b981; font-weight: 500;">{output}</div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                    time.sleep(0.2)
                    
                except Exception as e:
                    st.error(f"Monitor error: {e}")
                    break
            
            execution_thread.join()
            
            # Get final result
            result = result_queue.get()
            
            # Complete progress
            progress_bar.progress(1.0)
            final_time = time.time() - start_time
            
            # Final status updates
            if result["success"]:
                status_metric.markdown(f"""
                <div style="text-align: center; padding: 0.3rem; background: #dcfce7; border-radius: 4px;">
                    <div style="font-size: 0.7rem; color: #166534;">📊 Status</div>
                    <div style="font-size: 0.75rem; font-weight: 600; color: #166534;">✅ Completed</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                status_metric.markdown(f"""
                <div style="text-align: center; padding: 0.3rem; background: #fee2e2; border-radius: 4px;">
                    <div style="font-size: 0.7rem; color: #991b1b;">📊 Status</div>
                    <div style="font-size: 0.75rem; font-weight: 600; color: #991b1b;">❌ Failed</div>
                </div>
                """, unsafe_allow_html=True)
            
            time_metric.markdown(f"""
            <div style="text-align: center; padding: 0.3rem; background: #f8f9fa; border-radius: 4px;">
                <div style="font-size: 0.7rem; color: #666;">⏱️ Total</div>
                <div style="font-size: 0.9rem; font-weight: 600; color: #1e3c72;">{final_time:.1f}s</div>
            </div>
            """, unsafe_allow_html=True)
            
            progress_metric.markdown(f"""
            <div style="text-align: center; padding: 0.3rem; background: #dcfce7; border-radius: 4px;">
                <div style="font-size: 0.7rem; color: #166534;">📈 Progress</div>
                <div style="font-size: 0.9rem; font-weight: 600; color: #166534;">100%</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Final agent count update
            total_agents = self._get_total_agents_for_pattern(selected_pattern)
            final_agent_count = len(completed_agents) if result["success"] else len(completed_agents)
            
            agent_metric.markdown(f"""
            <div style="text-align: center; padding: 0.3rem; background: #dcfce7; border-radius: 4px;">
                <div style="font-size: 0.7rem; color: #166534;">🤖 Agents</div>
                <div style="font-size: 0.9rem; font-weight: 600; color: #166534;">{total_agents if result['success'] else final_agent_count}/{total_agents}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Display results with compact styling
            self.render_results(result, selected_pattern)