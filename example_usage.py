#!/usr/bin/env python3
"""
Example usage of the Prometheus Strands Agent.

This script demonstrates how to use the agent programmatically.
"""

import asyncio
import json
import logging
from prometheus_agent import PrometheusStrandsAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def example_usage():
    """Demonstrate various ways to use the Prometheus Strands Agent."""
    
    print("🚀 Prometheus Strands Agent - Example Usage\n")
    
    # Initialize the agent
    agent = PrometheusStrandsAgent()
    
    # Example 1: List all workspaces in default region
    print("📋 Example 1: List workspaces in default region")
    result = await agent.execute_tool('list_workspaces', {})
    if result.success:
        workspaces = result.data.get('workspaces', [])
        print(f"Found {len(workspaces)} workspaces:")
        for ws in workspaces:
            print(f"  - {ws['workspaceId']} ({ws['status']})")
            if ws.get('alias'):
                print(f"    Alias: {ws['alias']}")
    else:
        print(f"Error: {result.error}")
    
    print()
    
    # Example 2: List workspaces in multiple regions
    print("🌍 Example 2: List workspaces across multiple regions")
    regions = ['us-east-1', 'us-west-2', 'eu-west-1']
    
    for region in regions:
        result = await agent.execute_tool('list_workspaces', {'region': region})
        if result.success:
            count = len(result.data.get('workspaces', []))
            print(f"  {region}: {count} workspaces")
        else:
            print(f"  {region}: Error - {result.error}")
    
    print()
    
    # Example 3: Get detailed workspace information
    print("📊 Example 3: Get detailed workspace information")
    
    # First get a workspace ID
    list_result = await agent.execute_tool('list_workspaces', {'region': 'us-east-1'})
    if list_result.success and list_result.data:
        workspaces = list_result.data.get('workspaces', [])
        if workspaces:
            workspace_id = workspaces[0]['workspaceId']
            print(f"Getting details for workspace: {workspace_id}")
            
            result = await agent.execute_tool('get_workspace', {
                'workspace_id': workspace_id,
                'region': 'us-east-1'
            })
            
            if result.success:
                workspace = result.data['workspace']
                print(f"  Status: {workspace['status']}")
                print(f"  Created: {workspace['createdAt']}")
                print(f"  Endpoint: {workspace['prometheusEndpoint']}")
                if workspace.get('tags'):
                    print(f"  Tags: {json.dumps(workspace['tags'], indent=4)}")
            else:
                print(f"  Error: {result.error}")
        else:
            print("  No workspaces found to demonstrate with")
    
    print()
    
    # Example 4: Prepare different types of queries
    print("📈 Example 4: Prepare PromQL queries")
    
    # Get a workspace for demonstration
    list_result = await agent.execute_tool('list_workspaces', {'region': 'us-east-1'})
    if list_result.success and list_result.data:
        workspaces = list_result.data.get('workspaces', [])
        if workspaces:
            workspace_id = workspaces[0]['workspaceId']
            
            # Instant query
            print("  Instant query example:")
            result = await agent.execute_tool('query_metrics', {
                'workspace_id': workspace_id,
                'query': 'up',
                'region': 'us-east-1'
            })
            
            if result.success:
                print(f"    Query: {result.data['query']}")
                print(f"    Endpoint: {result.data['endpoint']}")
            
            # Range query
            print("  Range query example:")
            result = await agent.execute_tool('query_metrics', {
                'workspace_id': workspace_id,
                'query': 'rate(cpu_usage_total[5m])',
                'region': 'us-east-1',
                'start_time': '2024-01-01T00:00:00Z',
                'end_time': '2024-01-01T01:00:00Z',
                'step': '30s'
            })
            
            if result.success:
                print(f"    Query: {result.data['query']}")
                print(f"    Endpoint: {result.data['endpoint']}")
                print(f"    Parameters: {json.dumps(result.data['parameters'], indent=6)}")
    
    print()
    
    # Example 5: Concurrent operations
    print("⚡ Example 5: Concurrent operations")
    
    # Create multiple tasks
    tasks = []
    regions = ['us-east-1', 'us-west-2', 'eu-west-1']
    
    for region in regions:
        task = agent.execute_tool('list_workspaces', {'region': region})
        tasks.append(task)
    
    # Execute all tasks concurrently
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    print("  Concurrent results:")
    for i, result in enumerate(results):
        region = regions[i]
        if isinstance(result, Exception):
            print(f"    {region}: Exception - {result}")
        elif result.success:
            count = len(result.data.get('workspaces', []))
            print(f"    {region}: {count} workspaces")
        else:
            print(f"    {region}: Error - {result.error}")
    
    print()
    
    # Example 6: Error handling demonstration
    print("🚨 Example 6: Error handling")
    
    # Test with invalid workspace ID
    result = await agent.execute_tool('get_workspace', {
        'workspace_id': 'invalid-workspace-id',
        'region': 'us-east-1'
    })
    
    if not result.success:
        print(f"  Expected error for invalid workspace: {result.error}")
    
    # Test with missing parameters
    result = await agent.execute_tool('query_metrics', {
        'workspace_id': 'some-id'
        # Missing 'query' parameter
    })
    
    if not result.success:
        print(f"  Expected error for missing parameter: {result.error}")
    
    print()
    
    # Example 7: Tool information
    print("🔧 Example 7: Available tools information")
    tools = agent.get_tools_info()
    
    for tool in tools:
        print(f"  Tool: {tool['name']}")
        print(f"    Description: {tool['description']}")
        required_params = tool['parameters'].get('required', [])
        if required_params:
            print(f"    Required parameters: {', '.join(required_params)}")
        print()
    
    print("✅ Example usage completed!")


async def monitoring_example():
    """Example of using the agent for monitoring purposes."""
    
    print("📊 Monitoring Example: Check workspace health across regions\n")
    
    agent = PrometheusStrandsAgent()
    regions = ['us-east-1', 'us-west-2', 'eu-west-1', 'ap-southeast-1']
    
    total_workspaces = 0
    active_workspaces = 0
    
    for region in regions:
        print(f"Checking region: {region}")
        
        result = await agent.execute_tool('list_workspaces', {'region': region})
        
        if result.success:
            workspaces = result.data.get('workspaces', [])
            region_total = len(workspaces)
            region_active = sum(1 for ws in workspaces if ws.get('status', {}).get('statusCode') == 'ACTIVE')
            
            total_workspaces += region_total
            active_workspaces += region_active
            
            print(f"  Total: {region_total}, Active: {region_active}")
            
            # Check each workspace status
            for workspace in workspaces:
                status_result = await agent.execute_tool('get_workspace_status', {
                    'workspace_id': workspace['workspaceId'],
                    'region': region
                })
                
                if status_result.success:
                    status = status_result.data.get('status', {}).get('statusCode', 'UNKNOWN')
                    alias = workspace.get('alias', 'No alias')
                    print(f"    - {alias}: {status}")
        else:
            print(f"  Error: {result.error}")
        
        print()
    
    print(f"📈 Summary: {active_workspaces}/{total_workspaces} workspaces are active")


def main():
    """Main entry point for examples."""
    print("🧪 Prometheus Strands Agent - Examples\n")
    
    try:
        # Run basic usage examples
        asyncio.run(example_usage())
        
        print("\n" + "="*60 + "\n")
        
        # Run monitoring example
        asyncio.run(monitoring_example())
        
    except KeyboardInterrupt:
        print("\n🛑 Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ Examples failed: {e}")
        logger.exception("Examples failed")


if __name__ == "__main__":
    main()