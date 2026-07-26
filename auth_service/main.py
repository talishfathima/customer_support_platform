from fastapi import FastAPI, HTTPException, status
from shared.auth.temp_users import get_user
from shared.auth.jwt_handler import create_access_token
from shared.schemas.auth_schemas import LoginRequest, TokenResponse
from shared.logging_config import get_agent_logger
import os
import uvicorn

app = FastAPI()
logger = get_agent_logger("auth-service")


@app.on_event("startup")
def log_startup():
    logger.info("Auth service is now active")

@app.post("/auth/login", response_model=TokenResponse)
def login(credentials: LoginRequest):
    logger.info("Login attempt for user '%s'", credentials.username)
    user = get_user(credentials.username)
    if not user or user["password"] != credentials.password:
        logger.warning("Login failed for user '%s'", credentials.username)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    token = create_access_token(
        subject=user["username"],
        role=user["role"],
        customer_id=user["customer_id"],
    )
    logger.info("Login succeeded for user '%s'", credentials.username)
    return TokenResponse(access_token=token)


if __name__ == "__main__":
    uvicorn.run(
        "auth_service.main:app",
        host="0.0.0.0",
        port=int(os.getenv("AUTH_SERVICE_PORT", 8102)),
        reload=True,
    )