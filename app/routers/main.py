from fastapi import APIRouter
from app.services.prediction_service import prediction_service
from app.utils.response_utils import success_response

router = APIRouter()

@router.get("/")
async def root():
    """Root endpoint - basic service information"""
    return success_response(
        data={
            "service": "ScanVeg AI Backend",
            "version": "1.0.0",
            "status": "running",
            "model_loaded": prediction_service.is_model_loaded,
            "endpoints": {
                "health": "/api/ping",
                "scan": "/api/scan",
                "model_info": "/api/model/info",
                "docs": "/docs"
            }
        },
        message="Welcome to ScanVeg AI Backend"
    )

@router.get("/api/ping")
async def ping():
    """Health check endpoint"""
    return success_response(
        data={
            "status": "healthy", 
            "service": "ScanVeg AI Backend",
            "model_loaded": prediction_service.is_model_loaded
        },
        message="Service running correctly"
    )