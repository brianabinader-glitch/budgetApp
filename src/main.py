
"""
Main application logic for Procore Budget App
"""
import logging
import os
from typing import List, Dict, Any
from config import settings
from .procore_client import ProcoreAPIClient
from .data_aggregator import BudgetDataAggregator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProcoreBudgetApp:
    """Main application class for Procore budget consolidation"""
    
    def __init__(self):
        self.client = None
        self.aggregator = BudgetDataAggregator()
        self.is_authenticated = False
    
    def setup_client(self, access_token: str = None):
        """
        Initialize Procore API client
        """
        base_url = settings.PROCORE_SANDBOX_URL if settings.ENVIRONMENT == "sandbox" else settings.PROCORE_BASE_URL
        
        self.client = ProcoreAPIClient(
            client_id=settings.PROCORE_CLIENT_ID,
            client_secret=settings.PROCORE_CLIENT_SECRET,
            base_url=base_url,
            access_token=access_token
        )
        
        if access_token:
            self.is_authenticated = True
    
    def authenticate_with_code(self, authorization_code: str) -> Dict[str, Any]:
        """
        Authenticate using authorization code
        """
        if not self.client:
            self.setup_client()
        
        token_data = self.client.authenticate(
            authorization_code=authorization_code,
            redirect_uri=settings.PROCORE_REDIRECT_URI
        )
        
        self.is_authenticated = True
        return token_data
    
    def get_available_companies(self) -> List[Dict[str, Any]]:
        """
        Get list of available companies
        """
        if not self.is_authenticated:
            raise ValueError("Not authenticated. Please authenticate first.")
        
        return self.client.get_companies()
    
    def get_available_projects(self, company_id: int = None) -> List[Dict[str, Any]]:
        """
        Get list of available projects
        """
        if not self.is_authenticated:
            raise ValueError("Not authenticated. Please authenticate first.")
        
        return self.client.get_projects(company_id)
    
    def fetch_project_budget_data(self, project_ids: List[int]) -> List[Dict[str, Any]]:
        """
        Fetch budget data for specified projects
        """
        if not self.is_authenticated:
            raise ValueError("Not authenticated. Please authenticate first.")
        
        if len(project_ids) > settings.MAX_PROJECTS:
            raise ValueError(f"Maximum {settings.MAX_PROJECTS} projects allowed")
        
        projects_data = []
        
        for project_id in project_ids:
            try:
                logger.info(f"Fetching budget data for project {project_id}")
                project_data = self.client.get_project_budget_data(project_id)
                projects_data.append(project_data)
                logger.info(f"Successfully fetched data for project {project_id}")
                
            except Exception as e:
                logger.error(f"Failed to fetch data for project {project_id}: {e}")
                # Continue with other projects even if one fails
        
        return projects_data
    
    def consolidate_budget_data(self, project_ids: List[int]) -> Dict[str, Any]:
        """
        Main method to consolidate budget data from multiple projects
        """
        try:
            # Fetch data from all projects
            projects_data = self.fetch_project_budget_data(project_ids)
            
            if not projects_data:
                raise ValueError("No project data retrieved")
            
            # Aggregate the data
            aggregated_data = self.aggregator.aggregate_project_data(projects_data)
            
            # Get summary statistics
            summary_stats = self.aggregator.get_summary_stats()
            
            return {
                'aggregated_data': aggregated_data,
                'summary_stats': summary_stats,
                'projects_processed': len(projects_data)
            }
            
        except Exception as e:
            logger.error(f"Failed to consolidate budget data: {e}")
            raise
    
    def export_consolidated_data(self, output_dir: str = None) -> Dict[str, str]:
        """
        Export consolidated data to CSV files
        """
        if not self.aggregator.aggregated_data:
            raise ValueError("No aggregated data available. Run consolidate_budget_data first.")
        
        output_path = output_dir or settings.OUTPUT_DIR
        return self.aggregator.export_to_csv(output_path)

def main():
    """
    Example usage of the ProcoreBudgetApp
    """
    app = ProcoreBudgetApp()
    
    # Example workflow
    print("Procore Budget App - Example Usage")
    print("1. Set up authentication (requires authorization code from Procore)")
    print("2. Get available projects")
    print("3. Select projects to consolidate")
    print("4. Fetch and aggregate budget data")
    print("5. Export to CSV")
    
    # This would be the typical workflow:
    # authorization_code = input("Enter authorization code: ")
    # app.authenticate_with_code(authorization_code)
    # projects = app.get_available_projects()
    # project_ids = [p['id'] for p in projects[:6]]  # Select first 6 projects
    # consolidated_data = app.consolidate_budget_data(project_ids)
    # exported_files = app.export_consolidated_data()
    # print(f"Exported files: {exported_files}")

if __name__ == "__main__":
    main()
