import logging
from fastapi import APIRouter, HTTPException

from app.services.database_service import database_service
from app.utils.response_utils import success_response, error_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analytics"])

@router.get("/statistics")
async def get_statistics():
    """Endpoint to get general statistics"""
    try:
        logger.info("Getting general statistics")
        
        stats = database_service.get_statistics()
        
        return success_response(
            data=stats,
            message="Statistics obtained successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting statistics",
                error_code="STATISTICS_ERROR"
            )
        )

@router.get("/analyses/recent")
async def get_recent_analyses(page: int = 1, page_size: int = 10):
    """Endpoint to get recent analyses with pagination"""
    try:
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 10
            
        logger.info(f"Getting recent analyses - Page {page}, Size {page_size}")
        
        offset = (page - 1) * page_size
        
        analyses_data = database_service.get_recent_analyses_paginated(page_size, offset)
        
        total_analyses = database_service.get_total_analyses_count()
        
        total_pages = (total_analyses + page_size - 1) // page_size
        has_next = page < total_pages
        has_prev = page > 1
        
        return success_response(
            data={
                "analyses": analyses_data,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_items": total_analyses,
                    "total_pages": total_pages,
                    "has_next": has_next,
                    "has_prev": has_prev,
                    "next_page": page + 1 if has_next else None,
                    "prev_page": page - 1 if has_prev else None
                }
            },
            message="Recent analyses obtained successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting recent analyses: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting recent analyses",
                error_code="RECENT_ANALYSES_ERROR"
            )
        )

@router.get("/diseases/distribution")
async def get_diseases_distribution():
    """Endpoint to get distribution of detected diseases"""
    try:
        logger.info("Getting disease distribution")
        
        diseases_data = database_service.get_diseases_distribution()
        
        return success_response(
            data={
                "diseases": diseases_data
            },
            message="Disease distribution obtained successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting disease distribution: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting disease distribution",
                error_code="DISEASE_DISTRIBUTION_ERROR"
            )
        )

@router.get("/analyses/week-stats")
async def get_week_statistics(week_start: str, week_end: str):
    """Endpoint to get statistics for specific date range"""
    try:
        logger.info(f"Getting weekly statistics from {week_start} to {week_end}")
        
        week_stats = database_service.get_week_statistics(week_start, week_end)
        
        return success_response(
            data=week_stats,
            message="Weekly statistics obtained successfully"
        )
        
    except Exception as e:
        logger.error(f"Error getting weekly statistics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting weekly statistics",
                error_code="WEEK_STATISTICS_ERROR"
            )
        )

@router.get("/analyses/{analysis_id}")
async def get_analysis_by_id(analysis_id: int):
    """Endpoint to get specific analysis by ID"""
    try:
        logger.info(f"Getting analysis with ID: {analysis_id}")

        raise HTTPException(
            status_code=501,
            detail=error_response(
                message="Endpoint not implemented",
                error_code="NOT_IMPLEMENTED"
            )
        )
        
        return success_response(
            data=analysis.to_dict(),
            message="Analysis obtained successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analysis {analysis_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=error_response(
                message="Error getting analysis",
                error_code="GET_ANALYSIS_ERROR"
            )
        )