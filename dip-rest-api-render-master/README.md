# Password Security MCP Server

This project is a Password Security application built with FastAPI and FastMCP

It demonstrates the password security functionality through two interfaces:

-   **FastAPI REST routes** for conventional HTTP access.
-   **FastMCP** for MCP tools, static resources, and prompts over STDIO
    or Streamable HTTP.

The MCP tools are registered manually from reusable Python password-security functions

They are **not** auto-generated from the FastAPI/OpenAPI
routes.

## Current architecture

``` text
FastAPI application
├── REST password security routes
│   ├── check-password-strength
│   ├── check-common-passwords
│   
│   
│       
├── /health
└── /mcp
    └── FastMCP
        ├── Tools
        ├── Static resources
        └── Prompts

STDIO
└── converter_stdio_server.py
    └── FastMCP
        ├── Tools
        ├── Static resources
        └── Prompts
```

The REST and MCP interfaces reuse the same password security functions.
The authenticated REST route and the MCP tool are separate interfaces.

## Prerequisites

-   Python 3.10+
-   Python virtual environment
-   Node.js/npm for MCP Inspector

## Setup

``` bash
python -m venv .venv

# macOS / Linux / Git Bash
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

python -m pip install -r requirements.txt
```

## Run FastAPI + Streamable HTTP MCP

``` bash
python converter_streamable_http_server.py

# or
python -m converter_streamable_http_server
```

The server uses port `8003`:

-   Swagger UI: `http://localhost:8003/docs`
-   ReDoc: `http://localhost:8003/redoc`
-   Health: `http://localhost:8003/health`
-   MCP Streamable HTTP: `http://localhost:8003/mcp`

There is no separate SSE endpoint in this version.

## REST API tests

The first three routes accept their conversion value as a query
parameter.

``` bash
curl -X POST "http://localhost:8003/check-password-strength?password=Password123!"
curl -X POST "http://localhost:8003/check-password-strength?password=abc"
curl -X POST "http://localhost:8003/check-common-passwords?user_password=password"
curl -X POST "http://localhost:8003/check-common-passwords?user_password=Password123!"
```

## MCP tools

Both MCP transports manually register:

-   `password_strength`
-   `common_passwords`


## Current static MCP resources

The server exposes:

-   `resource://regex_password_file`
-   `resource://common_password_file`



## MCP prompts

-   `regex_password`
-   `password_check`

Prompt functions return FastMCP `Message` objects.

## Test Streamable HTTP with MCP Inspector

Start the server:

``` bash
python converter_streamable_http_server.py
```

Connect Inspector using **Streamable HTTP** to:

``` text
http://localhost:8003/mcp
```

You should see two tools, two static resources, and two prompts.

## Test STDIO with MCP Inspector

Do **not** start the STDIO server separately. Inspector launches it as a
child process.

``` bash
npx @modelcontextprotocol/inspector python converter_stdio_server.py
```

Windows virtual environment:

``` powershellz
npx @modelcontextprotocol/inspector .\.venv\Scripts\python.exe converter_stdio_server.py
```

macOS/Linux virtual environment:

``` bash
npx @modelcontextprotocol/inspector ./.venv/bin/python converter_stdio_server.py
```

## STDIO logging

STDIO reserves stdout for MCP protocol traffic. Do not use `print()` for
application debugging in the STDIO server.

Persistent STDIO logs:

``` text
logs/mcp_log_stdio.log
```

Persistent Streamable HTTP logs:

``` text
logs/mcp_log_streamable_http.log
```

Watch a log on macOS/Linux:

``` bash
tail -f logs/mcp_log_stdio.log
```

## Activities

See `docs/activities/`:

-   `mcp_curl_tests.md` --- REST and Streamable HTTP testing.
-   `mcp_stdio_tests.md` --- Inspector and STDIO testing.
-   `mcp_sdk_repl_lab.md` --- inspect the current FastAPI/FastMCP
    objects.

## Session 8 starting point

The application now has reusable password security functions, conventional
FastAPI routes, one authenticated/authorised REST route, manually
registered MCP tools, two static MCP resources, two MCP prompts, STDIO
and Streamable HTTP transports, and logging.

The next step is to extend the **resource layer** without changing this
overall architecture.
# restapi-assessment
# restapi-assessment
# restapi-assessment
# restapi-assessment
# restapi-assessment
# AT3-PasswordSecurity
