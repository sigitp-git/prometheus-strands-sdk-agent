#!/usr/bin/env python3
"""
Configuration module for the Prometheus Strands Agent.

This module provides configuration management for the agent.
"""

import os
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class AgentConfig:
    """Configuration class for the Prometheus Strands Agent."""
    
    # Agent settings
    name: str = "prometheus-strands-agent"
    version: str = "1.0.0"
    description: str = "Strands agent for interacting with Amazon Managed Prometheus workspaces"
    
    # AWS settings
    default_region: str = "us-east-1"
    supported_regions: List[str] = None
    
    # Logging settings
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Performance settings
    max_concurrent_requests: int = 10
    request_timeout: int = 30
    
    # Tool settings
    enable_all_tools: bool = True
    disabled_tools: List[str] = None
    
    def __post_init__(self):
        """Initialize default values after object creation."""
        if self.supported_regions is None:
            self.supported_regions = [
                "us-east-1", "us-east-2", "us-west-1", "us-west-2",
                "eu-west-1", "eu-west-2", "eu-west-3", "eu-central-1",
                "ap-southeast-1", "ap-southeast-2", "ap-northeast-1",
                "ap-northeast-2", "ap-south-1", "ca-central-1",
                "sa-east-1"
            ]
        
        if self.disabled_tools is None:
            self.disabled_tools = []
    
    @classmethod
    def from_environment(cls) -> 'AgentConfig':
        """Create configuration from environment variables."""
        return cls(
            name=os.getenv('AGENT_NAME', cls.name),
            version=os.getenv('AGENT_VERSION', cls.version),
            description=os.getenv('AGENT_DESCRIPTION', cls.description),
            default_region=os.getenv('AWS_REGION', cls.default_region),
            log_level=os.getenv('LOG_LEVEL', cls.log_level),
            max_concurrent_requests=int(os.getenv('MAX_CONCURRENT_REQUESTS', cls.max_concurrent_requests)),
            request_timeout=int(os.getenv('REQUEST_TIMEOUT', cls.request_timeout)),
            enable_all_tools=os.getenv('ENABLE_ALL_TOOLS', 'true').lower() == 'true',
            disabled_tools=os.getenv('DISABLED_TOOLS', '').split(',') if os.getenv('DISABLED_TOOLS') else []
        )
    
    def to_dict(self) -> Dict:
        """Convert configuration to dictionary."""
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'default_region': self.default_region,
            'supported_regions': self.supported_regions,
            'log_level': self.log_level,
            'log_format': self.log_format,
            'max_concurrent_requests': self.max_concurrent_requests,
            'request_timeout': self.request_timeout,
            'enable_all_tools': self.enable_all_tools,
            'disabled_tools': self.disabled_tools
        }
    
    def is_tool_enabled(self, tool_name: str) -> bool:
        """Check if a tool is enabled."""
        if not self.enable_all_tools:
            return False
        return tool_name not in self.disabled_tools
    
    def is_region_supported(self, region: str) -> bool:
        """Check if a region is supported."""
        return region in self.supported_regions


# Default configuration instance
default_config = AgentConfig()


def get_config() -> AgentConfig:
    """Get the current configuration."""
    return AgentConfig.from_environment()


def validate_config(config: AgentConfig) -> List[str]:
    """Validate configuration and return list of issues."""
    issues = []
    
    # Validate AWS region
    if not config.default_region:
        issues.append("Default AWS region is not set")
    
    # Validate log level
    valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    if config.log_level.upper() not in valid_log_levels:
        issues.append(f"Invalid log level: {config.log_level}")
    
    # Validate performance settings
    if config.max_concurrent_requests <= 0:
        issues.append("Max concurrent requests must be positive")
    
    if config.request_timeout <= 0:
        issues.append("Request timeout must be positive")
    
    # Validate tool settings
    if config.disabled_tools:
        available_tools = ['list_workspaces', 'get_workspace', 'query_metrics', 'get_workspace_status']
        for tool in config.disabled_tools:
            if tool not in available_tools:
                issues.append(f"Unknown tool in disabled list: {tool}")
    
    return issues


def print_config(config: AgentConfig) -> None:
    """Print configuration in a readable format."""
    print("🔧 Agent Configuration:")
    print(f"  Name: {config.name}")
    print(f"  Version: {config.version}")
    print(f"  Description: {config.description}")
    print(f"  Default Region: {config.default_region}")
    print(f"  Supported Regions: {len(config.supported_regions)} regions")
    print(f"  Log Level: {config.log_level}")
    print(f"  Max Concurrent Requests: {config.max_concurrent_requests}")
    print(f"  Request Timeout: {config.request_timeout}s")
    print(f"  All Tools Enabled: {config.enable_all_tools}")
    if config.disabled_tools:
        print(f"  Disabled Tools: {', '.join(config.disabled_tools)}")


if __name__ == "__main__":
    # Test configuration
    config = get_config()
    print_config(config)
    
    issues = validate_config(config)
    if issues:
        print("\n❌ Configuration Issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n✅ Configuration is valid")