from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent / ".env")

import uvicorn
from billing_agent.config import settings
from billing_agent.server import create_app

print(f"\n{'=' * 70}")
print(f"               {settings.AGENT_NAME.upper()} STARTING")
print(f"{'=' * 70}")
print(f"Host : {settings.HOST}")
print(f"Port : {settings.AGENT_PORT}")
print(f"{'=' * 70}\n")

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "billing_agent.main:app",
        host=settings.HOST,
        port=settings.AGENT_PORT,
        reload=True,
    )
