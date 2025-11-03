"""
Amazon Bedrock AgentCore MCP Agent
A simple agent that demonstrates AgentCore Runtime capabilities with MCP integration
"""
import os
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

# Initialize the AgentCore runtime app
app = BedrockAgentCoreApp()

def create_agent() -> Agent:
    """Create an agent with MCP capabilities"""
    system_prompt = """You are a helpful AI assistant powered by Amazon Bedrock AgentCore.
    
You can:
- Answer questions clearly and concisely
- Help with problem-solving and reasoning
- Provide information on various topics
- Assist with code and technical questions

Always be helpful, accurate, and professional in your responses."""

    return Agent(
        system_prompt=system_prompt,
        model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        name="MCPAgent"
    )

@app.entrypoint
async def invoke(payload=None, context=None):
    """
    Main entrypoint for the agent
    
    Args:
        payload: Request payload containing the user prompt
        context: Runtime context information
    
    Returns:
        Agent response
    """
    try:
        # Extract query from payload
        query = payload.get("prompt", "Hello, how can I help you?") if payload else "Hello, how can I help you?"
        
        # Create and invoke agent
        agent = create_agent()
        response = agent(query)
        
        # Extract response text
        response_text = response.message['content'][0]['text']
        
        return {
            "status": "success",
            "response": response_text,
            "session_id": context.session_id if context and hasattr(context, 'session_id') else None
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

