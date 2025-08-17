from typing import Any, Dict, Optional

def success_response(data: Any = None, message: str = "Operation successful") -> Dict[str, Any]:
    """
    Generates a standardized success response for FastAPI
    
    Args:
        data: Data to return
        message: Success message
        
    Returns:
        Dict: Standardized JSON response
    """
    return {
        'success': True,
        'message': message,
        'data': data
    }

def error_response(message: str, error_code: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates a standardized error response for FastAPI
    
    Args:
        message: Error message
        error_code: Specific error code
        
    Returns:
        Dict: Standardized JSON error response
    """
    return {
        'success': False,
        'message': message,
        'error_code': error_code,
        'data': None
    }
