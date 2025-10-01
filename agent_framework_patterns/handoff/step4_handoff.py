"""
Handoff Orchestration Pattern using Microsoft Agent Framework

This example demonstrates handoff orchestration where agents can dynamically
delegate control to specialized peers based on request analysis.

Pattern: Router → Specialist Agents (StatusAgent, ReturnsAgent, SupportAgent)

Uses workflow patterns to implement handoff behavior with the real Microsoft Agent Framework.
"""

import asyncio
from typing import Dict, List, Optional

from agent_framework import (
    ChatMessage, Role, WorkflowBuilder, Executor,
    WorkflowContext, WorkflowOutputEvent, handler
)
from azure.identity import AzureCliCredential

from ..common.agents import AgentFactory


class HandoffManager(Executor):
    """
    Manages handoff orchestration with dynamic routing and delegation.
    
    This executor coordinates handoffs between a router agent and specialist
    agents, implementing intelligent request routing and ownership transfer.
    """
    
    def __init__(self, factory: AgentFactory):
        super().__init__(id="handoff_manager")
        self.factory = factory
        
        # Create router and specialist agents
        self.router = factory.create_router_agent()
        self.status_agent = factory.create_status_agent()
        self.returns_agent = factory.create_returns_agent()
        self.support_agent = factory.create_support_agent()
        
        # Map specialist names to agents
        self.specialists: Dict[str, any] = {
            "status": self.status_agent,
            "returns": self.returns_agent,
            "support": self.support_agent,
        }
        
        # Conversation history
        self.conversation: List[ChatMessage] = []
        self.current_handler: Optional[str] = None
    
    @handler
    async def start_handoff(
        self, 
        request: str, 
        ctx: WorkflowContext[List[ChatMessage]]
    ) -> None:
        """Handle the initial request and start the handoff process."""
        print(f"🏁 Starting handoff orchestration for: {request}")
        
        # Add initial user message
        user_message = ChatMessage(role=Role.USER, text=request)
        self.conversation.append(user_message)
        
        # Start with routing analysis
        await self._analyze_and_route_request(ctx)
    
    async def _analyze_and_route_request(self, ctx: WorkflowContext[List[ChatMessage]]) -> None:
        """Analyze the request and route to appropriate specialist."""
        
        print("🔍 Router analyzing request...")
        
        # Get routing decision from router agent
        routing_prompt = self.conversation + [ChatMessage(
            role=Role.USER,
            text="""
            Analyze this customer request and determine which specialist should handle it:
            - Use "status" for order tracking, delivery, and account inquiries
            - Use "returns" for returns, exchanges, refunds, and product issues  
            - Use "support" for technical problems, troubleshooting, and how-to questions
            
            Respond with ONLY the specialist name (status/returns/support) followed by a brief reason.
            """
        )]
        
        router_response = await self.router.run(routing_prompt)
        
        if router_response.messages:
            routing_message = router_response.messages[-1]
            routing_text = routing_message.text.lower()
            
            print(f"   Router decision: {routing_message.text}")
            
            # Extract routing decision
            if "status" in routing_text:
                selected_specialist = "status"
            elif "returns" in routing_text:
                selected_specialist = "returns"  
            elif "support" in routing_text:
                selected_specialist = "support"
            else:
                # Default to support for ambiguous cases
                selected_specialist = "support"
            
            self.current_handler = selected_specialist
            
            # Add router message to conversation
            self.conversation.append(ChatMessage(
                role=Role.ASSISTANT,
                text=f"🔄 Routing to {selected_specialist.upper()} specialist: {routing_message.text}",
                author_name="Router"
            ))
            
            # Hand off to specialist
            await self._execute_handoff_to_specialist(selected_specialist, ctx)
        else:
            print("❌ Router failed to provide routing decision")
            await ctx.yield_output(self.conversation)
    
    async def _execute_handoff_to_specialist(
        self, 
        specialist_type: str, 
        ctx: WorkflowContext[List[ChatMessage]]
    ) -> None:
        """Execute handoff to the selected specialist agent."""
        
        specialist_agent = self.specialists.get(specialist_type)
        if not specialist_agent:
            print(f"❌ Unknown specialist: {specialist_type}")
            await ctx.yield_output(self.conversation)
            return
        
        print(f"🤝 Executing handoff to {specialist_type.upper()} agent...")
        
        # Get response from specialist
        specialist_response = await specialist_agent.run(self.conversation)
        
        if specialist_response.messages:
            latest_message = specialist_response.messages[-1]
            self.conversation.append(ChatMessage(
                role=Role.ASSISTANT,
                text=latest_message.text,
                author_name=f"{specialist_type.capitalize()}Agent"
            ))
            
            print(f"   {specialist_type.capitalize()} response: {latest_message.text[:100]}...")
            
            # Check if follow-up is needed
            await self._handle_follow_up(ctx)
        else:
            print(f"❌ {specialist_type.capitalize()} agent failed to respond")
            await ctx.yield_output(self.conversation)
    
    async def _handle_follow_up(self, ctx: WorkflowContext[List[ChatMessage]]) -> None:
        """Handle potential follow-up routing or conclude the conversation."""
        
        # For this example, we'll conclude after one specialist handles the request
        # In a more complex scenario, you could analyze if re-routing is needed
        
        print("✅ Request handled by specialist, concluding handoff orchestration")
        await ctx.yield_output(self.conversation)


