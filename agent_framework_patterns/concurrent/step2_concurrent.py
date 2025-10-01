"""
Concurrent Orchestration Pattern using Microsoft Agent Framework

This example demonstrates concurrent agent orchestration where multiple agents
work in parallel on the same task, with results aggregated at the end.

Pattern: Summarizer ⟺ ProsCons ⟺ RiskAssessor (parallel execution)

Uses ConcurrentBuilder from the real Microsoft Agent Framework.
"""

import asyncio
from typing import Any, cast

from agent_framework import ConcurrentBuilder, WorkflowOutputEvent, ChatMessage
from azure.identity import AzureCliCredential

from ..common.agents import AgentFactory


async def run_concurrent_orchestration(task: str = None) -> None:
    """
    Demonstrate concurrent orchestration pattern.
    
    Args:
        task: The task to process through the concurrent workflow
    """
    if task is None:
        task = "Evaluate the feasibility and implications of implementing a 4-day work week policy in a mid-size technology company with 200 employees."
    
    print("=" * 80)
    print("CONCURRENT ORCHESTRATION PATTERN")
    print("=" * 80)
    print(f"Task: {task}")
    print()
    
    # Initialize agent factory
    factory = AgentFactory()
    
    # Create specialized agents for concurrent analysis
    print("Creating specialized analysis agents...")
    summarizer = factory.create_summarizer_agent()
    pros_cons = factory.create_pros_cons_agent()
    risk_assessor = factory.create_risk_assessor_agent()
    
    print("✓ Summarizer Agent: Key insights and overview")
    print("✓ Pros/Cons Agent: Balanced advantage/disadvantage analysis") 
    print("✓ Risk Assessor Agent: Risk identification and mitigation")
    print()
    
    # Build concurrent workflow using Agent Framework
    print("Building concurrent workflow...")
    workflow = ConcurrentBuilder().participants([
        summarizer,
        pros_cons,
        risk_assessor
    ]).build()
    
    print("✓ Concurrent workflow configured: All agents execute in parallel")
    print()
    
    # Execute the workflow with streaming
    print("Executing concurrent orchestration...")
    print("-" * 60)
    
    outputs = []
    
    async for event in workflow.run_stream(task):
        # Handle workflow output events
        if isinstance(event, WorkflowOutputEvent):
            outputs.append(cast(list[ChatMessage], event.data))
        
        # You can also handle other events for progress tracking
        # if hasattr(event, 'agent_id'):
        #     print(f"Event from {event.agent_id}")
    
    # Display results from all agents
    if outputs:
        print("\n" + "=" * 80)
        print("CONCURRENT ORCHESTRATION RESULTS")
        print("=" * 80)
        
        # The concurrent builder aggregates all conversations
        aggregated_messages = outputs[0] if outputs else []
        
        # Group messages by agent for clear presentation
        agent_responses = {}
        
        for message in aggregated_messages:
            agent_name = message.author_name or "assistant"
            if agent_name not in agent_responses:
                agent_responses[agent_name] = []
            if message.role.value != "user":  # Skip user messages in display
                agent_responses[agent_name].append(message.text)
        
        # Display each agent's contribution
        for agent_name, responses in agent_responses.items():
            print(f"\n📊 {agent_name.upper()} ANALYSIS")
            print("-" * 60)
            for response in responses:
                print(response)
                print()
    else:
        print("No output received from workflow.")
    
    print("=" * 80)
    print("Concurrent orchestration completed!")
    print("All agents have provided their parallel analysis.")
    print("=" * 80)


async def main():
    """Main function for standalone execution."""
    await run_concurrent_orchestration()


if __name__ == "__main__":
    asyncio.run(main())