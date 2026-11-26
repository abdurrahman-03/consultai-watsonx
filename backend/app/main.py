"""ConsultAI local portfolio application. Startup makes no IBM calls."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from uuid import uuid4
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings
from app.api import router

settings = Settings()
app = FastAPI(title="ConsultAI", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "watsonx_ai": "not_verified",
        "watsonx_orchestrate": "not_verified",
    }


app.include_router(router)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    request_id = str(uuid4())
    return JSONResponse(status_code=422,
        content={"detail": {"code": "invalid_request", "request_id": request_id}},
        headers={"X-Request-ID": request_id})
