import os
import re
from abc import ABC, abstractmethod
from typing import Any


class FabricSQLClient(ABC):
    @abstractmethod
    def fetch_all(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Execute a parameterized SQL query and return rows."""

    @abstractmethod
    def execute(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Execute a parameterized SQL statement."""

    @abstractmethod
    def list_tables(self) -> list[str]:
        """Return the list of tables visible to the configured lakehouse scope."""

    @abstractmethod
    def show_schema(self, table_name: str) -> dict[str, Any]:
        """Return column metadata for a single table."""


class FabricSQLClientImpl(FabricSQLClient):
    def __init__(self, endpoint: str | None, *, driver: str | None = None, connection_factory: Any | None = None):
        self.endpoint = endpoint
        self.driver = driver or os.getenv("FABRIC_SQL_DRIVER", "ODBC Driver 18 for SQL Server")
        self._connection_factory = connection_factory

    def _connection(self):
        if self._connection_factory is not None:
            return self._connection_factory()

        try:
            import pyodbc
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise RuntimeError(
                "pyodbc is required for Fabric SQL Analytics Endpoint access. Install it or inject a custom connection factory."
            ) from exc

        if not self.endpoint:
            raise ValueError("Fabric SQL endpoint is not configured.")

        return pyodbc.connect(self.endpoint, driver=self.driver)

    @staticmethod
    def _bind_parameters(query: str, params: dict[str, Any] | None) -> tuple[str, list[Any]]:
        if not params:
            return query, []

        pattern = re.compile(r":([A-Za-z_][A-Za-z0-9_]*)")
        values: list[Any] = []

        def replace(match: re.Match[str]) -> str:
            name = match.group(1)
            values.append(params[name])
            return "?"

        return pattern.sub(replace, query), values

    def fetch_all(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        if not self.endpoint and self._connection_factory is None:
            raise ValueError("Fabric SQL endpoint is not configured.")

        query_sql, values = self._bind_parameters(query, params)
        connection = self._connection()
        try:
            cursor = connection.cursor()
            cursor.execute(query_sql, values)
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row, strict=False)) for row in rows]
        finally:
            connection.close()

    def execute(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        return self.fetch_all(query, params=params)

    def list_tables(self) -> list[str]:
        query = """
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """
        rows = self.fetch_all(query)
        return [row["TABLE_NAME"] for row in rows]

    def show_schema(self, table_name: str) -> dict[str, Any]:
        if not table_name or not table_name.strip():
            raise ValueError("table_name must be provided.")

        query = """
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = :table_name
            ORDER BY ORDINAL_POSITION
        """
        rows = self.fetch_all(query, {"table_name": table_name})
        return {"table": table_name, "columns": [row["COLUMN_NAME"] for row in rows], "schema": rows}


def build_fabric_sql_client(endpoint: str | None, *, connection_factory: Any | None = None) -> FabricSQLClient:
    return FabricSQLClientImpl(endpoint, connection_factory=connection_factory)
