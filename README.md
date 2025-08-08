# Prometheus Strands Agent with SDK

A Python-based Strands agent for interacting with Amazon Managed Prometheus workspaces, built using the official Strands Agent SDK.

## Features

- **Official SDK Integration**: Built with the Strands Agent SDK for full compatibility
- **Fallback Support**: Works even if SDK is not installed (for testing)
- **List Workspaces**: List all Amazon Managed Prometheus workspaces in a region
- **Get Workspace Details**: Get detailed information about a specific workspace  
- **Query Metrics**: Prepare PromQL queries against workspaces
- **Check Status**: Get current status of workspaces
- **Multi-Region Support**: Work with workspaces across different AWS regions
- **Comprehensive Error Handling**: Robust error handling and validation
- **Async Performance**: Built with async/await for optimal performance

## Requirements

- Python 3.8 or higher
- Strands Agent SDK (recommended)
- AWS credentials configured
- Amazon Managed Prometheus workspaces (optional for testing)

## Installation

### 1. Install Dependencies

```bash
# Install required dependencies
pip3 install -r requirements.txt
```

### 2. Install Strands Agent SDK (Recommended)

```bash
# Install the official Strands Agent SDK
pip3 install strands-agent-sdk
```

**Note**: The agent includes a fallback implementation if the SDK is not available, but the SDK is recommended for full functionality.

### 3. Configure AWS Credentials

Choose one of the following methods:

```bash
# Option 1: AWS CLI
aws configure

# Option 2: Environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-east-1

# Option 3: IAM roles (if running on EC2)
# No additional configuration needed
```

## Quick Start

### 1. Test the Agent

```bash
python3 test_local.py
```

This comprehensive test will:
- Check all dependencies
- Verify AWS credentials
- Test all agent tools
- Validate error handling
- Test multi-region support
- Run performance tests

### 2. Run the Agent

```bash
python3 prometheus_agent.py
```

## Available Tools

### `list_workspaces`
Lists all Amazon Managed Prometheus workspaces in the specified region.

**Parameters:**
- `region` (optional): AWS region to query (default: us-east-1)

**Example Usage:**
```python
result = await agent.execute_tool('list_workspaces', {'region': 'us-west-2'})
```

**Response:**
```json
{
  "success": true,
  "data": {
    "workspaces": [
      {
        "workspaceId": "ws-12345678-1234-1234-1234-123456789012",
        "alias": "production-metrics",
        "status": "ACTIVE",
        "createdAt": "2024-01-01T00:00:00Z",
        "prometheusEndpoint": "https://aps-workspaces.us-west-2.amazonaws.com/workspaces/ws-12345678-1234-1234-1234-123456789012/"
      }
    ],
    "count": 1,
    "region": "us-west-2"
  },
  "message": "Found 1 workspaces in us-west-2"
}
```

### `get_workspace`
Gets detailed information about a specific Prometheus workspace.

**Parameters:**
- `workspace_id` (required): The ID of the workspace to retrieve
- `region` (optional): AWS region where the workspace is located

**Example Usage:**
```python
result = await agent.execute_tool('get_workspace', {
    'workspace_id': 'ws-12345678-1234-1234-1234-123456789012',
    'region': 'us-east-1'
})
```

### `query_metrics`
Prepares a PromQL query against a Prometheus workspace.

**Parameters:**
- `workspace_id` (required): The ID of the workspace to query
- `query` (required): PromQL query string
- `region` (optional): AWS region where the workspace is located
- `start_time` (optional): Start time for range queries (RFC3339 format)
- `end_time` (optional): End time for range queries (RFC3339 format)
- `step` (optional): Query resolution step for range queries

**Examples:**

**Instant Query:**
```python
result = await agent.execute_tool('query_metrics', {
    'workspace_id': 'ws-12345678-1234-1234-1234-123456789012',
    'query': 'up'
})
```

**Range Query:**
```python
result = await agent.execute_tool('query_metrics', {
    'workspace_id': 'ws-12345678-1234-1234-1234-123456789012',
    'query': 'rate(http_requests_total[5m])',
    'start_time': '2024-01-01T00:00:00Z',
    'end_time': '2024-01-01T01:00:00Z',
    'step': '15s'
})
```

### `get_workspace_status`
Gets the current status of a Prometheus workspace.

**Parameters:**
- `workspace_id` (required): The ID of the workspace
- `region` (optional): AWS region where the workspace is located

**Example Usage:**
```python
result = await agent.execute_tool('get_workspace_status', {
    'workspace_id': 'ws-12345678-1234-1234-1234-123456789012'
})
```

## Required AWS Permissions

The agent requires the following AWS IAM permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aps:ListWorkspaces",
        "aps:DescribeWorkspace",
        "aps:GetMetricMetadata"
      ],
      "Resource": "*"
    }
  ]
}
```

## Environment Variables

- `AWS_REGION`: AWS region (default: us-east-1)
- `AWS_ACCESS_KEY_ID`: AWS access key ID
- `AWS_SECRET_ACCESS_KEY`: AWS secret access key
- `AWS_SESSION_TOKEN`: AWS session token (if using temporary credentials)

## Local Testing

The `test_local.py` script provides comprehensive testing:

```bash
python3 test_local.py
```

### Test Features

1. **Dependency Check**: Verifies all required packages
2. **SDK Availability**: Checks if Strands Agent SDK is installed
3. **AWS Credentials**: Validates AWS authentication
4. **Tool Testing**: Tests all available tools
5. **Multi-Region**: Tests different AWS regions
6. **Error Handling**: Validates error scenarios
7. **Performance**: Tests concurrent operations

### Sample Test Output

```
🧪 Prometheus Strands Agent with SDK - Local Testing
============================================================
📦 Checking dependencies...
   ✅ boto3
   ✅ botocore
   ✅ pydantic
