#!/usr/bin/env python3
"""
Script to invoke the deployed AgentCore Runtime
"""
import boto3
import json
import sys
import base64

def invoke_agent(runtime_arn, payload, session_id=None):
    """Invoke the AgentCore Runtime"""
    client = boto3.client('bedrock-agentcore', region_name='us-west-2')
    
    # Prepare request - payload should be JSON string, not base64
    request = {
        'agentRuntimeArn': runtime_arn,
        'qualifier': 'DEFAULT',
        'payload': json.dumps(payload)
    }
    
    if session_id:
        request['runtimeSessionId'] = session_id
    
    try:
        print(f"🚀 Invoking AgentCore Runtime...")
        print(f"   ARN: {runtime_arn}")
        print(f"   Payload: {json.dumps(payload, indent=2)}")
        print()
        
        response = client.invoke_agent_runtime(**request)
        
        # Extract session ID
        session_id = response.get('runtimeSessionId', 'N/A')
        
        print("✅ Response received:")
        print(f"   Session ID: {session_id}")
        print(f"   Status Code: {response.get('statusCode', 'N/A')}")
        print()
        
        # Read streaming response body
        if 'response' in response:
            response_body = response['response'].read().decode('utf-8')
            try:
                response_payload = json.loads(response_body)
                print("📝 Agent Response:")
                print(json.dumps(response_payload, indent=2))
            except json.JSONDecodeError:
                print("📝 Agent Response (raw):")
                print(response_body)
        else:
            print("⚠️ No response body found")
            
        return response
        
    except Exception as e:
        print(f"❌ Error invoking agent: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    # Runtime ARN from CDK deployment
    RUNTIME_ARN = "arn:aws:bedrock-agentcore:us-west-2:313117444016:runtime/AgentCoreRuntimeStack_MCPAgent-8WXmy8BUnj"
    
    # Test payload
    test_payload = {
        "prompt": "What is Amazon Bedrock AgentCore?"
    }
    
    # Session ID (optional)
    session_id = None
    
    # Allow custom payload and session ID from command line
    # Usage: python invoke_agent.py "your prompt" [session_id]
    if len(sys.argv) > 1:
        try:
            test_payload = json.loads(sys.argv[1])
        except json.JSONDecodeError:
            test_payload = {"prompt": sys.argv[1]}
    
    if len(sys.argv) > 2:
        session_id = sys.argv[2]
        print(f"🔗 Using existing session: {session_id}\n")
    
    # Invoke the agent
    invoke_agent(RUNTIME_ARN, test_payload, session_id)

