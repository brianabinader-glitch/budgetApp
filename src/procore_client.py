"""
Procore API Client for fetching budget, commitments, and prime contract data
"""
import requests
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ProcoreAPIClient:
    """Client for interacting with Procore API"""
    
    def __init__(self, client_id: str, client_secret: str, base_url: str, access_token: str = None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = base_url.rstrip('/')
        self.access_token = access_token
        self.session = requests.Session()
        
        if self.access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            })
    
    def authenticate(self, authorization_code: str, redirect_uri: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access token
        """
        # OAuth token endpoint is always at login.procore.com
        token_url = "https://login.procore.com/oauth/token"
        
        data = {
            'grant_type': 'authorization_code',
            'code': authorization_code,
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'redirect_uri': redirect_uri
        }
        
        try:
            response = self.session.post(token_url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            
            # Update session headers with new token
            self.session.headers.update({
                'Authorization': f'Bearer {self.access_token}'
            })
            
            return token_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def get_companies(self) -> List[Dict[str, Any]]:
        """
        Fetch list of companies accessible to the user
        """
        url = f"{self.base_url}/rest/v1.0/companies"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch companies: {e}")
            raise
    
    def get_projects(self, company_id: int = None) -> List[Dict[str, Any]]:
        """
        Fetch list of projects accessible to the user
        """
        if company_id:
            # Try different URL formats - start with URL path format first
            url_formats = [
                f"{self.base_url}/rest/v1.0/companies/{company_id}/projects",  # URL path format first
                f"{self.base_url}/rest/v1.0/projects",  # Query parameter format second
            ]
            
            for i, url in enumerate(url_formats):
                try:
                    logger.info(f"Trying URL format {i+1}: {url}")
                    
                    if "companies" in url:
                        # URL path format
                        response = self.session.get(url)
                        logger.info(f"Response status: {response.status_code}")
                        logger.info(f"Response headers: {dict(response.headers)}")
                    else:
                        # Query parameter format
                        params = {"company_id": company_id}
                        logger.info(f"Using params: {params}")
                        response = self.session.get(url, params=params)
                        logger.info(f"Response status: {response.status_code}")
                        logger.info(f"Response headers: {dict(response.headers)}")
                    
                    response.raise_for_status()
                    logger.info(f"Successfully fetched projects using URL: {url}")
                    return response.json()
                    
                except requests.exceptions.RequestException as e:
                    logger.warning(f"Failed with URL {url}: {e}")
                    if hasattr(e, 'response') and e.response is not None:
                        logger.warning(f"Response content: {e.response.text}")
                    continue
        
        # Fallback: try without company_id
        url = f"{self.base_url}/rest/v1.0/projects"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            logger.info("Successfully fetched projects without company_id")
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch projects: {e}")
            raise
    
    def get_budget_views(self, project_id: int) -> List[Dict[str, Any]]:
        """
        Fetch budget views for a project
        """
        url = f"{self.base_url}/rest/v1.0/projects/{project_id}/budget_views"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch budget views for project {project_id}: {e}")
            raise
    
    def get_budget_line_items(self, project_id: int, budget_view_id: int = None) -> List[Dict[str, Any]]:
        """
        Fetch budget line items for a project (optionally for a specific budget view)
        """
        if budget_view_id:
            url = f"{self.base_url}/rest/v1.0/projects/{project_id}/budget_views/{budget_view_id}/budget_line_items"
        else:
            url = f"{self.base_url}/rest/v1.0/projects/{project_id}/budget_line_items"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch budget line items for project {project_id}, view {budget_view_id}: {e}")
            raise
    
    def get_commitments(self, project_id: int) -> List[Dict[str, Any]]:
        """
        Fetch commitments for a project
        """
        url = f"{self.base_url}/rest/v1.0/projects/{project_id}/commitments"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch commitments for project {project_id}: {e}")
            raise
    
    def get_prime_contracts(self, project_id: int) -> List[Dict[str, Any]]:
        """
        Fetch prime contracts for a project
        """
        url = f"{self.base_url}/rest/v1.0/projects/{project_id}/prime_contracts"
        
        try:
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch prime contracts for project {project_id}: {e}")
            raise
    
    def get_project_budget_data(self, project_id: int) -> Dict[str, Any]:
        """
        Fetch all budget-related data for a project
        """
        try:
            # Get budget views
            budget_views = self.get_budget_views(project_id)
            
            # Get budget line items directly (simplified approach)
            budget_line_items = self.get_budget_line_items(project_id)
            
            # Get commitments
            commitments = self.get_commitments(project_id)
            
            # Get prime contracts
            prime_contracts = self.get_prime_contracts(project_id)
            
            return {
                'project_id': project_id,
                'budget_views': budget_views,
                'budget_line_items': budget_line_items,
                'commitments': commitments,
                'prime_contracts': prime_contracts,
                'fetched_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to fetch budget data for project {project_id}: {e}")
            raise
