"""
Configuration management for JIRA-OpenAI POC.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for managing environment variables and settings."""
    
    def __init__(self):
        """Initialize configuration with environment variables."""
        # JIRA Configuration
        self.jira_server = os.getenv('JIRA_SERVER')
        self.jira_email = os.getenv('JIRA_EMAIL')
        self.jira_api_token = os.getenv('JIRA_API_TOKEN')
        self.jira_project_key = os.getenv('JIRA_PROJECT_KEY')
        
        # OpenAI Configuration
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.openai_model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
        
        # Analysis Configuration
        self.max_issues_to_analyze = int(os.getenv('MAX_ISSUES_TO_ANALYZE', '10'))
        self.analysis_type = os.getenv('ANALYSIS_TYPE', 'summary')
    
    def validate(self) -> bool:
        """
        Validate that all required configuration values are present.
        
        Returns:
            bool: True if all required values are present, False otherwise.
        """
        required_fields = [
            ('JIRA_SERVER', self.jira_server),
            ('JIRA_EMAIL', self.jira_email),
            ('JIRA_API_TOKEN', self.jira_api_token),
            ('JIRA_PROJECT_KEY', self.jira_project_key),
            ('OPENAI_API_KEY', self.openai_api_key),
        ]
        
        missing_fields = []
        for field_name, field_value in required_fields:
            if not field_value:
                missing_fields.append(field_name)
        
        if missing_fields:
            print(f"Missing required environment variables: {', '.join(missing_fields)}")
            print("Please check your .env file and ensure all required values are set.")
            return False
        
        return True
    
    def __str__(self) -> str:
        """Return a string representation of the configuration (without sensitive data)."""
        return f"""Configuration:
  JIRA Server: {self.jira_server}
  JIRA Email: {self.jira_email}
  JIRA Project: {self.jira_project_key}
  OpenAI Model: {self.openai_model}
  Max Issues: {self.max_issues_to_analyze}
  Analysis Type: {self.analysis_type}"""


# Global configuration instance
config = Config()
