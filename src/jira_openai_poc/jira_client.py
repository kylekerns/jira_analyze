"""
JIRA client for fetching project data.
"""

from typing import List, Dict, Any, Optional
from jira import JIRA
from jira.exceptions import JIRAError
import logging

logger = logging.getLogger(__name__)


class JiraClient:
    """Client for interacting with JIRA API."""
    
    def __init__(self, server: str, email: str, api_token: str):
        """
        Initialize JIRA client.
        
        Args:
            server: JIRA server URL
            email: User email for authentication
            api_token: API token for authentication
        """
        self.server = server
        self.email = email
        self.api_token = api_token
        self._client = None
    
    def connect(self) -> bool:
        """
        Establish connection to JIRA.
        
        Returns:
            bool: True if connection successful, False otherwise.
        """
        try:
            self._client = JIRA(
                server=self.server,
                basic_auth=(self.email, self.api_token)
            )
            # Test connection by getting server info
            server_info = self._client.server_info()
            logger.info(f"Connected to JIRA server: {server_info.get('serverTitle', 'Unknown')}")
            return True
        except JIRAError as e:
            logger.error(f"Failed to connect to JIRA: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error connecting to JIRA: {e}")
            return False
    
    def get_project_issues(self, project_key: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch issues from a JIRA project.
        
        Args:
            project_key: The project key (e.g., 'PROJ')
            max_results: Maximum number of issues to fetch
            
        Returns:
            List of issue dictionaries with relevant data.
        """
        if not self._client:
            raise RuntimeError("JIRA client not connected. Call connect() first.")
        
        try:
            # Search for issues in the project
            jql = f'project = {project_key} ORDER BY created DESC'
            issues = self._client.search_issues(jql, maxResults=max_results, expand='changelog')
            
            issue_data = []
            for issue in issues:
                issue_dict = {
                    'key': issue.key,
                    'summary': issue.fields.summary,
                    'description': getattr(issue.fields, 'description', '') or '',
                    'status': issue.fields.status.name,
                    'priority': getattr(issue.fields.priority, 'name', 'None') if issue.fields.priority else 'None',
                    'assignee': issue.fields.assignee.displayName if issue.fields.assignee else 'Unassigned',
                    'reporter': issue.fields.reporter.displayName if issue.fields.reporter else 'Unknown',
                    'created': str(issue.fields.created),
                    'updated': str(issue.fields.updated),
                    'issue_type': issue.fields.issuetype.name,
                    'labels': issue.fields.labels or [],
                    'components': [comp.name for comp in issue.fields.components] if issue.fields.components else [],
                }
                
                # Get comments
                comments = []
                if hasattr(issue.fields, 'comment') and issue.fields.comment.comments:
                    for comment in issue.fields.comment.comments[-3:]:  # Last 3 comments
                        comments.append({
                            'author': comment.author.displayName,
                            'body': comment.body,
                            'created': str(comment.created)
                        })
                issue_dict['comments'] = comments
                
                issue_data.append(issue_dict)
            
            logger.info(f"Fetched {len(issue_data)} issues from project {project_key}")
            return issue_data
            
        except JIRAError as e:
            logger.error(f"Error fetching issues from project {project_key}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching issues: {e}")
            raise
    
    def get_project_info(self, project_key: str) -> Dict[str, Any]:
        """
        Get basic information about a JIRA project.
        
        Args:
            project_key: The project key
            
        Returns:
            Dictionary with project information.
        """
        if not self._client:
            raise RuntimeError("JIRA client not connected. Call connect() first.")
        
        try:
            project = self._client.project(project_key)
            return {
                'key': project.key,
                'name': project.name,
                'description': getattr(project, 'description', '') or '',
                'lead': project.lead.displayName if project.lead else 'Unknown',
                'project_type': getattr(project, 'projectTypeKey', 'Unknown'),
                'url': f"{self.server}/browse/{project.key}"
            }
        except JIRAError as e:
            logger.error(f"Error fetching project info for {project_key}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching project info: {e}")
            raise
