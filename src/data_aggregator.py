"""
Data aggregation logic for combining budget data from multiple Procore projects
"""
import pandas as pd
from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class BudgetDataAggregator:
    """Aggregates budget data from multiple Procore projects"""
    
    def __init__(self):
        self.aggregated_data = {}
    
    def aggregate_project_data(self, projects_data: List[Dict[str, Any]]) -> Dict[str, pd.DataFrame]:
        """
        Aggregate data from multiple projects into unified DataFrames
        """
        try:
            # Initialize lists to collect data from all projects
            all_budget_line_items = []
            all_commitments = []
            all_prime_contracts = []
            
            # Process each project's data
            for project_data in projects_data:
                project_id = project_data.get('project_id')
                
                # Add project identifier to all data
                if 'budget_line_items' in project_data:
                    for item in project_data['budget_line_items']:
                        item['source_project_id'] = project_id
                        all_budget_line_items.append(item)
                
                if 'commitments' in project_data:
                    for commitment in project_data['commitments']:
                        commitment['source_project_id'] = project_id
                        all_commitments.append(commitment)
                
                if 'prime_contracts' in project_data:
                    for contract in project_data['prime_contracts']:
                        contract['source_project_id'] = project_id
                        all_prime_contracts.append(contract)
            
            # Convert to DataFrames
            budget_df = pd.DataFrame(all_budget_line_items) if all_budget_line_items else pd.DataFrame()
            commitments_df = pd.DataFrame(all_commitments) if all_commitments else pd.DataFrame()
            contracts_df = pd.DataFrame(all_prime_contracts) if all_prime_contracts else pd.DataFrame()
            
            # Store aggregated data
            self.aggregated_data = {
                'budget_line_items': budget_df,
                'commitments': commitments_df,
                'prime_contracts': contracts_df,
                'aggregated_at': datetime.now().isoformat(),
                'total_projects': len(projects_data)
            }
            
            return self.aggregated_data
            
        except Exception as e:
            logger.error(f"Failed to aggregate project data: {e}")
            raise
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """
        Get summary statistics for aggregated data
        """
        if not self.aggregated_data:
            return {}
        
        stats = {
            'total_projects': self.aggregated_data.get('total_projects', 0),
            'aggregated_at': self.aggregated_data.get('aggregated_at'),
        }
        
        # Budget line items stats
        budget_df = self.aggregated_data.get('budget_line_items')
        if not budget_df.empty:
            stats['budget_line_items'] = {
                'total_items': len(budget_df),
                'unique_budget_views': budget_df['budget_view_name'].nunique() if 'budget_view_name' in budget_df.columns else 0,
                'projects_with_budget': budget_df['source_project_id'].nunique() if 'source_project_id' in budget_df.columns else 0
            }
        
        # Commitments stats
        commitments_df = self.aggregated_data.get('commitments')
        if not commitments_df.empty:
            stats['commitments'] = {
                'total_commitments': len(commitments_df),
                'projects_with_commitments': commitments_df['source_project_id'].nunique() if 'source_project_id' in commitments_df.columns else 0
            }
        
        # Prime contracts stats
        contracts_df = self.aggregated_data.get('prime_contracts')
        if not contracts_df.empty:
            stats['prime_contracts'] = {
                'total_contracts': len(contracts_df),
                'projects_with_contracts': contracts_df['source_project_id'].nunique() if 'source_project_id' in contracts_df.columns else 0
            }
        
        return stats
    
    def export_to_csv(self, output_dir: str = "./output") -> Dict[str, str]:
        """
        Export aggregated data to CSV files
        """
        import os
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        exported_files = {}
        
        try:
            # Export budget line items
            budget_df = self.aggregated_data.get('budget_line_items')
            if not budget_df.empty:
                budget_file = f"{output_dir}/budget_line_items_{timestamp}.csv"
                budget_df.to_csv(budget_file, index=False)
                exported_files['budget_line_items'] = budget_file
            
            # Export commitments
            commitments_df = self.aggregated_data.get('commitments')
            if not commitments_df.empty:
                commitments_file = f"{output_dir}/commitments_{timestamp}.csv"
                commitments_df.to_csv(commitments_file, index=False)
                exported_files['commitments'] = commitments_file
            
            # Export prime contracts
            contracts_df = self.aggregated_data.get('prime_contracts')
            if not contracts_df.empty:
                contracts_file = f"{output_dir}/prime_contracts_{timestamp}.csv"
                contracts_df.to_csv(contracts_file, index=False)
                exported_files['prime_contracts'] = contracts_file
            
            # Export summary
            summary_file = f"{output_dir}/summary_{timestamp}.csv"
            summary_stats = self.get_summary_stats()
            summary_df = pd.DataFrame([summary_stats])
            summary_df.to_csv(summary_file, index=False)
            exported_files['summary'] = summary_file
            
            return exported_files
            
        except Exception as e:
            logger.error(f"Failed to export data to CSV: {e}")
            raise
