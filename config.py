"""
config.py – Environment and configuration management for Interview Trainer AI.

All credentials are loaded exclusively from environment variables.
Never hardcode secrets.
"""

import os
import logging
from dataclasses import dataclass, field
from typing import Optional
try:
    from dotenv import load_dotenv
    # Load .env file if present (development convenience – never commit .env)
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed; rely on environment variables directly
try:
    import streamlit as st
    for _k, _v in st.secrets.items():
        if isinstance(_v, str):
            os.environ[_k] = _v
except Exception:
    pass

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# IBM Cloud / watsonx.ai credentials
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class IBMCloudConfig:
    api_key: Optional[str]
    project_id: Optional[str]
    region_url: str

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.project_id)


# ---------------------------------------------------------------------------
# watsonx Orchestrate credentials
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class OrchestrateConfig:
    api_key: Optional[str]
    base_url: str
    orchestration_id: Optional[str]
    agent_id: Optional[str]

    # IAM token endpoint (standard IBM Cloud)
    iam_token_url: str = "https://iam.cloud.ibm.com/identity/token"

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.base_url and self.agent_id)

    @property
    def chat_endpoint(self) -> str:
        """
        Orchestrate agent chat/completions endpoint.
        Pattern: <base_url>/v1/orchestrate/<agent_id>/chat/completions
        WATSONX_ORCHESTRATE_URL already includes /instances/<instance_id>.
        """
        return f"{self.base_url.rstrip('/')}/v1/orchestrate/{self.agent_id}/chat/completions"


# ---------------------------------------------------------------------------
# Application settings
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AppConfig:
    app_name: str = "Interview Trainer AI"
    app_version: str = "1.0.0"
    db_path: str = "interview_trainer.db"
    log_level: str = "INFO"
    session_timeout_minutes: int = 60
    max_resume_size_mb: int = 5
    supported_resume_formats: tuple = (".pdf", ".docx", ".txt")


# ---------------------------------------------------------------------------
# Top-level config loader
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Config:
    ibm_cloud: IBMCloudConfig
    orchestrate: OrchestrateConfig
    app: AppConfig


def load_config() -> Config:
    """Load and validate configuration from environment variables."""
    ibm_cloud = IBMCloudConfig(
        api_key=os.getenv("IBM_CLOUD_API_KEY"),
        project_id=os.getenv("IBM_CLOUD_PROJECT_ID"),
        region_url=os.getenv("IBM_CLOUD_REGION_URL", "https://eu-gb.ml.cloud.ibm.com"),
    )

    orchestrate = OrchestrateConfig(
        api_key=os.getenv("WATSONX_ORCHESTRATE_API_KEY"),
        base_url=os.getenv(
            "WATSONX_ORCHESTRATE_URL",
            "https://api.eu-gb.watson-orchestrate.cloud.ibm.com/instances/46b632f5-cdc3-40ec-a6a3-f14648188e93",
        ),
        orchestration_id=os.getenv(
            "ORCHESTRATION_ID",
            "69968fef5859412b87204532db756990_46b632f5-cdc3-40ec-a6a3-f14648188e93",
        ),
        agent_id=os.getenv("AGENT_ID", "04ca0c4f-ef19-4d5d-a97e-afb968212545"),
    )

    app = AppConfig(
        db_path=os.getenv("DB_PATH", "interview_trainer.db"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )

    if not ibm_cloud.is_configured:
        logger.warning(
            "IBM Cloud credentials are not fully configured. "
            "Set IBM_CLOUD_API_KEY and IBM_CLOUD_PROJECT_ID."
        )
    if not orchestrate.is_configured:
        logger.warning(
            "watsonx Orchestrate credentials are not fully configured. "
            "Set WATSONX_ORCHESTRATE_API_KEY."
        )

    return Config(ibm_cloud=ibm_cloud, orchestrate=orchestrate, app=app)


# Singleton – import and use `config` throughout the application
config: Config = load_config()
