import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv(override=True)


@dataclass(slots=True)
class Settings:
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    fabric_workspace: str = os.getenv("FABRIC_WORKSPACE", "AgentWorkspace")
    fabric_lakehouse: str = os.getenv("FABRIC_LAKEHOUSE", "AgentLH")
    fabric_sql_conn_string: str = os.getenv("FABRIC_SQL_CONN_STRING")
    ad_app_id: str = os.getenv("AD_APP_ID")
    ad_client_secret: str = os.getenv("AD_CLIENT_SECRET")
    fabric_sql_endpoint: str = os.getenv("FABRIC_SQL_ENDPOINT")


def get_settings() -> Settings:
    return Settings()
