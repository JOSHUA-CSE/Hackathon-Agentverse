import time
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from project_mentor_agent.config import logger
from project_mentor_agent.models import ProcessRequest, ProcessResponse, HealthResponse
from project_mentor_agent.service import generate_mentor_plan

app = FastAPI(
    title="AI Project Mentor Agent API",
    description="Backend agent to generate AI project roadmaps, architectures, datasets, and judging tips."
)

# Request-response duration and details logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        logger.info(f"Request completed: {request.method} {request.url.path} | Status: {response.status_code} | Duration: {duration:.4f}s")
        return response
    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"Request failed: {request.method} {request.url.path} | Error: {str(e)} | Duration: {duration:.4f}s")
        raise

# Custom validation exception handler (HTTP 400 Bad Request)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on request path {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "agent": "Project Mentor Agent",
            "status": "error",
            "message": "Validation Error",
            "data": {
                "details": jsonable_encoder(exc.errors())
            }
        }
    )

# Custom general exception handler (HTTP 500 Internal Server Error)
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.exception("An unhandled exception occurred in the agent")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "agent": "Project Mentor Agent",
            "status": "error",
            "message": f"Internal Server Error: {str(exc)}",
            "data": {}
        }
    )

# Health endpoint (Exposes standardized response envelope)
@app.get("/health", response_model=HealthResponse)
async def health():
    logger.info("Health check requested.")
    return HealthResponse()

# Core processing endpoint
@app.post("/process", response_model=ProcessResponse)
async def process(request: ProcessRequest):
    logger.info(f"POST /process requested for user: {request.user_id}")
    try:
        response = await generate_mentor_plan(request)
        return response
    except Exception as e:
        logger.error(f"Service generation failed: {e}")
        raise