🔍 Checking Strands Agent SDK availability...
   ✅ Strands Agent SDK is available
🔐 Checking AWS credentials...
   ✅ Found AWS credentials via boto3 session

🚀 Testing Prometheus Strands Agent with SDK locally...

📋 Initializing agent...

🔧 Available tools:
  - list_workspaces: List all Amazon Managed Prometheus workspaces in the specified region
  - get_workspace: Get detailed information about a specific Amazon Managed Prometheus workspace
  - query_metrics: Execute a PromQL query against an Amazon Managed Prometheus workspace
  - get_workspace_status: Get the current status of an Amazon Managed Prometheus workspace

🔍 Testing list_workspaces...
✅ Success: Found 2 workspaces in us-east-1
   Found 2 workspaces
   - ws-12345678-1234-1234-1234-123456789012 (ACTIVE)
     Alias: production-metrics
   - ws-87654321-4321-4321-4321-210987654321 (ACTIVE)
     Alias: development-metrics

✅ Local testing completed!

ℹ️  Test Summary:
   - Agent initialization: ✅
   - Tool registration: ✅
   - AWS API integration: ✅
   - Error handling: ✅
   - Multi-region support: ✅
   - Performance: ✅

🎉 Agent is ready for use!
```

## Integration with Strands

### SDK Integration

When the Strands Agent SDK is available, the agent:
- Inherits from `StrandsAgent` base class
- Uses official `Tool` and `ToolResult` classes
- Follows SDK patterns and conventions
- Integrates seamlessly with Strands infrastructure

### Fallback Mode

When the SDK is not available, the agent:
- Uses compatible fallback implementations
- Maintains the same API interface
- Provides full functionality for testing
- Shows clear warnings about SDK availability

### Tool Registration

```python
# Tools are registered using the SDK pattern
self.add_tool(Tool(
    name="list_workspaces",
    description="List all Amazon Managed Prometheus workspaces",
    parameters={...},
    handler=self._list_workspaces
))
```

### Result Format

All tools return standardized `ToolResult` objects:
```python
class ToolResult:
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    error: Optional[str] = None
```

## Architecture

### Core Components

- **PrometheusStrandsAgent**: Main agent class inheriting from StrandsAgent
- **AWS Integration**: Boto3-based Amazon Managed Prometheus client
- **Tool System**: SDK-compatible tool registration and execution
- **Error Handling**: Comprehensive error management
- **Async Support**: Full async/await implementation

### Design Patterns

- **Factory Pattern**: AWS client creation per region
- **Strategy Pattern**: Different query types (instant vs range)
- **Observer Pattern**: SDK integration with fallback
- **Command Pattern**: Tool execution system

## Performance Considerations

- **Client Caching**: AWS clients are cached per region
- **Async Operations**: All operations are non-blocking
- **Concurrent Execution**: Supports multiple simultaneous operations
- **Memory Efficient**: Minimal memory footprint
- **Fast Initialization**: Quick startup time

## Security

- **Credential Management**: Uses standard AWS credential chain
- **No Credential Storage**: Never stores credentials in code
- **Least Privilege**: Requires minimal AWS permissions
- **Input Validation**: Validates all input parameters
- **Error Sanitization**: Sanitizes error messages

## Error Handling

The agent provides comprehensive error handling:

1. **AWS API Errors**: Formatted AWS service errors
2. **Parameter Validation**: Required parameter checking
3. **Network Issues**: Connection and timeout handling
4. **Unknown Tools**: Graceful unknown tool handling
5. **Credential Issues**: Clear authentication error messages
6. **Region Validation**: Invalid region detection
7. **SDK Compatibility**: Fallback when SDK unavailable

## Troubleshooting

### Common Issues

1. **Strands Agent SDK Not Found**:
   ```
   ❌ Strands Agent SDK not found
   ```
   **Solution**: Install with `pip3 install strands-agent-sdk`

2. **AWS Credentials Not Found**:
   ```
   NoCredentialsError: Unable to locate credentials
   ```
   **Solution**: Configure AWS credentials using `aws configure`

3. **Permission Denied**:
   ```
   AccessDenied: User is not authorized to perform: aps:ListWorkspaces
   ```
   **Solution**: Add required IAM permissions

4. **Invalid Region**:
   ```
   InvalidParameterValue: Invalid region
   ```
   **Solution**: Use a valid AWS region

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Testing Without Workspaces

The agent works without Prometheus workspaces:
- Initializes successfully
- Returns empty workspace lists
- Shows appropriate messages for workspace operations

## File Structure

```
prometheus-strands-sdk-agent/
├── prometheus_agent.py       # Main agent implementation
├── test_local.py             # Comprehensive testing script
├── requirements.txt          # Python dependencies
├── README.md                # This documentation
└── .gitignore               # Git ignore rules
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues related to:
- **Amazon Managed Prometheus**: Check AWS documentation
- **Strands Agent SDK**: Visit https://strandsagents.com/latest/documentation/docs/
- **This Agent**: Run local tests and check logs first

## Changelog

### v1.0.0
- Initial release with Strands Agent SDK integration
- Full Amazon Managed Prometheus workspace support
- Comprehensive testing suite
- Multi-region support
- Fallback implementation for SDK compatibility