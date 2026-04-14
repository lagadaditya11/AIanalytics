# =============================================================================
# ANALYSIS MODEL - models/analysis.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This file defines the 'Analysis' database model.
# When a user uploads a CSV, we automatically analyze it and store the results.
# This model saves those analysis results so we don't have to re-analyze
# the same file every time.
#
# WHAT DOES IT STORE?
# -------------------
# - Summary statistics (mean, median, min, max, etc.)
# - Column information (types, unique values, null counts)
# - Generated charts/visualizations (as JSON configuration)
# - Insights detected (trends, outliers, correlations)
# - Relationship to the original upload
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
# JSON column type - PostgreSQL has native JSON support!
# This lets us store structured data without creating separate tables

from sqlalchemy.sql import func
# Database functions for timestamps

from app.database import Base
# Base class from our database module

import json
# Python's JSON library for handling JSON data

from typing import Optional, Dict, Any, List
# Type hints for better code clarity and IDE support

# -----------------------------------------------------------------------------
# ANALYSIS MODEL CLASS
# -----------------------------------------------------------------------------
class Analysis(Base):
    """
    Analysis model stores analytics results for uploaded CSV files.
    
    When a file is uploaded, we:
    1. Read the CSV using Pandas
    2. Calculate statistics (mean, std, etc.)
    3. Detect column types (numeric, categorical, datetime)
    4. Generate chart recommendations
    5. Detect insights (trends, correlations, outliers)
    6. Save all results in this model
    
    This lets us show analytics instantly without re-processing the file.
    """
    
    # -------------------------------------------------------------------------
    # TABLE CONFIGURATION
    # -------------------------------------------------------------------------
    __tablename__ = "analyses"
    # Plural of "analysis" is "analyses" (grammar note!)
    
    # -------------------------------------------------------------------------
    # COLUMNS
    # -------------------------------------------------------------------------
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    # Unique identifier for this analysis
    
    # Foreign Key - Links to the upload that was analyzed
    upload_id = Column(Integer, ForeignKey("uploads.id"), nullable=False)
    # ForeignKey creates a relationship to the uploads table
    # This ensures referential integrity (can't analyze non-existent upload)
    # nullable=False: Every analysis MUST be linked to an upload
    # 
    # In SQL: REFERENCES uploads(id)
    
    # Summary statistics (stored as JSON)
    summary_stats = Column(JSON, nullable=False)
    # JSON column stores Python dictionaries directly!
    # Example: {"sales": {"mean": 1000, "median": 950, "std": 200, "min": 100, "max": 5000}}
    # We use JSON because the structure varies based on CSV columns
    
    # Column information (stored as JSON)
    column_info = Column(JSON, nullable=False)
    # Stores detailed info about each column:
    # Example: [
    #   {"name": "date", "type": "datetime", "unique": 365, "nulls": 0},
    #   {"name": "sales", "type": "numeric", "unique": 500, "nulls": 2}
    # ]
    
    # Recommended charts/visualizations (stored as JSON)
    chart_recommendations = Column(JSON, nullable=False)
    # Stores chart configurations that the frontend should render
    # Example: [
    #   {"type": "line", "x": "date", "y": "sales", "title": "Sales Over Time"},
    #   {"type": "bar", "x": "region", "y": "sales", "title": "Sales by Region"}
    # ]
    
    # Detected insights (stored as JSON)
    insights = Column(JSON, nullable=True)
    # Stores auto-detected insights:
    # Example: [
    #   {"type": "trend", "description": "Sales increased by 15% over 6 months"},
    #   {"type": "outlier", "description": "December sales are 3x higher than average"}
    # ]
    
    # Raw data sample (first few rows as JSON)
    data_sample = Column(JSON, nullable=True)
    # Stores a preview of the data (first 5-10 rows)
    # This lets us show a data table without re-reading the CSV
    
    # Correlation matrix (for numeric columns)
    correlations = Column(JSON, nullable=True)
    # Stores correlation coefficients between numeric columns
    # Example: {"sales_vs_marketing": 0.85, "sales_vs_temperature": 0.12}
    
    # Timestamp when analysis was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Automatically set when record is created
    
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    # Automatically updated when record changes
    
    # -------------------------------------------------------------------------
    # RELATIONSHIPS
    # -------------------------------------------------------------------------
    # upload = relationship("Upload", back_populates="analyses")
    # Uncomment to enable relationship:
    # This would let you do: analysis.upload to get the related upload
    # And: upload.analyses to get all analyses for an upload
    
    # -------------------------------------------------------------------------
    # REPRESENTATION
    # -------------------------------------------------------------------------
    def __repr__(self):
        """String representation of the analysis."""
        return f"<Analysis(id={self.id}, upload_id={self.upload_id})>"
    
    # -------------------------------------------------------------------------
    # HELPER METHODS
    # -------------------------------------------------------------------------
    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the analysis.
        
        Returns:
            Dictionary with key information
        """
        return {
            "id": self.id,
            "upload_id": self.upload_id,
            "column_count": len(self.column_info) if self.column_info else 0,
            "chart_count": len(self.chart_recommendations) if self.chart_recommendations else 0,
            "insight_count": len(self.insights) if self.insights else 0,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
    
    def get_numeric_columns(self) -> List[str]:
        """
        Get names of numeric columns from the analysis.
        
        Returns:
            List of column names that contain numbers
        """
        if not self.column_info:
            return []
        
        return [
            col["name"] 
            for col in self.column_info 
            if col.get("type") == "numeric"
        ]
    
    def get_categorical_columns(self) -> List[str]:
        """
        Get names of categorical (text) columns.
        
        Returns:
            List of column names that contain categories/text
        """
        if not self.column_info:
            return []
        
        return [
            col["name"]
            for col in self.column_info
            if col.get("type") in ["categorical", "text"]
        ]
    
    def get_top_insights(self, n: int = 3) -> List[Dict]:
        """
        Get the top N insights.
        
        Args:
            n: Number of insights to return
            
        Returns:
            List of insight dictionaries
        """
        if not self.insights:
            return []
        
        return self.insights[:n]
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the entire analysis to a dictionary.
        
        This is perfect for sending to the frontend as JSON.
        
        Returns:
            Dictionary with all analysis data
        """
        return {
            "id": self.id,
            "upload_id": self.upload_id,
            "summary_stats": self.summary_stats,
            "column_info": self.column_info,
            "chart_recommendations": self.chart_recommendations,
            "insights": self.insights,
            "data_sample": self.data_sample,
            "correlations": self.correlations,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def create_analysis_from_results(
    upload_id: int,
    results: Dict[str, Any]
) -> Analysis:
    """
    Factory function to create an Analysis from analytics engine results.
    
    This makes it easy to create an Analysis object from the dictionary
    returned by our analytics engine.
    
    Args:
        upload_id: ID of the upload that was analyzed
        results: Dictionary from analytics engine containing all results
        
    Returns:
        New Analysis object (not yet saved to database)
        
    Usage:
        results = analytics_engine.analyze_csv(file_path)
        analysis = create_analysis_from_results(upload_id, results)
        db.add(analysis)
        await db.commit()
    """
    return Analysis(
        upload_id=upload_id,
        summary_stats=results.get("summary_stats", {}),
        column_info=results.get("column_info", []),
        chart_recommendations=results.get("chart_recommendations", []),
        insights=results.get("insights", []),
        data_sample=results.get("data_sample", []),
        correlations=results.get("correlations", {}),
    )