async def run_handoff_orchestration(request: str = None) -> None:
    """
    Demonstrate handoff orchestration pattern.
    
    Args:
        request: The customer request to process through handoff workflow
    """
    if request is None:
        request = "I ordered a laptop three days ago and haven't received any shipping confirmation. Can you help me track my order and let me know when I can expect delivery?"
    
    print("=" * 80)
    print("HANDOFF ORCHESTRATION PATTERN")
    print("=" * 80)
    print(f"Request: {request}")
    print()
    
    # Initialize agent factory
    factory = AgentFactory()
    
    print("Creating handoff participants...")
    print("✓ Router Agent: Request analysis and routing decisions")
    print("✓ Status Agent: Order tracking and account inquiries")
    print("✓ Returns Agent: Returns, exchanges, and refunds")
    print("✓ Support Agent: Technical support and troubleshooting")
    print()
    
    # Create handoff manager
    manager = HandoffManager(factory)
    
    # Build workflow
    print("Building handoff workflow...")
    workflow = (
        WorkflowBuilder()
        .set_start_executor(manager)
        .build()
    )
    
    print("✓ Handoff workflow configured with dynamic routing")
    print()
    
    # Execute the workflow
    print("Executing handoff orchestration...")
    print("-" * 60)
    
    outputs = []
    
    async for event in workflow.run_stream(request):
        if isinstance(event, WorkflowOutputEvent):
            outputs.append(event.data)
    
    # Display conversation flow
    if outputs:
        final_conversation = outputs[0]
        print("\n" + "=" * 80)
        print("HANDOFF ORCHESTRATION RESULTS")
        print("=" * 80)
        
        for i, message in enumerate(final_conversation, 1):
            author = message.author_name or ("user" if message.role == Role.USER else "assistant")
            print(f"\n{i:02d}. [{author.upper()}]")
            print("-" * 40)
            print(message.text)
    else:
        print("No output received from handoff orchestration.")
    
    print("\n" + "=" * 80)
    print("Handoff orchestration completed!")
    print("Request was successfully routed and handled by appropriate specialist.")
    print("=" * 80)


async def demo_multiple_handoff_scenarios():
    """Demonstrate multiple handoff scenarios with different routing patterns."""
    
    scenarios = [
        "My order arrived damaged and I need to return it for a refund.",
        "I'm having trouble connecting my new smart device to WiFi.",
        "Where is my order? I placed it a week ago but haven't heard anything."
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*20} HANDOFF SCENARIO {i} {'='*20}")
        await run_handoff_orchestration(scenario)
        print()


async def main():
    """Main function for standalone execution."""
    # Run single scenario
    await run_handoff_orchestration()
    
    # Uncomment to run multiple scenarios
    # await demo_multiple_handoff_scenarios()


if __name__ == "__main__":
    asyncio.run(main())