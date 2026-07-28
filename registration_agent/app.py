"""
FastAPI Application Entrypoint for Registration Automation Agent backend.
Exposes REST endpoints GET /health and POST /process.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models import ProcessRequest, StandardResponse
from service import process_registration
from utils import format_standard_response, get_logger

logger = get_logger("app")

# Initialize FastAPI App
app = FastAPI(
    title="Registration Automation Agent API",
    description="Backend microservice for hackathon registration preparation, profile/document validation, and abstract evaluation.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handles request payload validation errors gracefully according to standard response format.
    """
    error_details = exc.errors()
    first_error_msg = error_details[0].get("msg", "Invalid request body format") if error_details else "Validation error"
    field_loc = " -> ".join([str(loc) for loc in error_details[0].get("loc", [])]) if error_details else ""
    full_msg = f"{first_error_msg} ({field_loc})" if field_loc else first_error_msg

    logger.warning(f"Request validation failed: {full_msg}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=format_standard_response(
            status="error",
            message=f"Invalid payload format: {full_msg}",
            data={"details": error_details}
        )
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler enforcing standard error response format.
    """
    logger.error(f"Unhandled server error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=format_standard_response(
            status="error",
            message=f"An unexpected internal error occurred: {str(exc)}",
            data={}
        )
    )


@app.get(
    "/health",
    response_model=StandardResponse,
    status_code=status.HTTP_200_OK,
    summary="Agent Health Check",
    tags=["System"]
)
async def health_check():
    """
    Endpoint to verify service health and readiness.
    """
    logger.info("Health check requested")
    return format_standard_response(
        status="success",
        message="Agent is healthy",
        data={}
    )


@app.post(
    "/process",
    response_model=StandardResponse,
    status_code=status.HTTP_200_OK,
    summary="Process Registration Readiness",
    tags=["Registration"]
)
async def process_registration_endpoint(payload: ProcessRequest):
    """
    Accepts user registration information, executes profile, document, team, and contact validation,
    runs LLM project abstract evaluation via Ollama, and determines registration readiness status.
    """
    logger.info(f"Received /process request for user_id='{payload.user_id}'")

    # Execute service pipeline
    result_data = process_registration(payload)

    # Determine message based on registration readiness status
    if result_data.is_registration_ready:
        message = "User is Registration Ready!"
    elif result_data.registration_status == "Incomplete":
        message = "Registration processed successfully: profile is incomplete."
    else:
        message = "Registration processed successfully: profile registration not started."

    return format_standard_response(
        status="success",
        message=message,
        data=result_data.model_dump()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
