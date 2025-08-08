#!/usr/bin/env python3
"""
Prometheus Strands Agent for Amazon Managed Prometheus workspaces.

This agent provides tools to interact with Amazon Managed Prometheus (AMP) workspaces
using the official Strands Agent SDK.
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

try:
    from strands_agent_sdk import StrandsAgent, Tool, ToolResult
    SDK_AVAILABLE = True
except ImportError:
    # Fallback implementation if SDK is not available
    SDK_AVAILABLE = False
    from pydantic import BaseModel
    
    class ToolResult(BaseModel):
        success: bool
        data: Optional[Dict[str, Any]] = None
        message: Optional[str] = None
        error: Optional[str] = None
    
    class Tool:
        def __init__(self, name: str, description: str, parameters: Dict[str, Any], handler=None):
            self.name = name
            self.description = description
            self.parameters = parameters
            self.handler = handler
    
    class StrandsAgent:
        def __init__(self, name: str, description: str, version: str):
            self.name = name
            self.description = description
            self.version = version
            self.tools = []
        
        def add_tool(self, tool: Tool):
            self.tools.append(tool)
        
        async def run(self):
            pass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PrometheusStrandsAgent(StrandsAgent):
    """Strands agent for Amazon Managed Prometheus workspaces."""

    def __init__(self):
        """Initialize the Prometheus Strands agent."""
        super().__init__(
            name="prometheus-strands-agent",
            description="Strands agent for interacting with Amazon Managed Prometheus workspaces",
            version="1.0.0"
        )
        
        # Initialize AWS clients
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self._amp_clients: Dict[str, Any] = {}
        
        # Register tools
        self._register_tools()
        
        logger.info(f"Initialized {self.name} v{self.version}")
        if not SDK_AVAILABLE:
            logger.warning("Strands Agent SDK not available, using fallback implementation")

    def _get_amp_client(self, region: str = None) -> Any:
        """Get or create an AMP client for the specified region."""
        target_region = region or self.region
        
        if target_region not in self._amp_clients:
            try:
                self._amp_clients[target_region] = boto3.client(
                    'amp',
                    region_name=target_region
                )
                logger.info(f"Created AMP client for region: {target_region}")
            except NoCredentialsError:
                logger.error("AWS credentials not found. Please configure your credentials.")
                raise
            except Exception as e:
                logger.error(f"Failed to create AMP client: {e}")
                raise
                
        return self._amp_clients[target_region]

    def _register_tools(self) -> None:
        """Register all available tools."""
        
        # Tool to list workspaces
        self.add_tool(Tool(
            name="list_workspaces",
            description="List all Amazon Managed Prometheus workspaces in the specified region",
            parameters={
                "type": "object",
                "properties": {
                    "region": {
                        "type": "string",
                        "description": "AWS region to query (default: us-east-1)",
                        "default": "us-east-1"
                    }
                }
            },
            handler=self._list_workspaces
        ))

        # Tool to get workspace details
        self.add_tool(Tool(
            name="get_workspace",
            description="Get detailed information about a specific Amazon Managed Prometheus workspace",
            parameters={
                "type": "object",
                "properties": {
                    "workspace_id": {
                        "type": "string",
                        "description": "The ID of the workspace to retrieve"
                    },
                    "region": {
                        "type": "string",
                        "description": "AWS region where the workspace is located (default: us-east-1)",
                        "default": "us-east-1"
                    }
                },
                "required": ["workspace_id"]
            },
            handler=self._get_workspace
        ))

        # Tool to query metrics
        self.add_tool(Tool(
            name="query_metrics",
            description="Execute a PromQL query against an Amazon Managed Prometheus workspace",
            parameters={
                "type": "object",
                "properties": {
                    "workspace_id": {
                        "type": "string",
                        "description": "The ID of the workspace to query"
                    },
                    "query": {
                        "type": "string",
                        "description": "PromQL query string"
                    },
                    "region": {
                        "type": "string",
                        "description": "AWS region where the workspace is located (default: us-east-1)",
                        "default": "us-east-1"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time for range queries (RFC3339 format)"
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End time for range queries (RFC3339 format)"
                    },
                    "step": {
                        "type": "string",
                        "description": "Query resolution step for range queries (e.g., '15s', '1m')"
                    }
                },
                "required": ["workspace_id", "query"]
            },
            handler=self._query_metrics
        ))

        # Tool to get workspace status
        self.add_tool(Tool(
            name="get_workspace_status",
            description="Get the current status of an Amazon Managed Prometheus workspace",
            parameters={
                "type": "object",
                "properties": {
                    "workspace_id": {
                        "type": "string",
                        "description": "The ID of the workspace"
                    },
                    "region": {
                        "type": "string",
                        "description": "AWS region where the workspace is located (default: us-east-1)",
                        "default": "us-east-1"
                    }
                },
                "required": ["workspace_id"]
            },
            handler=self._get_workspace_status
        ))

    async def _list_workspaces(self, **kwargs) -> ToolResult:
        """List all Prometheus workspaces in the specified region."""
        try:
            region = kwargs.get('region', self.region)
            logger.info(f"Listing workspaces in region: {region}")
            
            amp_client = self._get_amp_client(region)
            response = amp_client.list_workspaces()
            
            workspaces = []
            for workspace in response.get('workspaces', []):
                workspaces.append({
                    'workspaceId': workspace.get('workspaceId'),
                    'alias': workspace.get('alias'),
                    'status': workspace.get('status'),
                    'createdAt': workspace.get('createdAt').isoformat() if workspace.get('createdAt') else None,
                    'prometheusEndpoint': workspace.get('prometheusEndpoint')
                })
            
            result = {
                'workspaces': workspaces,
                'count': len(workspaces),
                'region': region
            }
            
            return ToolResult(
                success=True,
                data=result,
                message=f"Found {len(workspaces)} workspaces in {region}"
            )
            
        except ClientError as e:
            error_msg = f"AWS API error: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )
        except Exception as e:
            error_msg = f"Failed to list workspaces: {str(e)}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )

    async def _get_workspace(self, **kwargs) -> ToolResult:
        """Get detailed information about a specific workspace."""
        try:
            workspace_id = kwargs.get('workspace_id')
            region = kwargs.get('region', self.region)
            
            if not workspace_id:
                return ToolResult(
                    success=False,
                    error="workspace_id is required"
                )
            
            logger.info(f"Getting workspace {workspace_id} in region: {region}")
            
            amp_client = self._get_amp_client(region)
            response = amp_client.describe_workspace(workspaceId=workspace_id)
            
            workspace = response.get('workspace', {})
            result = {
                'workspace': {
                    'workspaceId': workspace.get('workspaceId'),
                    'alias': workspace.get('alias'),
                    'status': workspace.get('status'),
                    'statusReason': workspace.get('statusReason'),
                    'createdAt': workspace.get('createdAt').isoformat() if workspace.get('createdAt') else None,
                    'prometheusEndpoint': workspace.get('prometheusEndpoint'),
                    'tags': workspace.get('tags', {})
                }
            }
            
            return ToolResult(
                success=True,
                data=result,
                message=f"Retrieved workspace {workspace_id}"
            )
            
        except ClientError as e:
            error_msg = f"AWS API error: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )
        except Exception as e:
            error_msg = f"Failed to get workspace: {str(e)}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )

    async def _query_metrics(self, **kwargs) -> ToolResult:
        """Prepare a PromQL query against a workspace."""
        try:
            workspace_id = kwargs.get('workspace_id')
            query = kwargs.get('query')
            region = kwargs.get('region', self.region)
            start_time = kwargs.get('start_time')
            end_time = kwargs.get('end_time')
            step = kwargs.get('step')
            
            if not workspace_id or not query:
                return ToolResult(
                    success=False,
                    error="workspace_id and query are required"
                )
            
            logger.info(f"Preparing query for workspace {workspace_id}")
            
            # Get workspace details to get the endpoint
            amp_client = self._get_amp_client(region)
            workspace_response = amp_client.describe_workspace(workspaceId=workspace_id)
            
            workspace = workspace_response.get('workspace', {})
            prometheus_endpoint = workspace.get('prometheusEndpoint')
            
            if not prometheus_endpoint:
                return ToolResult(
                    success=False,
                    error="Prometheus endpoint not found for workspace"
                )
            
            # Prepare query parameters
            query_params = {'query': query}
            
            if start_time and end_time:
                query_params.update({
                    'start': start_time,
                    'end': end_time
                })
                if step:
                    query_params['step'] = step
            
            # Determine endpoint based on query type
            endpoint_type = 'query_range' if start_time and end_time else 'query'
            url = f"{prometheus_endpoint}/api/v1/{endpoint_type}"
            
            result = {
                'message': 'Query prepared successfully',
                'workspaceId': workspace_id,
                'query': query,
                'endpoint': url,
                'parameters': query_params,
                'note': 'To execute this query, you would need proper AWS SigV4 authentication to call the Prometheus API endpoint'
            }
            
            return ToolResult(
                success=True,
                data=result,
                message="Query prepared successfully"
            )
            
        except ClientError as e:
            error_msg = f"AWS API error: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )
        except Exception as e:
            error_msg = f"Failed to prepare query: {str(e)}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )

    async def _get_workspace_status(self, **kwargs) -> ToolResult:
        """Get the current status of a workspace."""
        try:
            workspace_id = kwargs.get('workspace_id')
            region = kwargs.get('region', self.region)
            
            if not workspace_id:
                return ToolResult(
                    success=False,
                    error="workspace_id is required"
                )
            
            logger.info(f"Getting status for workspace {workspace_id}")
            
            amp_client = self._get_amp_client(region)
            response = amp_client.describe_workspace(workspaceId=workspace_id)
            
            workspace = response.get('workspace', {})
            result = {
                'workspaceId': workspace_id,
                'status': workspace.get('status'),
                'statusReason': workspace.get('statusReason'),
                'createdAt': workspace.get('createdAt').isoformat() if workspace.get('createdAt') else None,
                'prometheusEndpoint': workspace.get('prometheusEndpoint')
            }
            
            return ToolResult(
                success=True,
                data=result,
                message=f"Retrieved status for workspace {workspace_id}"
            )
            
        except ClientError as e:
            error_msg = f"AWS API error: {e.response['Error']['Message']}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )
        except Exception as e:
            error_msg = f"Failed to get workspace status: {str(e)}"
            logger.error(error_msg)
            return ToolResult(
                success=False,
                error=error_msg
            )

    def get_tools_info(self) -> List[Dict[str, Any]]:
        """Get information about available tools."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
            for tool in self.tools
        ]

    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> ToolResult:
        """Execute a tool with the given parameters."""
        try:
            # Find the tool
            tool = next((t for t in self.tools if t.name == tool_name), None)
            if not tool:
                return ToolResult(
                    success=False,
                    error=f"Unknown tool: {tool_name}"
                )
            
            # Execute the tool handler
            if tool.handler:
                result = await tool.handler(**parameters)
                return result
            else:
                return ToolResult(
                    success=False,
                    error=f"No handler found for tool: {tool_name}"
                )
                
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )

    async def run(self):
        """Run the agent in interactive mode."""
        print(f"🚀 {self.name} v{self.version}")
        print(f"📝 {self.description}")
        print(f"🌍 Default region: {self.region}")
        print(f"🔧 SDK Available: {'Yes' if SDK_AVAILABLE else 'No (using fallback)'}")
        
        # List available tools
        tools = self.get_tools_info()
        print(f"\n🔧 Available tools ({len(tools)}):")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description']}")
        
        print(f"\n✅ Agent initialized successfully!")
        print("💡 Agent is ready to receive tool execution requests")
        
        # If SDK is available, use its run method
        if SDK_AVAILABLE:
            await super().run()
        else:
            # Keep the agent running
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Agent stopped by user")


def main():
    """Main entry point for the agent."""
    try:
        logger.info("Starting Prometheus Strands Agent...")
        agent = PrometheusStrandsAgent()
        
        # Run the agent
        asyncio.run(agent.run())
        
    except KeyboardInterrupt:
        logger.info("Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()