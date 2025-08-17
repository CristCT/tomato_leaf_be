import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.database.database import get_supabase_client, format_analysis_data

logger = logging.getLogger(__name__)

class DatabaseService:
    """Service for handling database operations with Supabase"""
    
    def __init__(self):
        self.supabase = get_supabase_client()
    
    def save_analysis_result(
        self,
        filename: str,
        prediction: str,
        confidence: float,
        status: str,
        processing_time: Optional[float] = None,
        all_predictions: Optional[Dict[str, Any]] = None,
        model_used: bool = True,
        image_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        try:
            data = format_analysis_data({
                'filename': filename,
                'prediction': prediction,
                'confidence': confidence,
                'status': status,
                'processing_time': processing_time,
                'all_predictions': all_predictions,
                'model_used': model_used,
                'image_info': image_info
            })
            
            result = self.supabase.table('analysis_results').insert(data).execute()
            
            if result.data:
                logger.info(f"Analysis saved successfully: {prediction} ({confidence}%)")
                return result.data[0]
            else:
                logger.error(f"Error saving analysis: No data returned")
                return None
                
        except Exception as e:
            logger.error(f"Error saving analysis: {str(e)}")
            return None
    

    
    def get_recent_analyses_paginated(self, page_size: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """Gets recent analyses with pagination"""
        try:
            result = self.supabase.table('analysis_results') \
                .select('*') \
                .order('created_at', desc=True) \
                .range(offset, offset + page_size - 1) \
                .execute()
            
            if result.data:
                for item in result.data:
                    if item.get('prediction') == 'Tomato_healthy':
                        item['prediction'] = '-'
                
                logger.info(f"Retrieved {len(result.data)} analyses with pagination (offset: {offset}, size: {page_size})")
                return result.data
            else:
                logger.info("ℹNo analyses found on this page")
                return []
                
        except Exception as e:
            logger.error(f"Error getting paginated analyses: {str(e)}")
            return []
    
    def get_total_analyses_count(self) -> int:
        """Gets total analysis count for pagination calculations"""
        try:
            result = self.supabase.table('analysis_results') \
                .select('id', count='exact') \
                .execute()
            
            total_count = result.count if result.count is not None else 0
            logger.info(f"Total analyses: {total_count}")
            return total_count
                
        except Exception as e:
            logger.error(f"Error getting total analyses: {str(e)}")
            return 0
     
    def get_diseases_distribution(self) -> List[Dict[str, Any]]:
        """Gets disease distribution excluding healthy diagnoses"""
        try:
            result = self.supabase.table('analysis_results') \
                .select('prediction') \
                .neq('prediction', 'Tomato_healthy') \
                .execute()
            
            if result.data:
                disease_count = {}
                for item in result.data:
                    prediction = item['prediction']
                    disease_count[prediction] = disease_count.get(prediction, 0) + 1
                
                diseases_list = [
                    {"name": disease, "count": count}
                    for disease, count in disease_count.items()
                ]
                diseases_list.sort(key=lambda x: x['count'], reverse=True)
                
                logger.info(f"Disease distribution obtained: {len(diseases_list)} types")
                return diseases_list
            else:
                logger.info("ℹNo diseases found")
                return []
                 
        except Exception as e:
            logger.error(f"Error getting disease distribution: {str(e)}")
            return []
     
    def get_statistics(self) -> Dict[str, Any]:
        """Gets general analysis statistics"""
        try:
            total_result = self.supabase.table('analysis_results') \
                .select('id', count='exact') \
                .execute()
            
            total_analyses = total_result.count if total_result.count is not None else 0
            
            healthy_result = self.supabase.table('analysis_results') \
                .select('id', count='exact') \
                .eq('status', 'healthy') \
                .execute()
            
            diseased_result = self.supabase.table('analysis_results') \
                .select('id', count='exact') \
                .eq('status', 'diseased') \
                .execute()
            
            healthy_count = healthy_result.count if healthy_result.count is not None else 0
            diseased_count = diseased_result.count if diseased_result.count is not None else 0
            
            predictions_result = self.supabase.table('analysis_results') \
                .select('prediction') \
                .execute()
            
            most_common_disease = "N/A"
            if predictions_result.data:
                predictions = [item['prediction'] for item in predictions_result.data]
                if predictions:
                    from collections import Counter
                    most_common = Counter(predictions).most_common(1)
                    if most_common:
                        most_common_disease = most_common[0][0]
            
            stats = {
                'total_analyses': total_analyses,
                'healthy_plants': healthy_count,
                'diseased_plants': diseased_count,
                'most_common_disease': most_common_disease
            }
            
            logger.info(f"Statistics obtained: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {
                'total_analyses': 0,
                'healthy_plants': 0,
                'diseased_plants': 0,
                'most_common_disease': 'N/A'
            }
    
    def get_week_statistics(self, week_start: str, week_end: str) -> Dict[str, Any]:
        """Gets statistics for specific date range"""
        try:
            start_date = datetime.fromisoformat(week_start).replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = datetime.fromisoformat(week_end).replace(hour=23, minute=59, second=59, microsecond=999999)
            
            start_date_str = start_date.isoformat()
            end_date_str = end_date.isoformat()
            
            result = self.supabase.table('analysis_results') \
                .select('created_at, status') \
                .gte('created_at', start_date_str) \
                .lt('created_at', end_date_str) \
                .execute()
            
            if not result.data:
                logger.info(f"No analyses found in the specified date range")
                return []
            
            daily_stats = {}
            for item in result.data:
                created_at = datetime.fromisoformat(item['created_at'].replace('Z', '+00:00'))
                date_key = created_at.date().isoformat()
                
                if date_key not in daily_stats:
                    daily_stats[date_key] = {
                        'date': date_key,
                        'total': 0,
                        'healthy': 0,
                        'diseased': 0
                    }
                
                daily_stats[date_key]['total'] += 1
                if item['status'] == 'healthy':
                    daily_stats[date_key]['healthy'] += 1
                elif item['status'] == 'diseased':
                    daily_stats[date_key]['diseased'] += 1
            
            stats_list = list(daily_stats.values())
            stats_list.sort(key=lambda x: x['date'])
            
            result = {
                'dailyAnalysis': stats_list,
                'start_date': start_date.strftime('%d-%m-%Y'),
                'end_date': end_date.strftime('%d-%m-%Y')
            }
            
            logger.info(f"Weekly statistics obtained for {len(stats_list)} days from {result['start_date']} to {result['end_date']}")
            return result
            
        except Exception as e:
            logger.error(f"Error getting weekly statistics: {str(e)}")
            return {
                'dailyAnalysis': [],
                'start_date': '',
                'end_date': ''
            }
    
    def test_connection(self) -> bool:
        """Tests basic connection with Supabase"""
        try:
            # Simple connection test
            result = self.supabase.table('analysis_results') \
                .select('id') \
                .limit(1) \
                .execute()
            
            logger.info("Supabase connection successful")
            return True
            
        except Exception as e:
            logger.error(f"Supabase connection error: {str(e)}")
            return False

# Global service instance
database_service = DatabaseService()