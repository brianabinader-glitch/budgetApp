# Procore Budget Consolidation App

A Python application that consolidates budget data from multiple Procore projects and exports it to CSV format.

## Features

- 🔐 **OAuth 2.0 Authentication** with Procore API
- 📋 **Multi-Project Support** - Consolidate data from up to 6 projects
- 📊 **Comprehensive Data Collection**:
  - Budget line items
  - Commitments
  - Prime contracts
- 📥 **CSV Export** - Export consolidated data to CSV files
- 🌐 **Streamlit Interface** - Simple web interface for easy interaction

## Prerequisites

### Procore API Access

You need to obtain API credentials from Procore:

1. **Create a Developer Account** at [Procore Developer Portal](https://developers.procore.com/)
2. **Register Your Application**:
   - Go to "My Apps" → "Create New App"
   - Add a Data Connector Component with User-Level Authentication
   - Set Redirect URI to `urn:ietf:wg:oauth:2.0:oob`
   - Save and create a new version of your app

### Required Credentials

- **Client ID**: Your Procore OAuth Client ID
- **Client Secret**: Your Procore OAuth Client Secret

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd budgetApp
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file with your credentials:
   ```env
   PROCORE_CLIENT_ID=your_client_id_here
   PROCORE_CLIENT_SECRET=your_client_secret_here
   PROCORE_REDIRECT_URI=urn:ietf:wg:oauth:2.0:oob
   ENVIRONMENT=sandbox
   OUTPUT_DIR=./output
   ```

## Usage

### Streamlit Interface (Recommended)

1. **Run the Streamlit app**:
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Open your browser** to the provided URL (usually http://localhost:8501)

3. **Follow the authentication flow**:
   - Click "Get Authorization Code" in the sidebar
   - Log in to Procore and authorize the app
   - Copy the authorization code
   - Paste it in the app and click "Authenticate"

4. **Select projects** and consolidate data

5. **Export** your consolidated data to CSV

### Command Line Usage

```python
from src.main import ProcoreBudgetApp

# Initialize app
app = ProcoreBudgetApp()

# Authenticate (you'll need an authorization code)
app.authenticate_with_code("your_authorization_code")

# Get available projects
projects = app.get_available_projects()

# Select project IDs to consolidate
project_ids = [12345, 67890, 11111]

# Consolidate data
consolidated_data = app.consolidate_budget_data(project_ids)

# Export to CSV
exported_files = app.export_consolidated_data()
```

## Project Structure

```
budgetApp/
├── src/
│   ├── __init__.py
│   ├── main.py              # Main application logic
│   ├── procore_client.py    # Procore API client
│   └── data_aggregator.py   # Data aggregation logic
├── output/                  # CSV export directory
├── config.py               # Configuration settings
├── streamlit_app.py        # Streamlit web interface
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## API Endpoints Used

The application uses the following Procore API endpoints:

- `GET /rest/v1.0/projects` - List available projects
- `GET /rest/v1.0/projects/{project_id}/budget_views` - Get budget views
- `GET /rest/v1.0/projects/{project_id}/budget_views/{view_id}/budget_line_items` - Get budget line items
- `GET /rest/v1.0/projects/{project_id}/commitments` - Get commitments
- `GET /rest/v1.0/projects/{project_id}/prime_contracts` - Get prime contracts

## Configuration

### Environment Variables

- `PROCORE_CLIENT_ID`: Your Procore OAuth Client ID (required)
- `PROCORE_CLIENT_SECRET`: Your Procore OAuth Client Secret (required)
- `PROCORE_REDIRECT_URI`: OAuth redirect URI (default: `urn:ietf:wg:oauth:2.0:oob`)
- `ENVIRONMENT`: Environment to use (`sandbox` or `production`, default: `sandbox`)
- `OUTPUT_DIR`: Directory for CSV exports (default: `./output`)

### Sandbox vs Production

- **Sandbox**: Use for testing with `ENVIRONMENT=sandbox`
- **Production**: Use for live data with `ENVIRONMENT=production`

## Output Files

The application exports the following CSV files:

- `budget_line_items_YYYYMMDD_HHMMSS.csv` - All budget line items
- `commitments_YYYYMMDD_HHMMSS.csv` - All commitments
- `prime_contracts_YYYYMMDD_HHMMSS.csv` - All prime contracts
- `summary_YYYYMMDD_HHMMSS.csv` - Summary statistics

## Troubleshooting

### Authentication Issues

- Ensure your Client ID and Client Secret are correct
- Verify the redirect URI matches your Procore app configuration
- Check that you're using the correct environment (sandbox/production)

### API Errors

- Check your Procore API permissions
- Ensure you have access to the projects you're trying to consolidate
- Verify your Procore app is properly configured

### Data Issues

- Some projects may not have budget data in all categories
- Empty datasets will be handled gracefully
- Check the summary statistics for data availability

## Development

### Adding New Features

1. **New API Endpoints**: Add methods to `ProcoreAPIClient` class
2. **Data Processing**: Extend `BudgetDataAggregator` class
3. **UI Changes**: Modify `streamlit_app.py`

### Testing

- Use sandbox environment for testing
- Test with projects that have different data configurations
- Verify CSV export functionality

## License

This project is for internal use. Please ensure compliance with Procore's API terms of service.

## Support

For issues related to:
- **Procore API**: Contact Procore support
- **Application bugs**: Create an issue in the repository
- **Authentication**: Check Procore developer documentation