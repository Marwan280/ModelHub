# ModelHub AI Agent & MCP bonus

The bonus is a separate deployment using ModelHub's Flask data layer, SQLAlchemy models and Alembic migrations. Its PostgreSQL database contains synthetic coursework records. The main ModelHub application still uses its standard Docker Compose entry point.

## Architecture

~~~mermaid
flowchart LR
    Browser[ModelHub Agent UI] -->|HTTPS and bearer token| Agent[Agent route on Vercel]
    Claude[Claude connector] -->|HTTPS and bearer token| MCP[Streamable HTTP /mcp on Vercel]
    Codex[Codex MCP client] -->|HTTPS and bearer token| MCP
    Agent -->|Discover and call via MCP| MCP
    Agent -->|Prompt and tool results| Groq[Groq API]
    MCP -->|Token digest and project scope| Service[ModelHub service layer]
    Service -->|Private credentials over TLS| DB[(Dedicated Neon PostgreSQL)]
~~~

| Tool | Access | Inputs |
| --- | --- | --- |
| search_projects | Read | Optional query string, at most 80 characters |
| list_experiments | Read | Project ID, optional limit 1–10 |
| create_experiment | Write | Project ID, run name and model up to 100 characters, accuracy 0–1, optional F1 score 0–1 |

Every API and MCP request checks a bearer token. Each token has a project scope and read or write access. The project scope is checked again before querying or saving experiments. Tool logs include the tool name, caller and result status. The UI can permit one write per task. Treat records as untrusted input. Run the demo only on synthetic data.

## Local setup

Prerequisites: Python 3.12, a separate PostgreSQL database, and a Groq account. PowerShell staging example from the repository root:

~~~powershell
.\bonuses\ai-mcp\stage.ps1 -Destination 'G:\Downloads\ModelHub-MCP-Deploy'
py -3.12 .\bonuses\ai-mcp\setup_access.py 'G:\Downloads\ModelHub-MCP-Private'
cd 'G:\Downloads\ModelHub-MCP-Deploy'
py -3.12 -m pip install -r requirements.txt
~~~

Set these variables in the shell before applying migrations or starting the app. Use the example file as the variable checklist. Keep live values in a local secrets location or the deployment environment.

| Variable | Value |
| --- | --- |
| MODELHUB_BONUS_DATABASE_URL | Dedicated PostgreSQL connection string; use sslmode=require for Neon |
| MODELHUB_BONUS_SECRET_KEY | Contents of app-secret.txt |
| MODELHUB_MCP_ACCOUNTS | Contents of accounts.txt (one caller:project:mode:token-digest line per grant) |
| GROQ_API_KEY | Groq API key |
| MODELHUB_GROQ_MODEL | Optional; defaults to openai/gpt-oss-20b |
| MODELHUB_BONUS_HOSTS | Comma-separated extra allowed hostnames if you add a custom domain |

~~~powershell
$env:MODELHUB_BONUS_CONFIRM_DEMO_DB = 'yes'
py -3.12 bootstrap.py
py -3.12 -m uvicorn server:app --port 8000
~~~

Open http://localhost:8000 and enter a client token from client-tokens.json in the password field.

## Vercel deployment

Deploy the staged directory as a personal Hobby project. Connect a dedicated Neon Free PostgreSQL resource, set the variables above for Production, and run bootstrap.py against that database beforehand. Run vercel deploy --prod from the staged directory. Vercel terminates TLS on port 443 and routes requests to FastAPI. The repository's main Docker deployment is separate. Docker is also available as an alternative: build the Dockerfile from the same staged directory and put the container behind a TLS proxy.

Demo URL: https://modelhub-mcp-bonus.vercel.app/
MCP URL: https://modelhub-mcp-bonus.vercel.app/mcp

## Connect and record

1. Open the agent page. Enter the presenter token and turn on permission for one new run. Ask: “Find my ModelHub project, list the latest runs, then save a run named Bonus Demo using Synthetic CNN, accuracy 0.87 and F1 0.85.” Show the tool list and saved run ID. Ask the agent to list the project runs again and show the persisted result.
2. In Claude, add a custom Web connector with the MCP URL. Choose No sign-in and add the Authorization bearer credential under Request headers. Enter the reviewer token privately. Ask Claude to find the project and list recent runs. This reviewer workspace is separate from the presenter workspace.
3. Set MODELHUB_MCP_TOKEN in the local shell using the reviewer token, then add this to the Codex config. Run /mcp and ask Codex to use search_projects.

~~~toml
[mcp_servers.modelhub_bonus]
url = "https://modelhub-mcp-bonus.vercel.app/mcp"
bearer_token_env_var = "MODELHUB_MCP_TOKEN"
~~~

4. Show the unauthenticated request returning 401 with curl -i https://modelhub-mcp-bonus.vercel.app/mcp. Keep keys and tokens off screen. The final video should show the actual agent, Claude and Codex calls.

If authentication fails, verify the client is using the MCP token and the full endpoint. A reviewer token cannot save a run. A database error usually means missing migrations, incorrect TLS settings or production variables. A Groq error can indicate missing configuration or a rate limit. If Claude lacks the request header setting, confirm connector permissions with the teaching team.

References: [Claude connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [Codex MCP](https://developers.openai.com/codex/mcp) · [Vercel MCP](https://vercel.com/docs/mcp)
