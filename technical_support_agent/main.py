import uvicorn
from technical_support_agent.config import settings
from technical_support_agent.server import create_app

print(f"\n{'=' * 70}")
print(f"               {settings.AGENT_NAME.upper()} STARTING")
print(f"{'=' * 70}")
print(f"Host : {settings.HOST}")
print(f"Port : {settings.AGENT_PORT}")
print(f"{'=' * 70}\n")

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "technical_support_agent.main:app",
        host=settings.HOST,
        port=settings.AGENT_PORT,
        reload=True,
    )
