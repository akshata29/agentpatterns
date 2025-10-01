"""
Group Chat Orchestration Pattern using Microsoft Agent Framework

This example demonstrates group chat orchestration where agents participate
in a managed conversation with decision-making loops and moderation.

Pattern: Writer ⟷ Reviewer ⟷ Moderator (iterative conversation)

Uses workflow patterns to implement group chat behavior with the real Microsoft Agent Framework.
"""

import asyncio
from typing import List, Optional

from agent_framework import (
    ChatMessage, Role, WorkflowBuilder, Executor, 
    WorkflowContext, WorkflowOutputEvent, handler
)
from azure.identity import AzureCliCredential

from ..common.agents import AgentFactory


class GroupChatManager(Executor):
    """
    Manages group chat orchestration with turn-taking and decision making.
    
    This executor coordinates conversation between Writer, Reviewer, and Moderator
    agents, implementing a maker-checker loop with approval gates.
    """
    
    def __init__(self, factory: AgentFactory, max_iterations: int = 6):
        super().__init__(id="group_chat_manager")
        self.factory = factory
        self.max_iterations = max_iterations
        self.current_iteration = 0
        
        # Create agents for group chat
        self.writer = factory.create_writer_agent()
        self.reviewer = factory.create_reviewer_agent()
        self.moderator = factory.create_moderator_agent()
        
        # Conversation history
        self.conversation: List[ChatMessage] = []
    
    @handler
    async def start_group_chat(
        self, 
        task: str, 
        ctx: WorkflowContext[List[ChatMessage]]
    ) -> None:
        """Handle the initial task and start the group chat process."""
        print(f"🏁 Starting group chat orchestration: {task}")
        
        # Add initial user message
        user_message = ChatMessage(role=Role.USER, text=task)
        self.conversation.append(user_message)
        
        # Start the iterative conversation
        await self._run_conversation_loop(ctx)
    
    async def _run_conversation_loop(self, ctx: WorkflowContext[List[ChatMessage]]) -> None:
        """Run the main conversation loop between agents."""
        
        while self.current_iteration < self.max_iterations:
            self.current_iteration += 1
            print(f"\n🔄 Group Chat Iteration {self.current_iteration}/{self.max_iterations}")
            
            # Phase 1: Writer creates/refines content
            print("📝 Writer phase...")
            writer_response = await self.writer.run(self.conversation)
            
            if writer_response.messages:
                latest_message = writer_response.messages[-1]
                self.conversation.append(ChatMessage(
                    role=Role.ASSISTANT,
                    text=latest_message.text,
                    author_name="Writer"
                ))
                print(f"   Writer: {latest_message.text[:100]}...")
            
            # Phase 2: Reviewer evaluates content
            print("🔍 Reviewer phase...")
            review_prompt = self.conversation + [ChatMessage(
                role=Role.USER,
                text="Please review the writer's latest response. Provide specific feedback and indicate if this is ready for final approval or needs revision."
            )]
            
            reviewer_response = await self.reviewer.run(review_prompt)
            
            if reviewer_response.messages:
                review_message = reviewer_response.messages[-1]
                self.conversation.append(ChatMessage(
                    role=Role.ASSISTANT,
                    text=review_message.text,
                    author_name="Reviewer"
                ))
                print(f"   Reviewer: {review_message.text[:100]}...")
                
                # Check if reviewer approves (simple heuristic)
                review_text = review_message.text.lower()
                is_approved = any(term in review_text for term in [
                    "approved", "ready", "excellent", "good to go", "final approval"
                ])
            else:
                is_approved = False
            
            # Phase 3: Moderator makes decision
            print("⚖️  Moderator decision phase...")
            moderator_prompt = self.conversation + [ChatMessage(
                role=Role.USER,
                text="Based on the conversation so far, should we: 1) Continue iterating for improvements, 2) Conclude with current content, or 3) Request significant revisions? Provide your decision and reasoning."
            )]
            
            moderator_response = await self.moderator.run(moderator_prompt)
            
            if moderator_response.messages:
                mod_message = moderator_response.messages[-1]
                self.conversation.append(ChatMessage(
                    role=Role.ASSISTANT,
                    text=mod_message.text,
                    author_name="Moderator"
                ))
                print(f"   Moderator: {mod_message.text[:100]}...")
                
                # Check if moderator concludes (simple heuristic)
                mod_text = mod_message.text.lower()
                should_conclude = any(term in mod_text for term in [
                    "conclude", "complete", "finished", "final", "ready to deliver"
                ]) or is_approved
            else:
                should_conclude = False
            
            # Decision point: continue or conclude
            if should_conclude:
                print("✅ Group chat concluded by moderator decision!")
                break
            
            print("🔄 Continuing iteration based on feedback...")
        
        if self.current_iteration >= self.max_iterations:
            print("⏰ Maximum iterations reached, concluding group chat.")
        
        # Yield the final conversation
        await ctx.yield_output(self.conversation)


async def run_group_chat_orchestration(task: str = None) -> None:
    """
    Demonstrate group chat orchestration pattern.
    
    Args:
        task: The task to process through the group chat workflow
    """
    if task is None:
        task = "Create a compelling marketing strategy for a new AI-powered personal finance app that helps millennials automate their savings and investment decisions."
    
    print("=" * 80)
    print("GROUP CHAT ORCHESTRATION PATTERN")
    print("=" * 80)
    print(f"Task: {task}")
    print()
    
    # Initialize agent factory
    factory = AgentFactory()
    
    print("Creating group chat participants...")
    print("✓ Writer Agent: Content creation and iteration")
    print("✓ Reviewer Agent: Quality evaluation and feedback")
    print("✓ Moderator Agent: Decision making and conversation management")
    print()
    
    # Create group chat manager
    manager = GroupChatManager(factory, max_iterations=4)
    
    # Build workflow
    print("Building group chat workflow...")
    workflow = (
        WorkflowBuilder()
        .set_start_executor(manager)
        .build()
    )
    
    print("✓ Group chat workflow configured with maker-checker loops")
    print()
    
    # Execute the workflow
    print("Executing group chat orchestration...")
    print("-" * 60)
    
    outputs = []
    
    async for event in workflow.run_stream(task):
        if isinstance(event, WorkflowOutputEvent):
            outputs.append(event.data)
    
    # Display final conversation
    if outputs:
        final_conversation = outputs[0]
        print("\n" + "=" * 80)
        print("GROUP CHAT ORCHESTRATION RESULTS")
        print("=" * 80)
        
        for i, message in enumerate(final_conversation, 1):
            author = message.author_name or ("user" if message.role == Role.USER else "assistant")
            print(f"\n{i:02d}. [{author.upper()}]")
            print("-" * 40)
            print(message.text)
    else:
        print("No output received from group chat.")
    
    print("\n" + "=" * 80)
    print("Group chat orchestration completed!")
    print("Collaborative conversation achieved consensus.")
    print("=" * 80)


async def main():
    """Main function for standalone execution."""
    await run_group_chat_orchestration()


if __name__ == "__main__":
    asyncio.run(main())