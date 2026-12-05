# Password Security API + MCP (tools, resources, prompts)
# Uses FastAPI for HTTP routes and FastMCP to expose tools/resources/prompts over HTTP/SSE transports.
from fastapi import FastAPI, APIRouter
from fastmcp import FastMCP

from mcp_tools.converter_tools import router as converter_router
from mcp_resources.converter_resources import regex_password_file, common_password_file
from mcp_prompts.converter_prompts import regex_password_prompt, password_check_prompt 

from utils.logging_utils import build_log_config
import platform
import datetime
import os
import time
from pathlib import Path
import uvicorn

PORT = 8003  # adjust as needed

# Set up your logging preferences 
# LOG_FILE = Path(r".\logs\mcp_log_streamable_http.log")(use forward slashes on mac/Linux too)
LOG_FILE = Path("logs/mcp_log_streamable_http.log")

LOG_CONFIG = build_log_config(
    LOG_FILE,
    logger_handlers={
        "uvicorn": ["rotating_file", "console"],
        "uvicorn.error": ["rotating_file", "console"],
        "uvicorn.access": ["rotating_file"],
    },
    root_level="INFO",
    logger_level="DEBUG",
)


# FastAPI app for plain HTTP
app = FastAPI(
    title="Password Security MCP Server",
    description="FastAPI endpoints auto-exposed as MCP tools via FastMCP, with resources and prompts.",
    version="1.2.1",
)
app.include_router(converter_router)

# System health router
system_router = APIRouter(prefix="", tags=["system"])
_started_at = time.time()


@system_router.get("/")
def root():
    return {
        "name": "Password Security MCP Server",
        "status": "running",
        "version": "1.2.1"
    }

@system_router.get("/health")
def health():
    return {
        "status": "ok",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "pid": os.getpid(),
        "cwd": os.getcwd(),
        "uptime_seconds": round(time.time() - _started_at, 2),
    }

app.include_router(system_router)

# FastMCP server generated from FastAPI OpenAPI (tools) plus manual resources/prompts
# Students can keep this transport setup and replace the sample
# tools, resources, and prompts with their own assessment context.
mcp = FastMCP.from_fastapi(
    app,
    name="Password Security MCP Server",
    instructions="Password Check with supporting resources and prompts.",
)

# Resources
@mcp.resource("resource://regex_password_file", name="Regex Password File", mime_type="text/plain")
def _resource_regex_password_file():
    return regex_password_file()


@mcp.resource("resource://common_password_file", name="Common Password File", mime_type="text/plain")
def _resource_common_password_file():
    return common_password_file()


# Prompts
@mcp.prompt(name="regex_password", description="Explain the password policy rules and how they contribute to password security.")
def _prompt_regex_password():
    return regex_password_prompt()


@mcp.prompt(name="password_check", description="Check the password if it's in the list of common passwords.")
def _prompt_password_check():
    return password_check_prompt()

 
# Build MCP sub-apps (need lifespan) and mount onto FastAPI
mcp_http_app = mcp.http_app(path="/", transport="streamable-http")
mcp_sse_app = mcp.http_app(path="/", transport="sse")
# Ensure FastAPI runs the MCP lifespan so streamable-http initializes properly
app.router.lifespan_context = mcp_http_app.lifespan

app.mount("/mcp", mcp_http_app)
app.mount("/sse", mcp_sse_app)


if __name__ == "__main__":
    import uvicorn

    PORT = 8003 # avoid conflicts/permissions on lower ports
    print("Starting the Password Security API server (HTTP + MCP tools/resources/prompts)...")
    print(f"HTTP docs:      http://localhost:{PORT}/docs")
    print(f"HTTP redoc:     http://localhost:{PORT}/redoc")
    print(f"MCP endpoint:   http://localhost:{PORT}/mcp (HTTP)")
    print(f"MCP endpoint:   http://localhost:{PORT}/sse (SSE)")

    uvicorn.run(
        app,
        host="localhost",
        port=PORT,
        log_level="trace",   # Uvicorn internal level
        log_config=LOG_CONFIG,
    )
