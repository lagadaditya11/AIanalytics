# =============================================================================
# UPLOADS ROUTER - routers/uploads.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This file defines the API endpoints (URLs) for file upload operations.
# In FastAPI, we organize related endpoints into "routers" using APIRouter.
#
# WHAT IS A ROUTER?
# -----------------
# Think of a router like a traffic director:
# - When a request comes to "/uploads", the router decides what to do
# - GET /uploads -> List all uploads
# - POST /uploads -> Create new upload
# - GET /uploads/123 -> Get specific upload
#
# ENDPOINTS IN THIS FILE:
# ----------------------
# - POST /uploads/         : Upload a new CSV file
# - GET /uploads/          : List all uploads
# - GET /uploads/{id}      : Get a specific upload
# - DELETE /uploads/{id}   : Delete an upload
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, status
# APIRouter: Creates a group of related endpoints
# UploadFile: Special type for handling file uploads
# File: Indicates this parameter comes from multipart/form-data
# HTTPException: For returning error responses with proper HTTP status codes
# Depends: For dependency injection (like getting DB session)
# status: HTTP status code constants (200, 404, etc.)

from fastapi.responses import JSONResponse
# JSONResponse: Explicitly return JSON data

from sqlalchemy.ext.asyncio import AsyncSession
# AsyncSession: Database session for async operations

from sqlalchemy import select
# select: SQLAlchemy's way to write SELECT queries

from typing import List
# Type hints for lists

import json
# For JSON serialization

# Import our app components
from app.database import get_db
# get_db: Dependency that provides database session

from app.models.upload import Upload
# Upload model

from app.models.analysis import Analysis
# Analysis model

from app.services.csv_processor import CSVProcessingError, csv_processor
# CSV processor service (singleton instance)

from app.services.analytics_engine import analytics_engine
# Analytics engine service (singleton instance)

# -----------------------------------------------------------------------------
# ROUTER SETUP
# -----------------------------------------------------------------------------
# Create a router instance
router = APIRouter(
    prefix="/uploads",
    # All endpoints in this router will be prefixed with "/uploads"
    # So @router.get("/") becomes GET /uploads/
    # And @router.get("/{id}") becomes GET /uploads/{id}
    
    tags=["uploads"],
    # Tags organize endpoints in the automatic API documentation
    # All endpoints here will be grouped under "uploads"
    
    responses={404: {"description": "Not found"}},
    # Default response for 404 errors in this router
)

# -----------------------------------------------------------------------------
# ENDPOINT: Upload a CSV File
# -----------------------------------------------------------------------------
@router.post(
    "/",
    response_description="Upload a CSV file and get automatic analysis",
    status_code=status.HTTP_201_CREATED,
)
async def upload_csv(
    file: UploadFile = File(...),
    # UploadFile: FastAPI's special type for handling file uploads
    # File(...): Indicates this comes from form data and is required (...)
    # The file object has: .filename, .content_type, .file (the actual bytes)
    
    db: AsyncSession = Depends(get_db),
    # Depends(get_db): FastAPI calls get_db() before this endpoint runs
    # It provides a database session that we can use to query/save data
    # When the endpoint finishes, the session is automatically closed
):
    """
    Upload a CSV file and automatically analyze it.
    
    This endpoint:
    1. Receives the uploaded file
    2. Validates it's a valid CSV
    3. Saves it to disk with a unique name
    4. Reads and analyzes the CSV structure
    5. Runs the analytics engine
    6. Saves upload metadata to database
    7. Saves analysis results to database
    8. Returns everything to the client
    
    Args:
        file: The uploaded CSV file
        db: Database session
        
    Returns:
        JSON with upload info and analysis results
    """
    print(f"📥 Received file upload: {file.filename}")
    
    try:
        # Step 1: Read the file content
        content = await file.read()
        # await because reading might take time for large files
        # Returns bytes (raw binary data)
        
        # Step 2: Process the upload using our CSV processor service
        print("🔄 Processing CSV file...")
        upload_info = await csv_processor.process_upload(file.filename, content)
        # This returns a dictionary with:
        # - original_filename, stored_filename, file_path
        # - size, columns, row_count, data_sample, dataframe
        
        df = upload_info["dataframe"]
        columns_info = upload_info["columns"]
        
        # Step 3: Run automatic analysis
        print("🔍 Running automatic analysis...")
        analysis_results = analytics_engine.analyze(df, columns_info)
        # This returns comprehensive analysis ready for the database
        
        # Step 4: Save upload to database
        print("💾 Saving to database...")
        new_upload = Upload(
            filename=upload_info["original_filename"],
            size=upload_info["size"],
            file_path=upload_info["file_path"],
            columns=upload_info["column_names_json"],
            row_count=upload_info["row_count"],
        )
        
        db.add(new_upload)
        await db.flush()  # Flush to get the ID assigned
        # flush() sends the SQL to the database but doesn't commit yet
        # This assigns the auto-increment ID to new_upload.id
        
        upload_id = new_upload.id
        print(f"✅ Upload saved with ID: {upload_id}")
        
        # Step 5: Save analysis results
        new_analysis = Analysis(
            upload_id=upload_id,
            summary_stats=analysis_results["summary_stats"],
            column_info=analysis_results["column_info"],
            chart_recommendations=analysis_results["chart_recommendations"],
            insights=analysis_results["insights"],
            data_sample=analysis_results["data_sample"],
            correlations=analysis_results["correlations"],
        )
        
        db.add(new_analysis)
        
        # Step 6: Commit both uploads and analysis
        await db.commit()
        print("✅ Analysis saved to database")
        
        # Step 7: Return response to client
        return {
            "success": True,
            "message": "File uploaded and analyzed successfully",
            "upload": {
                "id": upload_id,
                "filename": new_upload.filename,
                "size": new_upload.size,
                "row_count": new_upload.row_count,
                "columns": json.loads(new_upload.columns),
                "created_at": new_upload.created_at.isoformat() if new_upload.created_at else None,
            },
            "analysis": {
                "id": new_analysis.id,
                "summary": analysis_results["summary_stats"],
                "charts": analysis_results["chart_recommendations"],
                "insights": analysis_results["insights"],
                "correlations": analysis_results["correlations"],
            },
            "data_sample": analysis_results["data_sample"][:5],  # First 5 rows
        }
        
    except CSVProcessingError as e:
        # Handle CSV processing errors (invalid file, too large, etc.)
        await db.rollback()  # Rollback any database changes
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
        
    except Exception as e:
        # Handle any other errors
        await db.rollback()
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )

