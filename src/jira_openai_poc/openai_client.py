"""
OpenAI client for analyzing JIRA data.
"""

from typing import List, Dict, Any, Optional
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class OpenAIClient:
    """Client for interacting with OpenAI API to analyze JIRA data."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key
            model: Model to use for analysis (default: gpt-3.5-turbo)
        """
        self.api_key = api_key
        self.model = model
        self.client = OpenAI(api_key=api_key)
    
    def analyze_project_summary(self, project_info: Dict[str, Any], issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a comprehensive analysis of the JIRA project.
        
        Args:
            project_info: Project information dictionary
            issues: List of issue dictionaries
            
        Returns:
            Dictionary containing the analysis results.
        """
        try:
            # Prepare the data for analysis
            analysis_data = {
                'project': project_info,
                'total_issues': len(issues),
                'issues': issues
            }
            
            # Create the prompt
            prompt = self._create_analysis_prompt(analysis_data)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a project management analyst specializing in JIRA data analysis. Provide clear, actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.3
            )
            
            analysis_result = response.choices[0].message.content
            
            # Parse and structure the response
            return {
                'analysis_type': 'project_summary',
                'model_used': self.model,
                'project_key': project_info.get('key', 'Unknown'),
                'total_issues_analyzed': len(issues),
                'analysis': analysis_result,
                'metadata': {
                    'tokens_used': response.usage.total_tokens if response.usage else 0,
                    'model': self.model
                }
            }
            
        except Exception as e:
            logger.error(f"Error during OpenAI analysis: {e}")
            raise
    
    def analyze_issue_patterns(self, issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze patterns in JIRA issues.
        
        Args:
            issues: List of issue dictionaries
            
        Returns:
            Dictionary containing pattern analysis results.
        """
        try:
            # Create a focused prompt for pattern analysis
            prompt = self._create_pattern_analysis_prompt(issues)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data analyst specializing in identifying patterns in project management data. Focus on trends, bottlenecks, and actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.2
            )
            
            analysis_result = response.choices[0].message.content
            
            return {
                'analysis_type': 'pattern_analysis',
                'model_used': self.model,
                'total_issues_analyzed': len(issues),
                'analysis': analysis_result,
                'metadata': {
                    'tokens_used': response.usage.total_tokens if response.usage else 0,
                    'model': self.model
                }
            }
            
        except Exception as e:
            logger.error(f"Error during pattern analysis: {e}")
            raise
    
    def _create_analysis_prompt(self, data: Dict[str, Any]) -> str:
        """Create a comprehensive analysis prompt."""
        project = data['project']
        issues = data['issues']
        
        # Summarize issue data for the prompt
        issue_summary = []
        for issue in issues[:10]:  # Limit to first 10 issues to avoid token limits
            summary = f"- {issue['key']}: {issue['summary']} (Status: {issue['status']}, Priority: {issue['priority']}, Type: {issue['issue_type']})"
            if issue['description']:
                summary += f" - Description: {issue['description'][:100]}..."
            issue_summary.append(summary)
        
        prompt = f"""
Please analyze the following JIRA project data and provide insights:

PROJECT INFORMATION:
- Name: {project.get('name', 'Unknown')}
- Key: {project.get('key', 'Unknown')}
- Description: {project.get('description', 'No description')}
- Project Lead: {project.get('lead', 'Unknown')}

ISSUES OVERVIEW:
Total Issues: {len(issues)}

SAMPLE ISSUES:
{chr(10).join(issue_summary)}

Please provide:
1. Overall project health assessment
2. Issue distribution analysis (by status, priority, type)
3. Potential bottlenecks or concerns
4. Recommendations for improvement
5. Key trends or patterns observed

Format your response in clear sections with actionable insights.
"""
        return prompt
    
    def _create_pattern_analysis_prompt(self, issues: List[Dict[str, Any]]) -> str:
        """Create a pattern analysis prompt."""
        # Aggregate data for pattern analysis
        statuses = {}
        priorities = {}
        types = {}
        assignees = {}
        
        for issue in issues:
            statuses[issue['status']] = statuses.get(issue['status'], 0) + 1
            priorities[issue['priority']] = priorities.get(issue['priority'], 0) + 1
            types[issue['issue_type']] = types.get(issue['issue_type'], 0) + 1
            assignees[issue['assignee']] = assignees.get(issue['assignee'], 0) + 1
        
        prompt = f"""
Analyze the following JIRA issue patterns and identify trends:

ISSUE STATISTICS:
Total Issues: {len(issues)}

Status Distribution:
{json.dumps(statuses, indent=2)}

Priority Distribution:
{json.dumps(priorities, indent=2)}

Issue Type Distribution:
{json.dumps(types, indent=2)}

Assignee Workload:
{json.dumps(assignees, indent=2)}

Please identify:
1. Workflow bottlenecks (status distribution issues)
2. Priority management patterns
3. Workload distribution concerns
4. Issue type trends
5. Recommendations for process improvement

Provide specific, actionable insights based on these patterns.
"""
        return prompt
