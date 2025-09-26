"""
Configuration settings for Procore Budget App
"""
import os
from typing import List, Dict
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Procore API Configuration
    PROCORE_CLIENT_ID: str = Field(..., description="Procore OAuth Client ID")
    PROCORE_CLIENT_SECRET: str = Field(..., description="Procore OAuth Client Secret")
    PROCORE_REDIRECT_URI: str = Field(default="urn:ietf:wg:oauth:2.0:oob", description="OAuth redirect URI")
    PROCORE_BASE_URL: str = Field(default="https://api.procore.com", description="Procore API base URL")
    PROCORE_SANDBOX_URL: str = Field(default="https://api.procore.com", description="Procore Sandbox API base URL")
    
    # Project Configuration
    MAX_PROJECTS: int = Field(default=6, description="Maximum number of projects to process")
    
    # Output Configuration
    OUTPUT_DIR: str = Field(default="./output", description="Directory for CSV exports")
    
    # Environment
    ENVIRONMENT: str = Field(default="sandbox", description="Environment: sandbox or production")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()
