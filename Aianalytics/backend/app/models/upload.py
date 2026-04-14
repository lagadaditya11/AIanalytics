# =============================================================================
# UPLOAD MODEL - models/upload.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This file defines the 'Upload' database model using SQLAlchemy.
# A model represents a table in our database - in this case, the 'uploads'
# table stores information about uploaded CSV files.
#
# WHAT IS AN ORM?
# ---------------
# ORM = Object-Relational Mapping
# Instead of writing SQL like:
#   CREATE TABLE uploads (id SERIAL PRIMARY KEY, filename VARCHAR(255), ...)
# 
# We write Python classes:
#   class Upload(Base):
#       id = Column(Integer, primary_key=True)
#       filename = Column(String(255))
#
# The ORM automatically converts between Python objects and database rows!
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from sqlalchemy import Column, Integer, String, DateTime, Text, BigInteger
# Column: Defines a column in the database table
# Integer, String, DateTime, Text, BigInteger: Data types for columns

from sqlalchemy.sql import func
# func provides database functions like now() for timestamps

from app.database import Base
# Import the Base class from our database setup
# All models must inherit from this Base to be recognized by SQLAlchemy

from datetime import datetime
# Python's datetime module for type hints

# -----------------------------------------------------------------------------
# UPLOAD MODEL CLASS
# -----------------------------------------------------------------------------
class Upload(Base):
    """
    Upload model represents uploaded CSV files.
    
    Each time a user uploads a file, we create an Upload record to track:
    - What the file is (name, size)
    - Where it's stored (file path)
    - When it was uploaded
    - What columns it contains
    
    This is a SQLAlchemy model, which means:
    - It automatically maps to a database table called 'uploads'
    - Each attribute becomes a column in that table
    - We can query it like: db.query(Upload).filter(Upload.id == 1)
    """
    
    # -------------------------------------------------------------------------
    # TABLE CONFIGURATION
    # -------------------------------------------------------------------------
    __tablename__ = "uploads"
    # The name of the database table. By convention, use plural lowercase.
    # SQLAlchemy will create a table called "uploads" with columns matching
    # the attributes defined below.
    
    # -------------------------------------------------------------------------
    # COLUMNS
    # -------------------------------------------------------------------------
    
    # Primary Key - Unique identifier for each upload
    id = Column(Integer, primary_key=True, index=True)
    # Integer: The data type in the database
    # primary_key=True: This is the main identifier for the row
    # index=True: Creates a database index for faster lookups
    # 
    # Think of 'id' like a row number - every upload gets a unique number
    # starting from 1, 2, 3, etc.
    
    # Original filename (as uploaded by user)
    filename = Column(String(255), nullable=False)
    # String(255): Variable-length text, max 255 characters
    # nullable=False: This column MUST have a value (NOT NULL in SQL)
    # We store the original filename so we can show it in the UI
    
    # File size in bytes
    size = Column(BigInteger, nullable=False)
    # BigInteger: For large numbers (files can be several GB)
    # We store size to show "File size: 2.5 MB" in the UI
    # and potentially to limit uploads
    
    # Where the file is stored on our server
    file_path = Column(String(500), nullable=False)
    # We don't store the file IN the database (that would be inefficient)
    # Instead, we store files on disk and save the path here
    # Example: "uploads/data_2024_01_15_abc123.csv"
    
    # Columns in the CSV (stored as JSON string)
    columns = Column(Text, nullable=False)
    # Text: Unlimited length text field
    # We store column names as a JSON string like: '["date", "sales", "region"]'
    # This helps us know what data is available without reading the file again
    
    # Number of rows in the CSV
    row_count = Column(Integer, nullable=False)
    # Store how many data rows the file contains
    # Useful for showing "File contains 5,000 records"
    
    # Timestamp when upload was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # DateTime: Stores date and time
    # timezone=True: Stores timezone info (important for global apps)
    # server_default=func.now(): Automatically set to current time when created
    # This is set by the database server, not Python
    
    # Timestamp when upload was last updated
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    # onupdate=func.now(): Automatically updates whenever the row changes
    # Good for tracking when files were re-analyzed or modified
    
    # -------------------------------------------------------------------------
    # RELATIONSHIPS (optional, uncomment if needed)
    # -------------------------------------------------------------------------
    # We could add relationships here, for example:
    # 
    # from sqlalchemy.orm import relationship
    # analyses = relationship("Analysis", back_populates="upload")
    # 
    # This would let us do: upload.analyses to get all analyses for this upload
    # And: analysis.upload to get the upload for an analysis
    # 
    # For now, we keep it simple without relationships.
    
    # -------------------------------------------------------------------------
    # REPRESENTATION
    # -------------------------------------------------------------------------
    def __repr__(self):
        """
        This method defines how the object appears when printed or logged.
        
        Example:
            upload = Upload(filename="sales.csv", size=1024)
            print(upload)  # Output: <Upload(id=None, filename='sales.csv')>
        
        The 'id=None' will show the actual ID once the object is saved to DB.
        """
        return f"<Upload(id={self.id}, filename='{self.filename}')>"
    
    # -------------------------------------------------------------------------
    # HELPER METHODS
    # -------------------------------------------------------------------------
    def get_size_formatted(self) -> str:
        """
        Convert size in bytes to human-readable format.
        
        Returns:
            String like "2.5 MB" or "500 KB"
        
        Example:
            upload.size = 2_500_000
            upload.get_size_formatted()  # Returns "2.38 MB"
        """
        # _ in numbers is just for readability (Python ignores it)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.size < 1024:
                return f"{self.size:.2f} {unit}"
            self.size /= 1024
        return f"{self.size:.2f} TB"
    
    def to_dict(self) -> dict:
        """
        Convert the model to a dictionary.
        
        This is useful for:
        - Sending as JSON in API responses
        - Converting to frontend-friendly format
        - Logging
        
        Returns:
            Dictionary with all column values
        """
        return {
            "id": self.id,
            "filename": self.filename,
            "size": self.size,
            "size_formatted": self.get_size_formatted(),
            "file_path": self.file_path,
            "columns": self.columns,  # You might want json.loads() this
            "row_count": self.row_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

# -----------------------------------------------------------------------------
# USAGE EXAMPLE (commented out - for learning)
# -----------------------------------------------------------------------------
# Here's how you would use this model in your code:

# from app.database import get_db
# from sqlalchemy import select
# 
# async def create_upload_example():
#     async for db in get_db():  # Get database session
#         # Create a new upload object
#         new_upload = Upload(
#             filename="sales_data.csv",
#             size=1024000,
#             file_path="uploads/sales_data_abc123.csv",
#             columns='["date", "product", "sales", "region"]',
#             row_count=5000
#         )
#         
#         # Add to database (not committed yet)
#         db.add(new_upload)
#         
#         # Commit the transaction
#         await db.commit()
#         
#         # Now new_upload.id will have the auto-generated ID
#         print(f"Created upload with ID: {new_upload.id}")
# 
# async def get_upload_example(upload_id: int):
#     async for db in get_db():
#         # Query the database
#         result = await db.execute(
#             select(Upload).where(Upload.id == upload_id)
#         )
#         upload = result.scalar_one_or_none()
#         
#         if upload:
#             print(f"Found: {upload.filename}")
#         else:
#             print("Upload not found")