# -----------------------------------------------------------------------------
# ENDPOINT: List All Uploads
# -----------------------------------------------------------------------------
@router.get(
    "/",
    response_description="Get all uploaded files",
    response_model=List[dict],
)
async def list_uploads(
    skip: int = 0,
    # skip: Number of records to skip (for pagination)
    # Default is 0 (start from beginning)
    
    limit: int = 100,
    # limit: Maximum number of records to return
    # Default is 100
    
    db: AsyncSession = Depends(get_db),
):
    """
    Get a list of all uploaded files.
    
    Supports pagination with skip and limit parameters.
    Returns uploads in reverse chronological order (newest first).
    
    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        db: Database session
        
    Returns:
        List of upload summaries
    """
    # Build the query
    query = (
        select(Upload)
        .order_by(Upload.created_at.desc())
        # Order by created_at in descending order (newest first)
        .offset(skip)
        # Skip first N records
        .limit(limit)
        # Return at most N records
    )
    
    # Execute the query
    result = await db.execute(query)
    uploads = result.scalars().all()
    # scalars() extracts the actual Upload objects from the query result
    # .all() converts to a list
    
    # Convert to list of dictionaries
    return [
        {
            "id": upload.id,
            "filename": upload.filename,
            "size": upload.size,
            "row_count": upload.row_count,
            "columns_count": len(json.loads(upload.columns)) if upload.columns else 0,
            "created_at": upload.created_at.isoformat() if upload.created_at else None,
        }
        for upload in uploads
    ]

# -----------------------------------------------------------------------------
# ENDPOINT: Get Specific Upload
# -----------------------------------------------------------------------------
@router.get(
    "/{upload_id}",
    response_description="Get details of a specific upload",
)
async def get_upload(
    upload_id: int,
    # Path parameter: the ID from the URL
    # FastAPI automatically converts string to int
    
    db: AsyncSession = Depends(get_db),
):
    """
    Get detailed information about a specific upload.
    
    Includes the upload metadata and its analysis results.
    
    Args:
        upload_id: The ID of the upload
        db: Database session
        
    Returns:
        Upload details with analysis
        
    Raises:
        HTTPException: 404 if upload not found
    """
    # Query the database for this specific upload
    result = await db.execute(
        select(Upload).where(Upload.id == upload_id)
    )
    upload = result.scalar_one_or_none()
    # scalar_one_or_none() returns the object or None if not found
    # (as opposed to scalar_one() which raises an exception if not found)
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload with ID {upload_id} not found"
        )
    
    # Also get the analysis for this upload
    analysis_result = await db.execute(
        select(Analysis).where(Analysis.upload_id == upload_id)
    )
    analysis = analysis_result.scalar_one_or_none()
    
    return {
        "upload": {
            "id": upload.id,
            "filename": upload.filename,
            "size": upload.size,
            "row_count": upload.row_count,
            "columns": json.loads(upload.columns) if upload.columns else [],
            "created_at": upload.created_at.isoformat() if upload.created_at else None,
        },
        "analysis": analysis.to_dict() if analysis else None,
        # If analysis exists, convert to dictionary, otherwise None
    }

# -----------------------------------------------------------------------------
# ENDPOINT: Delete Upload
# -----------------------------------------------------------------------------
@router.delete(
    "/{upload_id}",
    response_description="Delete an upload and its analysis",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_upload(
    upload_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Delete an upload and all its associated data.
    
    This also:
    - Deletes the analysis results
    - Removes the file from disk
    
    Args:
        upload_id: The ID of the upload to delete
        db: Database session
        
    Returns:
        Nothing (204 No Content)
    """
    # Find the upload
    result = await db.execute(
        select(Upload).where(Upload.id == upload_id)
    )
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload with ID {upload_id} not found"
        )
    
    # Delete the file from disk
    try:
        import os
        os.remove(upload.file_path)
        print(f"🗑️  Deleted file: {upload.file_path}")
    except Exception as e:
        print(f"⚠️  Could not delete file: {e}")
        # Continue even if file deletion fails
    
    # Delete from database (cascading delete handles analysis)
    await db.delete(upload)
    await db.commit()
    
    print(f"✅ Deleted upload {upload_id}")
    
    # Return 204 No Content (success with no body)
    return None
