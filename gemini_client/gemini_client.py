from __future__ import annotations

import asyncio
import os
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastmcp import Client

load_dotenv()
load_dotenv(Path(__file__).resolve().parents[1] / ".env.gemini", override=False)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8003/mcp")
MCP_AUTH_TOKEN = os.getenv("MCP_AUTH_TOKEN", "demo-token")

# Tool names as the MCP server exposes them.
PASSWORD_STRENGTH_TOOL = (
    "check_password_strength_check_password_strength_post"
)

COMMON_PASSWORD_TOOL = (
    "check_common_passwords_check_common_passwords_post"
)

# Resource and prompt names as registered on the MCP server.
POLICY_RESOURCE_NAME = "regex_password_file"
PASSWORD_CHECK_PROMPT_NAME = "password_check"


def require_env(value: str | None, name: str) -> str:
    """Return an environment variable or raise a clear error."""
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


async def handle_mcp_progress(
    progress: float,
    total: float | None,
    message: str | None,
) -> None:
    """Print MCP progress notifications so they are visible during the demo."""

    if total is None:
        progress_text = f"{progress}"
    else:
        progress_text = f"{progress}/{total}"

    print(f"[MCP progress] {progress_text}: {message or 'update'}")


def result_value(result: Any) -> Any:
    """Pull the plain value out of an MCP tool result."""

    data = getattr(result, "data", None)
    if isinstance(data, dict) and set(data) == {"result"}:
        data = data["result"]
    if data is not None:
        return data
    return "".join(getattr(block, "text", "") or "" for block in result.content)


async def call_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> tuple[Any, float]:
    """
    Send an MCP request to the password MCP server and return its response.

    The checking happens on the MCP server. This client only orchestrates the
    request/response flow and forwards the structured tool result to Gemini.
    """

    async with Client(
        MCP_SERVER_URL,
        auth=MCP_AUTH_TOKEN,
        timeout=90,  # Render's free tier can take a while to wake up
        progress_handler=handle_mcp_progress,
    ) as mcp_client:
        started_at = time.perf_counter()
        result = await mcp_client.call_tool(tool_name, arguments)
        elapsed_ms = (time.perf_counter() - started_at) * 1000

    return result, elapsed_ms


async def read_mcp_resource(resource_name: str) -> str:
    """Find a resource on the MCP server by name and return its text."""

    async with Client(
        MCP_SERVER_URL,
        auth=MCP_AUTH_TOKEN,
        timeout=90,
    ) as mcp_client:
        resources = await mcp_client.list_resources()
        match = next((r for r in resources if r.name == resource_name), None)
        if match is None:
            raise RuntimeError(
                f"MCP resource not found: {resource_name}. "
                f"Server offers: {[r.name for r in resources]}"
            )
        contents = await mcp_client.read_resource(match.uri)

    return "".join(getattr(c, "text", "") or "" for c in contents)


async def get_mcp_prompt(prompt_name: str) -> str:
    """Fetch a prompt from the MCP server and return its text."""

    async with Client(
        MCP_SERVER_URL,
        auth=MCP_AUTH_TOKEN,
        timeout=90,
    ) as mcp_client:
        prompt = await mcp_client.get_prompt(prompt_name)

    return "\n".join(
        getattr(message.content, "text", "") or "" for message in prompt.messages
    ).strip()


