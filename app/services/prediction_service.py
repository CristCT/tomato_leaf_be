import os
import logging
import requests
import time
from typing import Optional, Dict, Any
import numpy as np
from PIL import Image
import tensorflow as tf
from config.config import Config

# Configure TensorFlow for compatibility
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
tf.config.experimental.enable_op_determinism()

logger = logging.getLogger(__name__)

class PredictionService:
    """Service for making predictions with the AI model"""
    
    def __init__(self):
        self.model: Optional[tf.keras.Model] = None
        self.class_names = [
            'Tomato_Bacterial_spot',
            'Tomato_Early_blight',
            'Tomato_Late_blight',
            'Tomato_Leaf_Mold',
            'Tomato_Septoria_leaf_spot',
            'Tomato_Spider_mites_Two_spotted_spider_mite',
            'Tomato__Target_Spot',
            'Tomato__Tomato_YellowLeaf__Curl_Virus',
            'Tomato__Tomato_mosaic_virus',
            'Tomato_healthy'
        ]
        self.is_model_loaded = False
        self.model_url = os.environ.get('MODEL_URL', 'https://huggingface.co/risehit/tomato_leaf_classifier/resolve/main/models/tomato_leaf_classifier.keras')
        # Configure model path for HF Spaces
        self.model_path = os.environ.get('MODEL_PATH', '/tmp/tomato_leaf_classifier.keras')
        
    def download_model(self) -> bool:
        """
        Downloads the model from Hugging Face if it doesn't exist locally
        
        Returns:
            bool: True if the model was downloaded successfully, False otherwise
        """
        try:
            # Use configured model path
            model_path = self.model_path
            
            if os.path.exists(model_path):
                logger.info(f"Model already exists at {model_path}")
                return True
            
            logger.info(f"Downloading model from Hugging Face...")
            logger.info(f"URL: {self.model_url}")
            
            model_dir = os.path.dirname(model_path)
            if model_dir:
                os.makedirs(model_dir, exist_ok=True)
            
            response = requests.get(self.model_url, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            last_log_size = 0
            
            with open(model_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=32768):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        if downloaded_size - last_log_size >= (25 * 1024 * 1024):
                            progress = (downloaded_size / total_size) * 100 if total_size > 0 else 0
                            logger.info(f"Download: {progress:.0f}%")
                            last_log_size = downloaded_size
            
            logger.info(f"Model downloaded successfully to {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error downloading model: {str(e)}")
            return False
    
    def load_model(self) -> bool:
        """
        Loads the classification model, downloading it if necessary
        
        Returns:
            bool: True if the model was loaded successfully, False otherwise
        """
        try:
            if not self.download_model():
                logger.error("Could not download the model")
                return False
            
            model_path = self.model_path
            
            if not os.path.exists(model_path):
                logger.error(f"Model not found at {model_path} after download")
                return False
                
            try:
                self.model = tf.keras.models.load_model(model_path, compile=False)
                logger.info("Model loaded with tf.keras.models.load_model")
            except Exception as e1:
                logger.warning(f"Method 1 failed: {str(e1)[:100]}...")
                try:
                    self.model = tf.keras.models.load_model(model_path, custom_objects={}, compile=False)
                    logger.info("Model loaded with custom_objects={}")
                except Exception as e2:
                    logger.warning(f"Method 2 failed: {str(e2)[:100]}...")
                    try:
                        self.model = tf.saved_model.load(model_path)
                        logger.info("Model loaded with tf.saved_model.load")
                    except Exception as e3:
                        logger.error(f"All methods failed:")
                        logger.error(f"   Method 1: {str(e1)[:100]}...")
                        logger.error(f"   Method 2: {str(e2)[:100]}...")
                        logger.error(f"   Method 3: {str(e3)[:100]}...")
                        raise e1
            self.is_model_loaded = True
            logger.info(f"Model loaded successfully from {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def preprocess_image(self, image: Image.Image) -> np.ndarray:
        """
        Preprocesses the image for the model
        
        Args:
            image: PIL Image
            
        Returns:
            np.ndarray: Preprocessed image as numpy array
        """
        try:
            # Resize to 224x224
            image = image.resize((224, 224))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to numpy array and normalize
            image_array = np.array(image) / 255.0
            
            # Add batch dimension
            image_array = np.expand_dims(image_array, axis=0)
            
            return image_array
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            raise
    
    def get_image_info(self, image: Image.Image, filename: Optional[str] = None) -> Dict[str, Any]:
        """Gets image information"""
        try:
            return {
                "filename": filename,
                "size": f"{image.width}x{image.height}",
                "format": image.format or "Unknown",
                "mode": image.mode
            }
        except Exception as e:
            logger.error(f"Error getting image information: {str(e)}")
            return {
                "filename": filename,
                "size": "Unknown",
                "format": "Unknown",
                "mode": "Unknown"
            }
    
    def determine_health_status(self, prediction: str) -> str:
        """Determines health status based on prediction"""
        return "healthy" if "healthy" in prediction.lower() else "diseased"
    
    def predict(self, image: Image.Image, filename: Optional[str] = None) -> Dict[str, Any]:
        """
        Makes a prediction on the image and optionally saves it to database
        
        Args:
            image: PIL Image to classify
            filename: Image filename (optional)
            db: Database session (optional)
            
        Returns:
            Dict with prediction, confidence and other data
        """
        logger.info(f"Starting prediction. Model loaded: {self.is_model_loaded}")
        start_time = time.time()
        
        # Get image information
        image_info = self.get_image_info(image, filename)
        
        try:
            if self.is_model_loaded and self.model is not None:
                logger.info("Using real model for prediction")
                processed_image = self.preprocess_image(image)
                predictions = self.model.predict(processed_image, verbose=0)
                
                # Get class with highest probability
                predicted_class_index = np.argmax(predictions[0])
                confidence = float(predictions[0][predicted_class_index])
                predicted_class = self.class_names[predicted_class_index]
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Determine health status
                health_status = self.determine_health_status(predicted_class)
                
                # Prepare all predictions
                all_predictions = {
                    class_name: round(float(prob) * 100, 2) 
                    for class_name, prob in zip(self.class_names, predictions[0])
                }
                
                result = {
                    'prediction': predicted_class,
                    'confidence': round(confidence * 100, 2),
                    'status': health_status,
                    'processing_time': round(processing_time, 3),
                    'all_predictions': all_predictions,
                    'model_used': True,
                    'image_info': image_info
                }
                
                # Save to Supabase
                try:
                    from app.services.database_service import database_service
                    
                    saved_analysis = database_service.save_analysis_result(
                        filename=filename or "unknown.jpg",
                        prediction=predicted_class,
                        confidence=round(confidence * 100, 2),
                        status=health_status,
                        processing_time=processing_time,
                        all_predictions=all_predictions,
                        model_used=True,
                        image_info=image_info
                    )
                    
                    if saved_analysis:
                        result['analysis_id'] = saved_analysis.get('id')
                        logger.info(f"Analysis saved to Supabase with ID: {saved_analysis.get('id')}")
                    
                except Exception as db_error:
                    logger.error(f"Error saving to DB: {str(db_error)}")
                
                logger.info(f"Prediction completed: {predicted_class} ({confidence*100:.1f}%)")
                return result
            else:
                # Error: model not available
                logger.error("AI model not available - service cannot process the image")
                raise Exception("Classification model not available")
                
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Error during prediction: {str(e)}")
            
            # Save error to Supabase
            try:
                from app.services.database_service import database_service
                
                database_service.save_analysis_result(
                    filename=filename or "unknown.jpg",
                    prediction="error",
                    confidence=0.0,
                    status="error",
                    processing_time=processing_time,
                    all_predictions={"error": str(e)},
                    model_used=False,
                    image_info=image_info
                )
            except Exception as db_error:
                logger.error(f"Error saving error to DB: {str(db_error)}")
            
            # Re-raise to handle as error in routes
            raise
        
# Global service instance
prediction_service = PredictionService()
