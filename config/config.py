import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration for FastAPI application"""
    # Image processing configuration
    MAX_IMAGE_SIZE = int(os.environ.get('MAX_IMAGE_SIZE', 5242880))  # 5MB default
    ALLOWED_EXTENSIONS = set(os.environ.get('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif').split(','))
    
    # Model configuration
    MODEL_PATH = os.environ.get('MODEL_PATH', 'models/tomato_classifier.keras')
    
    # Server configuration
    HOST = os.environ.get('HOST', '127.0.0.1')
    PORT = int(os.environ.get('PORT', 7860))
    
    # CORS configuration
    CORS_ORIGINS = os.environ.get(
        'CORS_ORIGINS', 
        'http://localhost:3000,https://mcd-scanveg-ai.pages.dev'
    ).split(',')

class DevelopmentConfig(Config):
    """Development configuration for FastAPI"""
    DEBUG = True
    LOG_LEVEL = 'debug'
    
class ProductionConfig(Config):
    """Production configuration for FastAPI"""
    DEBUG = False
    LOG_LEVEL = 'info'
    
    # Production server configuration
    HOST = '0.0.0.0'
    PORT = int(os.environ.get('PORT', 7860))
    
    # Production CORS configuration
    CORS_ORIGINS = os.environ.get(
        'CORS_ORIGINS', 
        'https://mcd-scanveg-ai.pages.dev'
    ).split(',') if os.environ.get('CORS_ORIGINS') else ['https://mcd-scanveg-ai.pages.dev']

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
