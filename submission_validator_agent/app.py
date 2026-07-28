import time
import logging
from datetime import datetime
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models import ProcessRequest, StandardResponse
from service import SubmissionValidatorService
from utils import build_success_response, build_error_response

# Configure Logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)
logger = logging.getLogger("submission_validator_agent")

app = FastAPI(
    title="Submission Validator Agent API",
    description="Backend service for validating hackathon submission artifacts and generating readiness reports.",
    version="1.0.0"
)

# Setup CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize service singleton
validator_service = SubmissionValidatorService()


@app.middleware("http")
async def log_requests_and_timing(request: Request, call_next):
    """Middleware logging incoming requests, processing duration, and response status."""
    start_time = time.time()
    req_path = request.url.path
    req_method = request.method

    logger.info(f"Incoming Request: {req_method} {req_path}")

    try:
        response = await call_next(request)
        duration_ms = round((time.time() - start_time) * 1000, 2)
        logger.info(f"Completed Request: {req_method} {req_path} | Status: {response.status_code} | Duration: {duration_ms}ms")
        return response
    except Exception as exc:
        duration_ms = round((time.time() - start_time) * 1000, 2)
        logger.error(f"Error Processing Request: {req_method} {req_path} | Error: {str(exc)} | Duration: {duration_ms}ms")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=build_error_response(f"Internal server error: {str(exc)}")
        )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Ensure validation errors match mandatory JSON error envelope format."""
    errors = exc.errors()
    missing_fields = []
    for err in errors:
        loc = " -> ".join([str(l) for l in err.get("loc", [])])
        msg = err.get("msg", "")
        missing_fields.append(f"{loc}: {msg}")
    
    error_msg = f"Validation Error: {'; '.join(missing_fields)}"
    logger.warning(f"Request validation failed: {error_msg}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=build_error_response(error_msg, {"errors": errors})
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler enforcing standard error response format."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=build_error_response(f"Internal server error: {str(exc)}")
    )


@app.get("/health", response_model=StandardResponse, summary="Service Health Check")
async def health_check():
    """Returns service health status and configuration."""
    logger.info("Health check requested")
    health_data = {
        "service": settings.AGENT_NAME,
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ollama_config": {
            "base_url": settings.OLLAMA_BASE_URL,
            "model": settings.OLLAMA_MODEL
        },
        "limits": {
            "max_ppt_size_mb": settings.MAX_PPT_SIZE_MB,
            "max_video_size_mb": settings.MAX_VIDEO_SIZE_MB,
            "max_presentation_duration": settings.MAX_PRESENTATION_DURATION
        }
    }
    return build_success_response("Service is healthy and operating normally", health_data)


@app.post("/process", response_model=StandardResponse, summary="Main Submission Validation Endpoint")
async def process_request(request: ProcessRequest):
    """Main endpoint validating hackathon submission payload."""
    user_id = request.user_id
    logger.info(f"Processing submission validation request for user '{user_id}'")

    response_content = await validator_service.validate_submission(request.input)

    if response_content.get("status") == "error":
        logger.warning(f"Validation completed with issues for user '{user_id}': {response_content.get('message')}")
    else:
        logger.info(f"Validation completed successfully for user '{user_id}'")

    return response_content


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
