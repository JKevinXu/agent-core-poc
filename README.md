# AgentCore POC - TypeScript CDK

Amazon Bedrock AgentCore Runtime deployment using AWS CDK with TypeScript.

## Overview

This CDK project deploys a complete Amazon Bedrock AgentCore Runtime with:

- **AgentCore Runtime**: Hosts an MCP-capable Strands agent
- **ECR Repository**: Stores the Docker container image
- **IAM Roles**: Provides necessary permissions for Bedrock model invocation
- **CodeBuild Project**: Automatically builds the ARM64 Docker image
- **Lambda Functions**: Custom resources for build automation
- **S3 Assets**: Source code packaging and deployment

## Prerequisites

### Required

1. **AWS Account** with appropriate permissions
2. **AWS CLI** configured with credentials
   ```bash
   aws configure
   ```

3. **Node.js 18+** and **npm**
   ```bash
   node --version
   npm --version
   ```

4. **AWS CDK v2.218.0+**
   ```bash
   npm install -g aws-cdk@2.218.0
   cdk --version
   ```

5. **Bedrock Model Access**: Enable access to Claude models in your AWS region
   - [Bedrock Model Access Guide](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html)

### Required Permissions

Your AWS user/role needs:
- CloudFormation stack operations
- ECR repository management
- IAM role creation
- Lambda function creation
- CodeBuild project creation
- BedrockAgentCore resource creation
- S3 bucket operations (for CDK assets)

## Project Structure

```
agent-core-poc/
├── bin/
│   └── app.ts                    # CDK app entry point
├── lib/
│   └── agentcore-runtime-stack.ts # Main stack definition
├── agent-code/
│   ├── mcp_agent.py              # Agent implementation
│   ├── Dockerfile                 # Container definition
│   ├── requirements.txt           # Python dependencies
│   └── __init__.py
├── cdk.json                       # CDK configuration
├── tsconfig.json                  # TypeScript configuration
├── package.json                   # NPM dependencies
└── README.md
```

## Installation

```bash
# Install NPM dependencies
npm install

# Bootstrap CDK (first time only)
cdk bootstrap
```

## Deployment

### Quick Deploy

```bash
# 1. Install dependencies
npm install

# 2. Bootstrap CDK in your account/region (first time only)
cdk bootstrap

# 3. Build TypeScript code
npm run build

# 4. Synthesize the CloudFormation template (optional)
cdk synth

# 5. Deploy the stack
cdk deploy --require-approval never

# 6. View outputs
aws cloudformation describe-stacks \
  --stack-name AgentCoreRuntimeStack \
  --query 'Stacks[0].Outputs'
```

### Deployment Time

- **Expected Duration**: 5-8 minutes
  - CodeBuild image build: 3-5 minutes
  - AgentCore Runtime creation: 2-3 minutes

## Testing

### Using AWS CLI

```bash
# Get the Runtime ARN from outputs
RUNTIME_ARN=$(aws cloudformation describe-stacks \
  --stack-name AgentCoreRuntimeStack \
  --query 'Stacks[0].Outputs[?OutputKey==`AgentRuntimeArn`].OutputValue' \
  --output text)

# Invoke the agent
aws bedrock-agentcore invoke-agent-runtime \
  --agent-runtime-arn $RUNTIME_ARN \
  --qualifier DEFAULT \
  --payload $(echo '{"prompt": "What is Amazon Bedrock AgentCore?"}' | base64) \
  response.json

# View the response
cat response.json
```

### Using AWS Console

1. Navigate to [Bedrock AgentCore Console](https://console.aws.amazon.com/bedrock-agentcore/)
2. Go to "Runtimes" in the left navigation
3. Find your runtime (name starts with `AgentCoreRuntimeStack_`)
4. Click on the runtime name
5. Click "Test" button
6. Enter test payload:
   ```json
   {
     "prompt": "What is Amazon Bedrock AgentCore?"
   }
   ```
7. Click "Invoke"

## Sample Queries

Try these queries to test your agent:

1. **General Knowledge**:
   ```json
   {"prompt": "What is Amazon Bedrock AgentCore?"}
   ```

2. **Technical Question**:
   ```json
   {"prompt": "Explain the difference between short-term and long-term memory in AI agents"}
   ```

3. **Code Help**:
   ```json
   {"prompt": "Write a Python function to calculate factorial"}
   ```

4. **Reasoning**:
   ```json
   {"prompt": "If I have 5 AWS regions and deploy 3 agents per region, how many total agents do I have?"}
   ```

## Configuration

### Parameters

You can customize the deployment using CloudFormation parameters:

- `AgentName`: Name for the agent runtime (default: `MCPAgent`)
- `ImageTag`: Docker image tag (default: `latest`)
- `NetworkMode`: Network configuration (default: `PUBLIC`, options: `PUBLIC`, `PRIVATE`)

Example with custom parameters:

```bash
cdk deploy \
  --parameters AgentName=MyCustomAgent \
  --parameters ImageTag=v1.0.0 \
  --parameters NetworkMode=PRIVATE
```

## Stack Outputs

After deployment, you'll get:

- **AgentRuntimeId**: The unique ID of the runtime
- **AgentRuntimeArn**: The ARN to invoke the runtime
- **AgentRoleArn**: The IAM role ARN used by the runtime
- **ECRRepositoryUri**: The ECR repository URI for the container image

## Cleanup

### Using CDK

```bash
npm run destroy
```

### Using AWS CLI

```bash
aws cloudformation delete-stack --stack-name AgentCoreRuntimeStack

# Wait for deletion
aws cloudformation wait stack-delete-complete --stack-name AgentCoreRuntimeStack
```

## Development

### Local Development

```bash
# Watch mode for TypeScript compilation
npm run watch
```

### Update Agent Code

Modify files in `agent-code/` directory, then:

```bash
cdk deploy
```

The CodeBuild project will automatically rebuild and push the new image.

## Troubleshooting

### CDK Bootstrap Required

```bash
cdk bootstrap aws://ACCOUNT-NUMBER/REGION
```

### Permission Issues

Ensure your IAM user/role has:
- `CDKToolkit` permissions
- Permissions to create all resources in the stack
- `iam:PassRole` for service roles

### Build Failures

Check CodeBuild logs:
1. Go to CodeBuild console
2. Find the build project (name contains `mcp-agent-build`)
3. Check build history and logs

### Runtime Not Starting

Check CloudWatch Logs:
```bash
aws logs tail /aws/bedrock-agentcore/runtimes/YOUR-RUNTIME-ID --follow
```

## Next Steps

- Add Memory integration for persistent conversations
- Add Gateway integration for tool access
- Configure Code Interpreter or Browser tools
- Set up CI/CD pipeline for automated deployments
- Add monitoring and alerts

## Resources

- [AWS CDK Documentation](https://docs.aws.amazon.com/cdk/)
- [Bedrock AgentCore Documentation](https://aws.github.io/bedrock-agentcore-starter-toolkit/)
- [TypeScript CDK API Reference](https://docs.aws.amazon.com/cdk/api/v2/docs/aws-construct-library.html)

## License

This project is licensed under the MIT License.

