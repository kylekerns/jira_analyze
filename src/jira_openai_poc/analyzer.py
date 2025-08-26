"""
Main analyzer class that orchestrates JIRA data fetching and OpenAI analysis.
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

from .config import config
from .jira_client import JiraClient
from .openai_client import OpenAIClient

logger = logging.getLogger(__name__)


class JiraOpenAIAnalyzer:
    """Main analyzer class for JIRA-OpenAI integration."""
    
    def __init__(self):
        """Initialize the analyzer with configuration."""
        self.config = config
        self.jira_client = None
        self.openai_client = None
        
    def initialize(self) -> bool:
        """
        Initialize JIRA and OpenAI clients.
        
        Returns:
            bool: True if initialization successful, False otherwise.
        """
        # Validate configuration
        if not self.config.validate():
            return False
        
        # Initialize JIRA client
        try:
            self.jira_client = JiraClient(
                server=self.config.jira_server,
                email=self.config.jira_email,
                api_token=self.config.jira_api_token
            )
            
            if not self.jira_client.connect():
                logger.error("Failed to connect to JIRA")
                return False
                
        except Exception as e:
            logger.error(f"Error initializing JIRA client: {e}")
            return False
        
        # Initialize OpenAI client
        try:
            self.openai_client = OpenAIClient(
                api_key=self.config.openai_api_key,
                model=self.config.openai_model
            )
        except Exception as e:
            logger.error(f"Error initializing OpenAI client: {e}")
            return False
        
        logger.info("Successfully initialized JIRA and OpenAI clients")
        return True
    
    def run_analysis(self, analysis_type: str = "summary") -> Dict[str, Any]:
        """
        Run the complete analysis workflow.
        
        Args:
            analysis_type: Type of analysis to perform ('summary' or 'patterns')
            
        Returns:
            Dictionary containing the complete analysis results.
        """
        if not self.jira_client or not self.openai_client:
            raise RuntimeError("Clients not initialized. Call initialize() first.")
        
        logger.info(f"Starting {analysis_type} analysis for project {self.config.jira_project_key}")
        
        try:
            # Step 1: Fetch project information
            logger.info("Fetching project information...")
            project_info = self.jira_client.get_project_info(self.config.jira_project_key)
            
            # Step 2: Fetch project issues
            logger.info(f"Fetching up to {self.config.max_issues_to_analyze} issues...")
            issues = self.jira_client.get_project_issues(
                project_key=self.config.jira_project_key,
                max_results=self.config.max_issues_to_analyze
            )
            
            if not issues:
                logger.warning("No issues found in the project")
                return {
                    'status': 'warning',
                    'message': 'No issues found in the project',
                    'project_info': project_info,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Step 3: Perform OpenAI analysis
            logger.info(f"Analyzing data with OpenAI ({analysis_type} analysis)...")
            if analysis_type == "patterns":
                analysis_result = self.openai_client.analyze_issue_patterns(issues)
            else:
                analysis_result = self.openai_client.analyze_project_summary(project_info, issues)
            
            # Step 4: Compile final results
            final_result = {
                'status': 'success',
                'timestamp': datetime.now().isoformat(),
                'project_info': project_info,
                'data_summary': {
                    'total_issues_fetched': len(issues),
                    'issues_analyzed': len(issues),
                    'analysis_type': analysis_type
                },
                'openai_analysis': analysis_result,
                'raw_data': {
                    'issues': issues  # Include raw data for reference
                }
            }
            
            logger.info("Analysis completed successfully")
            return final_result
            
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            return {
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def save_results(self, results: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Save analysis results to a JSON file.
        
        Args:
            results: Analysis results dictionary
            filename: Optional filename (auto-generated if not provided)
            
        Returns:
            str: Path to the saved file.
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_key = results.get('project_info', {}).get('key', 'unknown')
            analysis_type = results.get('data_summary', {}).get('analysis_type', 'analysis')
            filename = f"jira_analysis_{project_key}_{analysis_type}_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Results saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
            raise
    
    def print_summary(self, results: Dict[str, Any]) -> None:
        """
        Print a formatted summary of the analysis results.
        
        Args:
            results: Analysis results dictionary
        """
        print("\n" + "="*80)
        print("JIRA-OPENAI ANALYSIS RESULTS")
        print("="*80)
        
        if results.get('status') != 'success':
            print(f"Status: {results.get('status', 'unknown')}")
            print(f"Message: {results.get('message', 'No message')}")
            return
        
        # Project information
        project_info = results.get('project_info', {})
        print(f"\nProject: {project_info.get('name', 'Unknown')} ({project_info.get('key', 'Unknown')})")
        print(f"Lead: {project_info.get('lead', 'Unknown')}")
        print(f"URL: {project_info.get('url', 'N/A')}")
        
        # Data summary
        data_summary = results.get('data_summary', {})
        print(f"\nData Summary:")
        print(f"  - Issues Analyzed: {data_summary.get('issues_analyzed', 0)}")
        print(f"  - Analysis Type: {data_summary.get('analysis_type', 'unknown')}")
        
        # OpenAI analysis
        openai_analysis = results.get('openai_analysis', {})
        print(f"\nOpenAI Analysis:")
        print(f"  - Model Used: {openai_analysis.get('model_used', 'unknown')}")
        print(f"  - Tokens Used: {openai_analysis.get('metadata', {}).get('tokens_used', 0)}")
        
        print(f"\nAnalysis Results:")
        print("-" * 40)
        analysis_text = openai_analysis.get('analysis', 'No analysis available')
        print(analysis_text)
        
        print("\n" + "="*80)
