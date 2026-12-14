import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

MCP_SERVER_DIR = Path(
    r"F:\Seanergy.ai\AI Generalist Training\Employee-Support-Ticket-System\fs-api"
)

MCP_SERVER_PYTHON = MCP_SERVER_DIR / ".venv" / "Scripts" / "python.exe"
MCP_SERVER_FILE = MCP_SERVER_DIR / "mcp_server.py"

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in AI09 .env")

if not MCP_SERVER_PYTHON.exists():
    raise FileNotFoundError("Backend Python environment not found")

if not MCP_SERVER_FILE.exists():
    raise FileNotFoundError("MCP server file not found")
