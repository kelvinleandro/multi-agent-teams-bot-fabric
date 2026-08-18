# Multi-Agent Teams Bot with Microsoft Fabric

This project is a sophisticated Multi-Agent system built for Microsoft Teams using **LangGraph** and **LangChain**. It connects to a **Microsoft Fabric Lakehouse** (via SQL Analytics Endpoint) to answer natural language questions about the Northwind dataset using T-SQL.

## 🧠 Architecture

The system uses a **Supervisor Agent** that intelligently routes incoming user questions to specialized agents. Each specialist has access to specific tools (SQL queries) and terminates the workflow once a response is generated.

- **Sales Specialist**: Handles queries about top-selling products, revenue, categories, and orders.
- **Customer Specialist**: Handles queries about customers, order history, and geographic distribution.
- **Inventory Specialist (Supply Chain)**: Tracks low stock, discontinued products, and supplier info.
- **HR Specialist**: Analyzes employee performance (sales volume) and corporate hierarchy.
- **Logistics Specialist**: Calculates freight costs and identifies delayed orders.
- **General Specialist**: Answers generic questions that don't require database access.

## 📋 Prerequisites

Before running the project, ensure you have the following installed:

- **[Node.js](https://nodejs.org/)** (Required for the Teams CLI and Agents Playground)
- **[Python 3.12+](https://www.python.org/)**
- **[uv](https://github.com/astral-sh/uv)** (Python package and environment manager)
- **[ODBC Driver 18 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)** (Required by `pyodbc` to connect to Microsoft Fabric)

## ⚙️ Setup & Installation

**1. Install global Node.js tools:**
```bash
npm install -g @microsoft/teams.cli @microsoft/m365agentsplayground
```

**2. Clone the repository and install Python dependencies using `uv`:**
```bash
uv sync
```

**3. Configure Environment Variables:**
Create a `.env` file in the root directory (you can use `.env.example` as a template). Ensure you configure the following variables:

```ini
OPENAI_API_KEY="sk-..."
FABRIC_LAKEHOUSE="YourLakehouseName"
FABRIC_SQL_CONN_STRING="xxxxx.datawarehouse.pbidedicated.windows.net"

# For Server-to-Server authentication (Service Principal):
AD_APP_ID="your-azure-ad-app-id"
AD_CLIENT_SECRET="your-azure-ad-client-secret"

# The final endpoint is dynamically built in the .env file:
FABRIC_SQL_ENDPOINT="Driver={ODBC Driver 18 for SQL Server};Server=${FABRIC_SQL_CONN_STRING};Database=${FABRIC_LAKEHOUSE};Authentication=ActiveDirectoryServicePrincipal;UID=${AD_APP_ID};PWD=${AD_CLIENT_SECRET};Encrypt=yes"
```
> **Note:** If you are running locally and prefer to authenticate with your own user account, change the Authentication method in `FABRIC_SQL_ENDPOINT` to `ActiveDirectoryInteractive` and omit `UID` and `PWD`.

## 🚀 Running the Bot Locally

To test the bot locally, you need to start the Python backend server and the Microsoft Teams Agents Playground.

**1. Start the Python Backend (Uvicorn server):**
```bash
uv run src/main.py
```
*(The server will start on `http://localhost:3978`)*

**2. Start the Teams Agents Playground:**
Open a new terminal window and run:
```bash
agentsplayground
```
This will open a web interface where you can chat with your multi-agent system directly.

## 🧪 Running Tests

The project includes unit tests for the LangGraph routing logic and the tool executions using a mocked Fabric client. To run the tests:

```bash
uv run pytest src/tests
```
