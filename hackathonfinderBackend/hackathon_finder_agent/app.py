from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from hackathon_finder_agent.config import logger
from hackathon_finder_agent.models import UserProfile, ProcessResponse
from hackathon_finder_agent.service import process_recommendations

app = FastAPI(
    title="Hackathon Finder & Eligibility Agent API",
    description="Backend agent to fetch hackathons, check student eligibility, and rank recommendations."
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Custom exception handler to return HTTP 400 (instead of default 422) on Pydantic validation errors.
    """
    logger.warning(f"Validation error occurred on request path {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "agent": "Hackathon Finder & Eligibility Agent",
            "status": "error",
            "message": "Validation Error",
            "details": jsonable_encoder(exc.errors())
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Custom exception handler to return HTTP 500 on unexpected exceptions.
    """
    logger.exception("An unhandled exception occurred in the agent")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "agent": "Hackathon Finder & Eligibility Agent",
            "status": "error",
            "message": "Internal Server Error",
            "detail": str(exc)
        }
    )

@app.get("/")
async def root():
    """
    Root endpoint indicating status.
    """
    logger.info("GET / called")
    return {
        "message": "Hackathon Finder Agent Running"
    }

@app.get("/health")
async def health():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy"
    }

@app.post("/process", response_model=ProcessResponse)
async def process(profile: UserProfile):
    """
    Processes user profile, fetches live hackathons, checks eligibility, and ranks them.
    """
    logger.info(f"POST /process called for student: {profile.name}")
    try:
        response = await process_recommendations(profile)
        return response
    except Exception as e:
        logger.error(f"Failed to process recommendations: {e}")
        raise
