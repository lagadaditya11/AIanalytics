# =============================================================================
# ANALYTICS ROUTER - routers/analytics.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This router handles API endpoints for retrieving and working with
# analytics results. While uploads.py handles file uploads, this router
# handles getting analysis data, chart data, and running custom analysis.
#
# ENDPOINTS IN THIS FILE:
# ----------------------
# - GET /analytics/              : List all analyses
# - GET /analytics/{id}          : Get specific analysis
# - GET /analytics/{id}/charts   : Get chart data for an analysis
# - POST /analytics/{id}/chart-data : Generate data for a specific chart
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional, Dict, Any

import json

# App imports
from app.database import get_db
from app.models.analysis import Analysis
from app.models.upload import Upload
from app.services.csv_processor import csv_processor
from app.services.analytics_engine import analytics_engine

import pandas as pd

# -----------------------------------------------------------------------------
# ROUTER SETUP
# -----------------------------------------------------------------------------
router = APIRouter(
    prefix="/analytics",
    tags=["analytics"],
    responses={404: {"description": "Not found"}},
)

# -----------------------------------------------------------------------------
# ENDPOINT: List All Analyses
# -----------------------------------------------------------------------------
@router.get(
    "/",
    response_description="Get all analysis results",
)
async def list_analyses(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a list of all analyses in the system.
    
    Returns summary information about each analysis.
    """
    # Query analyses with their associated uploads
    query = (
        select(Analysis, Upload)
        .join(Upload, Analysis.upload_id == Upload.id)
        .order_by(Analysis.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    
    result = await db.execute(query)
    rows = result.all()
    # rows contains tuples: (Analysis, Upload)
    
    return [
        {
            "id": analysis.id,
            "upload_id": analysis.upload_id,
            "filename": upload.filename,
            "row_count": upload.row_count,
            "column_count": len(analysis.column_info) if analysis.column_info else 0,
            "chart_count": len(analysis.chart_recommendations) if analysis.chart_recommendations else 0,
            "insight_count": len(analysis.insights) if analysis.insights else 0,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        }
        for analysis, upload in rows
    ]

# -----------------------------------------------------------------------------
# ENDPOINT: Get Specific Analysis
# -----------------------------------------------------------------------------
@router.get(
    "/{analysis_id}",
    response_description="Get detailed analysis results",
)
async def get_analysis(
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get complete analysis results by ID.
    
    Includes:
    - Summary statistics
    - Column information
    - Chart recommendations
    - Insights
    - Data sample
    - Correlations
    
    Returns:
        Complete analysis data with upload information
    """
    # Query the analysis with its related upload
    result = await db.execute(
        select(Analysis, Upload).join(Upload, Analysis.upload_id == Upload.id).where(Analysis.id == analysis_id)
    )
    row = result.first()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    analysis, upload = row
    
    # Return both upload and analysis data
    return {
        "upload": {
            "id": upload.id,
            "filename": upload.filename,
            "size": upload.size,
            "row_count": upload.row_count,
            "columns": json.loads(upload.columns) if upload.columns else [],
            "created_at": upload.created_at.isoformat() if upload.created_at else None,
        },
        "analysis": analysis.to_dict()
    }

# -----------------------------------------------------------------------------
# ENDPOINT: Get Chart Recommendations
# -----------------------------------------------------------------------------
@router.get(
    "/{analysis_id}/charts",
    response_description="Get chart recommendations for an analysis",
)
async def get_chart_recommendations(
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get just the chart recommendations for an analysis.
    
    This is useful when you want to render the dashboard without
    loading all the heavy statistical data.
    
    Returns:
        List of chart recommendations with configuration
    """
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    return {
        "analysis_id": analysis_id,
        "charts": analysis.chart_recommendations or [],
    }

# -----------------------------------------------------------------------------
# ENDPOINT: Generate Chart Data
# -----------------------------------------------------------------------------
@router.post(
    "/{analysis_id}/chart-data",
    response_description="Generate actual data for a chart",
)
async def generate_chart_data(
    analysis_id: int,
    chart_config: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
):
    """
    Generate actual chart data for a specific visualization.
    
    This endpoint reads the original CSV and prepares data in a format
    ready for the frontend charting library.
    
    Args:
        analysis_id: The analysis ID
        chart_config: Chart configuration from recommendations
        
    Returns:
        Chart data with labels and datasets
        
    Example chart_config:
        {
            "type": "line",
            "x_axis": "date",
            "y_axis": "sales",
            "title": "Sales Over Time"
        }
    """
    # Get the analysis
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    # Get the upload to find the file
    upload_result = await db.execute(
        select(Upload).where(Upload.id == analysis.upload_id)
    )
    upload = upload_result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated upload not found"
        )
    
    try:
        # Read the CSV file
        df = csv_processor.read_csv(upload.file_path)
        
        # Generate chart data using the analytics engine
        chart_data = analytics_engine.prepare_chart_data(df, chart_config)
        
        return chart_data
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating chart data: {str(e)}"
        )

# -----------------------------------------------------------------------------
# ENDPOINT: Get Insights
# -----------------------------------------------------------------------------
@router.get(
    "/{analysis_id}/insights",
    response_description="Get insights from analysis",
)
async def get_insights(
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get just the insights from an analysis.
    
    Returns:
        List of detected insights
    """
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    return {
        "analysis_id": analysis_id,
        "insights": analysis.insights or [],
    }

# -----------------------------------------------------------------------------
# ENDPOINT: Get Summary Statistics
# -----------------------------------------------------------------------------
@router.get(
    "/{analysis_id}/stats",
    response_description="Get summary statistics",
)
async def get_statistics(
    analysis_id: int,
    column: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Get summary statistics for the analysis.
    
    Optionally filter by column name.
    
    Args:
        analysis_id: The analysis ID
        column: Optional column name to filter by
        
    Returns:
        Summary statistics
    """
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    stats = analysis.summary_stats or {}
    
    if column and column in stats:
        return {
            "analysis_id": analysis_id,
            "column": column,
            "stats": stats[column]
        }
    
    return {
        "analysis_id": analysis_id,
        "stats": stats,
        "columns": list(stats.keys())
    }

# -----------------------------------------------------------------------------
# ENDPOINT: Get Correlations
# -----------------------------------------------------------------------------
@router.get(
    "/{analysis_id}/correlations",
    response_description="Get correlation analysis",
)
async def get_correlations(
    analysis_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get correlation matrix and strong correlations.
    
    Returns:
        Correlation data between numeric columns
    """
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID {analysis_id} not found"
        )
    
    return {
        "analysis_id": analysis_id,
        "correlations": analysis.correlations or {},
    }
