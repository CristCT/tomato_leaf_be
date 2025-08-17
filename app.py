import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.routers import main, scan, analytics
from app.services.prediction_service import prediction_service
from app.services.database_service import database_service
from app.utils.response_utils import error_response

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s %(message)s'
)
logger = logging.getLogger(__name__)

# Configure lifespan for initialization
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages the application lifecycle"""
    # Startup
    try:
        logger.info("🍅 Starting ScanVeg AI Backend")
        logger.info("=" * 50)
        
        # Initialize Supabase connection
        logger.info("🗄️ Initializing Supabase connection...")
        try:
            from app.services.database_service import database_service
            
            # Test Supabase connection
            if database_service.test_connection():
                logger.info("Supabase connection established successfully")
            else:
                logger.warning("Could not establish Supabase connection")
                logger.warning("Check SUPABASE_URL and SUPABASE_ANON_KEY variables")
                
        except Exception as db_error:
            logger.error(f"Error initializing Supabase: {str(db_error)}")
            logger.error(f"Error details: {type(db_error).__name__}")
            logger.error("Make sure to configure SUPABASE_URL and SUPABASE_ANON_KEY")
        
        # Load prediction model
        logger.info("📥 Loading AI model...")
        model_loaded = prediction_service.load_model()
        
        if model_loaded:
            logger.info("Model loaded successfully")
        else:
            logger.warning("Could not load model")
        
        logger.info("📡 Available endpoints:")
        logger.info("   GET  /              - Service information")
        logger.info("   GET  /api/ping      - Health check")
        logger.info("   POST /api/scan      - Classify image")
        logger.info("   GET  /api/model/info - Model information")
        logger.info("   GET  /api/statistics - General statistics")
        logger.info("   GET  /api/analyses/recent - Recent analyses")
        logger.info("   GET  /api/analyses/week-stats - Weekly statistics")
        logger.info("   GET  /api/diseases/distribution - Disease distribution")
        logger.info("   GET  /api/analyses/{id} - Specific analysis")
        logger.info("   GET  /docs          - API documentation")
        logger.info("=" * 50)
        logger.info("🚀 Server ready to receive requests")
        
    except Exception as e:
        logger.error(f"Error during initialization: {str(e)}")
    
    yield

    logger.info("🛑 Shutting down ScanVeg AI Backend")

# Create FastAPI application
app = FastAPI(
    title="🍅 ScanVeg AI Backend",
    description="REST API for tomato leaf disease classification using AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS for frontend
production_url = os.environ.get('FRONTEND_URL')

# Build CORS origins list
cors_origins = [
    "http://localhost:3000"              
]

# Add production URL if configured
if production_url:
    cors_origins.append(production_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers
app.include_router(main.router)
app.include_router(scan.router)
app.include_router(analytics.router)

# Global error handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=error_response(
            message="Internal server error",
            error_code="INTERNAL_SERVER_ERROR"
        )
    )

if __name__ == "__main__":
    # Configuration for Hugging Face Spaces
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=port,
        log_level="info"
    )