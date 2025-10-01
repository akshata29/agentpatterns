"""
Sequential Orchestration Pattern using Microsoft Agent Framework

This example demonstrates sequential agent orchestration where agents work
in a defined order, each building on the previous agent's output.

Pattern: Planner → Researcher → Writer → Reviewer

Uses SequentialBuilder from the real Microsoft Agent Framework.
"""

import asyncio
from typing import Any, cast

from agent_framework import SequentialBuilder, WorkflowOutputEvent, ChatMessage

from ..common.agents import AgentFactory


async def run_sequential_orchestration(task: str = None) -> None:
    """
    Demonstrate sequential orchestration pattern.
    
    Args:
        task: The task to process through the sequential workflow
    """
    if task is None:
        task = "Create a comprehensive business plan for a sustainable urban farming startup that specializes in vertical hydroponic systems for apartment dwellers."
    
    print("=" * 80)
    print("SEQUENTIAL ORCHESTRATION PATTERN")
    print("=" * 80)
    print(f"Task: {task}")
    print()
    
    # Initialize agent factory
    factory = AgentFactory()
    
    # Create specialized agents for the sequential workflow
    print("Creating specialized agents...")
    planner = factory.create_planner_agent()
    researcher = factory.create_researcher_agent()  
    writer = factory.create_writer_agent()
    reviewer = factory.create_reviewer_agent()
    
    print("✓ Planner Agent: Task decomposition and strategy")
    print("✓ Researcher Agent: Information gathering and analysis")
    print("✓ Writer Agent: Content creation and synthesis")
    print("✓ Reviewer Agent: Quality assurance and feedback")
    print()
    
    # Build sequential workflow using Agent Framework
    print("Building sequential workflow...")
    workflow = SequentialBuilder().participants([
        planner,
        researcher, 
        writer,
        reviewer
    ]).build()
    
    print("✓ Sequential workflow configured: Planner → Researcher → Writer → Reviewer")
    print()
    
    # Execute the workflow with streaming and proper event handling
    print("Executing sequential orchestration...")
    print("-" * 60)
    
    conversation_outputs = []
    
    try:
        async for event in workflow.run_stream(task):
            # Handle workflow output events
            if isinstance(event, WorkflowOutputEvent):
                conversation_outputs.append(cast(list[ChatMessage], event.data))
    
        # Display final conversation
        if conversation_outputs:
            final_conversation = conversation_outputs[-1]
            print("\n" + "=" * 80)
            print("SEQUENTIAL ORCHESTRATION RESULTS")
            print("=" * 80)
            
            for i, message in enumerate(final_conversation, 1):
                author = message.author_name or ("user" if message.role.value == "user" else "assistant")
                print(f"\n{i:02d}. [{author.upper()}]")
                print("-" * 40)
                print(message.text)
        else:
            print("No output received from workflow.")
            
    except Exception as e:
        print(f"Error during workflow execution: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 80)
    print("Sequential orchestration completed!")
    print("=" * 80)


async def main():
    """Main function for standalone execution."""
    await run_sequential_orchestration()


if __name__ == "__main__":
    asyncio.run(main())