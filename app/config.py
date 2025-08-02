"""Configuration management for the Songs Inventory Management System."""

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    
    model_config = SettingsConfigDict(env_prefix="DATABASE_")
    
    url: str = Field(
        default="mysql+pymysql://root@localhost:3306/songs_inventory",
        description="Database connection URL"
    )
    host: str = Field(default="localhost", description="Database host")
    port: int = Field(default=3306, description="Database port")
    name: str = Field(default="songs_inventory", description="Database name")
    user: str = Field(default="root", description="Database user")
    password: str = Field(default="", description="Database password")
    
    @property
    def connection_url(self) -> str:
        """Get the full database connection URL."""
        if self.url != "mysql+pymysql://root@localhost:3306/songs_inventory":
            return self.url
        return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class APISettings(BaseSettings):
    """API configuration settings."""
    
    model_config = SettingsConfigDict(env_prefix="API_")
    
    host: str = Field(default="0.0.0.0", description="API host")
    port: int = Field(default=8000, description="API port")
    debug: bool = Field(default=True, description="Debug mode")
    reload: bool = Field(default=True, description="Auto-reload on changes")
    title: str = Field(default="Songs Inventory API", description="API title")
    version: str = Field(default="1.0.0", description="API version")
    description: str = Field(
        default="A modern API for managing songs inventory",
        description="API description"
    )


class StreamlitSettings(BaseSettings):
    """Streamlit configuration settings."""
    
    model_config = SettingsConfigDict(env_prefix="STREAMLIT_")
    
    server_port: int = Field(default=8501, description="Streamlit server port")
    server_address: str = Field(default="localhost", description="Streamlit server address")
    page_title: str = Field(default="Songs Inventory", description="Page title")
    page_icon: str = Field(default="🎵", description="Page icon")


class LoggingSettings(BaseSettings):
    """Logging configuration settings."""
    
    model_config = SettingsConfigDict(env_prefix="LOG_")
    
    level: str = Field(default="INFO", description="Logging level")
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log format"
    )


class Settings(BaseSettings):
    """Main application settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Environment
    environment: str = Field(default="development", description="Environment")
    debug: bool = Field(default=True, description="Debug mode")
    
    # Sub-settings
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    api: APISettings = Field(default_factory=APISettings)
    streamlit: StreamlitSettings = Field(default_factory=StreamlitSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.environment.lower() == "testing"


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance."""
    return settings


def get_database_settings() -> DatabaseSettings:
    """Get database settings."""
    return settings.database


def get_api_settings() -> APISettings:
    """Get API settings."""
    return settings.api


def get_streamlit_settings() -> StreamlitSettings:
    """Get Streamlit settings."""
    return settings.streamlit


def get_logging_settings() -> LoggingSettings:
    """Get logging settings."""
    return settings.logging 