def build_gemini_prompt(
    user_question: str,
    policy_text: str,
    prompt_text: str,
    mcp_result: Any,
) -> str:
    """
    Build the model-side context sent to Gemini.

    The instructions come from the MCP prompt (password_check) and the policy
    comes from the MCP resource (regex_password_file). Gemini receives the
    verified MCP tool results after the tool calls complete. Gemini explains
    the result, but it is not asked to perform the check. The password itself
    is never included.
    """

    sections = [
        """
NOTE FOR THE USER:
This is a simulation of an orchestration client. In a real deployment, this kind of client could be hosted as part of a backend service such as a FastAPI app, a serverless function, or an internal API layer that receives user requests, calls MCP tools, and then sends the verified tool result to Gemini for explanation.
""".strip(),
        f"INSTRUCTIONS (from the MCP prompt):\n{prompt_text}",
        f"""
STUDENT QUESTION:
{user_question}

PASSWORD POLICY (from the MCP resource):
{policy_text}

VERIFIED MCP TOOL RESULT:
{mcp_result}

Use the verified MCP tool result as the source of truth for the check.
Do not repeat or guess the password.
Include a short note that Gemini acted as the agent, but the check came from the MCP tools.
""".strip(),
    ]

    return "\n\n".join(sections)


def generate_gemini_explanation(
    *,
    api_key: str,
    prompt: str,
    model: str,
) -> str:
    """Stream Gemini output and return the combined explanation text."""

    from google import genai

    gemini_client = genai.Client(api_key=api_key)
    stream = gemini_client.models.generate_content_stream(
        model=model,
        contents=prompt,
    )

    chunks: list[str] = []
    for chunk in stream:
        if chunk.text:
            chunks.append(chunk.text)

    return "".join(chunks).strip()


async def explain_password(password: str) -> dict[str, Any]:
    """Return a structured Gemini explanation for one password."""

    api_key = require_env(GEMINI_API_KEY, "GEMINI_API_KEY")

    user_question = "Can you analyse this password?"

    # Tools: the MCP server does the checking.
    strength_result, strength_ms = await call_mcp_tool(
        PASSWORD_STRENGTH_TOOL,
        {"password": password},
    )
    common_result, common_ms = await call_mcp_tool(
        COMMON_PASSWORD_TOOL,
        {"user_password": password},
    )

    # Resource: the password policy. Prompt: the instructions for Gemini.
    policy_text = await read_mcp_resource(POLICY_RESOURCE_NAME)
    prompt_text = await get_mcp_prompt(PASSWORD_CHECK_PROMPT_NAME)

    mcp_result = {
        "strength_score": result_value(strength_result),
        "common_password_check": result_value(common_result),
    }

    prompt = build_gemini_prompt(
        user_question=user_question,
        policy_text=policy_text,
        prompt_text=prompt_text,
        mcp_result=mcp_result,
    )

    # The Gemini client is synchronous, so run it in a thread to avoid
    # blocking the web server.
    explanation = await asyncio.to_thread(
        generate_gemini_explanation,
        api_key=api_key,
        prompt=prompt,
        model=GEMINI_MODEL,
    )

    return {
        "tool_names": [PASSWORD_STRENGTH_TOOL, COMMON_PASSWORD_TOOL],
        "resource_name": POLICY_RESOURCE_NAME,
        "prompt_name": PASSWORD_CHECK_PROMPT_NAME,
        "mcp_server_url": MCP_SERVER_URL,
        "mcp_elapsed_ms": round(strength_ms + common_ms, 2),
        "mcp_result": mcp_result,
        "explanation": explanation,
    }


async def run_demo() -> None:
    """
    Run the Gemini + MCP integration demo locally.

    Workflow:
    1. Send requests to the MCP server at MCP_SERVER_URL (tools).
    2. Read the password policy (resource) and the instructions (prompt).
    3. Send those results to Gemini for explanation only.
    """

    password = "Passw0rd1234!"

    user_question = f"Can you analyse the password {password}?"

    print("User question:")
    print(user_question)

    result = await explain_password(password)

    print(f"\nCalled MCP tools: {result['tool_names']}")
    print(f"Read MCP resource: {result['resource_name']}")
    print(f"Used MCP prompt: {result['prompt_name']}")

    print(f"\nMCP structured result ({result['mcp_elapsed_ms']:.2f} ms):")
    print(result["mcp_result"])

    print("\nGemini explanation:\n")
    print(result["explanation"])
    print("\n")


def main() -> None:
    asyncio.run(run_demo())


if __name__ == "__main__":
    main()