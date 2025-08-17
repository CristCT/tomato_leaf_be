import logging
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.prediction_service import prediction_service
from app.utils.response_utils import success_response, error_response
from app.utils.image_utils import process_uploaded_image

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["scan"])

@router.post("/scan")
async def scan_vegetable(image: UploadFile = File(...)):
    """
    Main endpoint for vegetable classification
    Receives an image and returns the model prediction
    """
    try:
        if not image:
            logger.warning("Request without image file")
            raise HTTPException(
                status_code=400,
                detail=error_response(
                    message="Image file not found in request",
                    error_code="MISSING_IMAGE_FIELD"
                )
            )
        
        if not image.content_type or not image.content_type.startswith('image/'):
            logger.warning(f"Invalid file type: {image.content_type}")
            raise HTTPException(
                status_code=400,
                detail=error_response(
                    message="Invalid file type. Must be an image.",
                    error_code="INVALID_FILE_TYPE"
                )
            )
        
        processed_image = process_uploaded_image(image)
        if processed_image is None:
            logger.warning(f"Invalid image file: {image.filename}")
            raise HTTPException(
                status_code=400,
                detail=error_response(
                    message="Error processing image. Verify it's a valid image file.",
                    error_code="INVALID_IMAGE_FILE"
                )
            )
        
        logger.info(f"Processing image for classification: {image.filename}")
        
        prediction_result = prediction_service.predict(
            image=processed_image, 
            filename=image.filename
        )
        logger.info(f"Prediction result: {prediction_result}")
        
        if prediction_result is None:
            logger.error("Prediction service returned None")
            raise HTTPException(
                status_code=500,
                detail=error_response(
                    message="Error in prediction service",
                    error_code="PREDICTION_SERVICE_ERROR"
                )
            )
        
        if 'prediction' not in prediction_result:
            logger.error(f"Prediction result missing 'prediction' key: {prediction_result}")
            raise HTTPException(
                status_code=500,
                detail=error_response(
                    message="Invalid response from prediction service",
                    error_code="INVALID_PREDICTION_RESPONSE"
                )
            )
        
        response_data = {
            'prediction': prediction_result['prediction'],
            'confidence': prediction_result['confidence'],
            'status': prediction_result.get('status', 'unknown'),
            'processing_time': prediction_result.get('processing_time', 0),
            'analysis_id': prediction_result.get('analysis_id'),
            'image_info': prediction_result.get('image_info', {}),
            'model_info': {
                'model_used': prediction_result.get('model_used', False),
                'available_classes': prediction_service.class_names
            }
        }
        
        if 'all_predictions' in prediction_result:
            response_data['detailed_predictions'] = prediction_result['all_predictions']
        
        if 'note' in prediction_result:
            response_data['note'] = prediction_result['note']
        
        logger.info(f"Successful prediction: {prediction_result['prediction']} ({prediction_result['confidence']}%)")
        
        return success_response(
            data=response_data,
            message="Classification completed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during classification: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="General service error",
                error_code="SERVICE_ERROR"
            )
        )

@router.get("/model/info")
async def model_info():
    """Endpoint to get model information"""
    try:
        model_info_data = {
            'model_loaded': prediction_service.is_model_loaded,
            'model_path': prediction_service.model_url if prediction_service.is_model_loaded else None,
            'available_classes': prediction_service.class_names,
            'total_classes': len(prediction_service.class_names)
        }
        
        return success_response(
            data=model_info_data,
            message="Model information obtained successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting model information: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting model information",
                error_code="MODEL_INFO_ERROR"
            )
        )