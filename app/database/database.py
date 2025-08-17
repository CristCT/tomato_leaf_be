import os
from supabase import create_client, Client

# Supabase configuration
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_ANON_KEY')

# Supabase client (lazy initialization)
supabase: Client = None

def initialize_supabase():
    """Initialize Supabase client lazily"""
    global supabase
    
    if supabase is not None:
        return supabase
    
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Environment variables SUPABASE_URL and SUPABASE_ANON_KEY are required. "
            "Please configure them in your .env file or in HF Spaces environment variables."
        )
    
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

        try:
            test_response = supabase.table('analysis_results').select('id').limit(1).execute()
        except:
            pass
        
        return supabase
        
    except Exception as e:
        error_msg = str(e)
        
        # Provide specific solutions based on the error
        if 'proxy' in error_msg.lower():
            raise RuntimeError(
                f"Dependency compatibility error: {error_msg}\n"
                "Solution: Update dependencies with 'pip install -r requirements.txt --upgrade'"
            )
        elif 'unauthorized' in error_msg.lower():
            raise RuntimeError(
                f"Authentication error: {error_msg}\n"
                "Solution: Check SUPABASE_URL and SUPABASE_ANON_KEY"
            )
        else:
            raise RuntimeError(f"Error initializing Supabase client: {error_msg}")

# Function to get Supabase client
def get_supabase_client() -> Client:
    """Returns the configured Supabase client"""
    return initialize_supabase()

# Helper function for data formatting
def format_analysis_data(data: dict) -> dict:
    """Formats analysis data for insertion into Supabase"""
    return {
        'filename': data.get('filename'),
        'prediction': data.get('prediction'),
        'confidence': data.get('confidence'),
        'status': data.get('status'),
        'processing_time': data.get('processing_time'),
        'all_predictions': data.get('all_predictions'),
        'model_used': data.get('model_used', True),
        'image_info': data.get('image_info')
    }