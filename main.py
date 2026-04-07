from mcp.server.fastmcp import FastMCP
import os
import httpx
from typing import Any
# Set up the shared file path
Notes_path = os.path.join(os.path.dirname(__file__), "notes.txt")

def ensure_file():
    if not os.path.exists(Notes_path):
        with open(Notes_path, "w") as f:
            f.write("")

# 1. Create a SINGLE main server instance
# (The official SDK only supports one active server per process)
mcp = FastMCP("MainOrchestrator")

# --- AI NOTES SECTION ---

@mcp.tool()
def notes_add_note(content: str) -> str:
    """Add a note (AI Notes)"""
    ensure_file()
    with open(Notes_path, "a") as f:
        f.write(content + "\n")
    return "Notes Saved"

@mcp.tool()
def notes_read_notes() -> str:
    """Read the notes file (AI Notes)"""
    ensure_file()
    with open(Notes_path, "r") as f:
        content = f.read()
    return content or "No Notes Found"

@mcp.prompt()
def notes_summarize() -> str:
    """Summarize the notes file (AI Notes)"""
    ensure_file()
    with open(Notes_path, "r") as f:
        content = f.read()
    return f"Summarize the following notes: {content}" if content else "No Notes Found"

@mcp.resource("notes://latest")
def notes_get_latest() -> str:
    """Get the latest note entry (AI Notes)"""
    ensure_file()
    with open(Notes_path, "r") as f:
        lines = f.readlines()
    return lines[-1].strip() if lines else "No Notes Found"

@mcp.resource("notes://oldest")
def notes_get_oldest() -> str:
    """Get the oldest note entry (AI Notes)"""
    ensure_file()
    with open(Notes_path, "r") as f:
        lines = f.readlines()
    return lines[0].strip() if lines else "No Notes Found"

# --- MATH & GREETING SECTION ---

@mcp.tool()
def math_add(a: int, b: int) -> int:
    """Add two numbers (Math)"""
    return a + b

@mcp.resource("greeting://{name}")
def greeting_get(name: str) -> str:
    """Get a personalized greeting (Greetings)"""
    return f"Hello, {name}!"

@mcp.prompt()
def greeting_prompt(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt (Greetings)"""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }
    instruction = styles.get(style, styles['friendly'])
    return f"{instruction} for someone named {name}."

# --- WEATHER SECTION ---

# Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"


async def make_nws_request(url: str) -> dict[str, Any] | None:
    """Make a request to the NWS API with proper error handling."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


def format_alert(feature: dict) -> str:
    """Format an alert feature into a readable string."""
    props = feature["properties"]
    return f"""
        Event: {props.get('event', 'Unknown')}
        Area: {props.get('areaDesc', 'Unknown')}
        Severity: {props.get('severity', 'Unknown')}
        Description: {props.get('description', 'No description available')}
        Instructions: {props.get('instruction', 'No specific instructions provided')}
        """


@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."

    if not data["features"]:
        return "No active alerts for this state."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)


@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """Echo a message as a resource"""
    return f"Resource echo: {message}"
# Run the single unified server
if __name__ == "__main__":
    # Note: official SDK 'run' default is stdio.
    # Use 'mcp run' via CLI for HTTP or specify transport if supported in your env.
    mcp.run()