from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request

from gemini_client.gemini_client import (
    COMMON_PASSWORD_TOOL,
    GEMINI_MODEL,
    MCP_SERVER_URL,
    PASSWORD_STRENGTH_TOOL,
    explain_password,
)

load_dotenv()

app = FastAPI(
    title="Password Security Gemini MCP Client",
    description="HTTP wrapper for the Gemini client using manual request parsing.",
    version="1.0.0",
)


def require_string(payload: dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if value is None or not isinstance(value, str) or not value.strip():
        raise HTTPException(status_code=422, detail=f"Missing or invalid string field: {key}")
    return value


def parse_analyse_request(payload: Any) -> dict[str, Any]:
    """Parse the incoming HTTP request body without using a Pydantic model."""

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Request body must be a JSON object.")

    password = require_string(payload, "password")
    if len(password) > 128:
        raise HTTPException(status_code=422, detail="Password must be 128 characters or fewer.")

    return {"password": password}


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "service": "password-security-gemini-client",
        "status": "ok",
        "health": "/health",
        "analyse": "/analyse",
        "tools": [PASSWORD_STRENGTH_TOOL, COMMON_PASSWORD_TOOL],
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "mcp_server_url": os.getenv("MCP_SERVER_URL", MCP_SERVER_URL),
        "gemini_model": os.getenv("GEMINI_MODEL", GEMINI_MODEL),
    }


@app.post("/explain")
async def analyse(request: Request) -> dict[str, Any]:
    """
    Run the Gemini + MCP flow for one password.

    Request body (JSON): {"password": "Passw0rd1234!"}

    The password is sent in the body, not the URL, so it does not end up in
    access logs. The response never includes the password.
    """

    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Request body must be valid JSON.")

    payload = parse_analyse_request(body)

    try:
        return await explain_password(payload["password"])
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"Request failed: {error}")