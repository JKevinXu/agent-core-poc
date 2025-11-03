"""
Amazon Bedrock AgentCore MCP Agent with Memory
Demonstrates AgentCore Runtime capabilities with Memory integration
"""
import os
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from bedrock_agentcore.memory.session import MemorySessionManager
from strands import Agent

# Initialize the AgentCore runtime app
app = BedrockAgentCoreApp()

# Get Memory configuration from environment
MEMORY_ID = os.getenv("BEDROCK_AGENTCORE_MEMORY_ID")
REGION = os.getenv("AWS_DEFAULT_REGION", "us-west-2")

def create_agent(session_manager=None) -> Agent:
    """Create an agent with Memory capabilities"""
    system_prompt = """You are a helpful AI assistant powered by Amazon Bedrock AgentCore with Memory.
    
You can:
- Remember previous conversations and context
- Answer questions clearly and concisely
- Help with problem-solving and reasoning
- Provide information on various topics
- Assist with code and technical questions
- Learn from past interactions to provide better assistance

Always be helpful, accurate, and professional in your responses."""

    return Agent(
        system_prompt=system_prompt,
        model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        name="MCPAgent",
        session_manager=session_manager if session_manager else None
    )

@app.entrypoint
async def invoke(payload=None, context=None):
    """
    Main entrypoint for the agent with Memory integration
    
    Args:
        payload: Request payload containing the user prompt
        context: Runtime context information (includes session_id, actor_id)
    
    Returns:
        Agent response with memory support
    """
    try:
        # Extract query from payload
        query = payload.get("prompt", "Hello, how can I help you?") if payload else "Hello, how can I help you?"
        
        # Initialize Memory session manager if Memory is configured
        session_manager = None
        if MEMORY_ID and context:
            # Get session and actor IDs from context
            session_id = getattr(context, 'session_id', 'default-session')
            actor_id = getattr(context, 'actor_id', 'default-user')
            
            # Create Memory session manager - correct API
            session_manager = MemorySessionManager(
                memory_id=MEMORY_ID,
                region_name=REGION
            )
            # Set session context
            session_manager._session_id = session_id
            session_manager._actor_id = actor_id
        
        # Create and invoke agent with Memory
        agent = create_agent(session_manager=session_manager)
        response = agent(query)
        
        # Extract response text
        response_text = response.message['content'][0]['text']
        
        return {
            "status": "success",
            "response": response_text,
            "session_id": context.session_id if context and hasattr(context, 'session_id') else None,
            "memory_enabled": MEMORY_ID is not None
        }
    
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "An error occurred processing your request"
        }

if __name__ == "__main__":
    # Run the app locally for testing
    app.run()

