# =============================================================================
# CSV PROCESSOR SERVICE - services/csv_processor.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This service handles all CSV file operations:
# - Reading CSV files into memory
# - Validating CSV structure
# - Detecting column types
# - Getting basic file statistics
# - Generating unique filenames
#
# WHY A SEPARATE SERVICE?
# -----------------------
# In software architecture, we separate concerns:
# - API routers handle HTTP requests/responses
# - Services handle business logic
# - Models handle data structure
#
# This CSV processor doesn't know about HTTP - it just works with files!
# This makes it reusable and easier to test.
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
import pandas as pd
# Pandas is Python's #1 data manipulation library
# It provides DataFrames - like Excel tables but for code

import os
# Operating system module for file path operations

import uuid
# UUID = Universally Unique Identifier
# Generates unique IDs that won't collide, perfect for filenames

import json
# For converting Python objects to JSON strings

from pathlib import Path
# Modern way to handle file paths (works on all OS)

from typing import Dict, List, Any, Tuple, Optional
# Type hints for better code documentation and IDE support

from datetime import datetime
# For timestamping files

# Import our configuration
from app.config import UPLOAD_DIR, MAX_FILE_SIZE, ALLOWED_EXTENSIONS

# -----------------------------------------------------------------------------
# CUSTOM EXCEPTIONS
# -----------------------------------------------------------------------------
class CSVProcessingError(Exception):
    """Base exception for CSV processing errors."""
    pass

class InvalidCSVError(CSVProcessingError):
    """Raised when CSV file is invalid or corrupted."""
    pass

class FileTooLargeError(CSVProcessingError):
    """Raised when file exceeds size limit."""
    pass

class UnsupportedFileError(CSVProcessingError):
    """Raised when file type is not supported."""
    pass

# -----------------------------------------------------------------------------
# CSV PROCESSOR CLASS
# -----------------------------------------------------------------------------
class CSVProcessor:
    """
    Service class for processing CSV files.
    
    This class provides methods to:
    - Validate uploaded files (size, extension)
    - Save files to disk with unique names
    - Read and analyze CSV content
    - Detect column types
    
    Example usage:
        processor = CSVProcessor()
        info = await processor.process_upload(uploaded_file)
        # Returns: {filename, file_path, columns, row_count, ...}
    """
    
    def __init__(self):
        """
        Initialize the CSV processor.
        
        Currently just ensures the upload directory exists.
        We could add configuration options here if needed.
        """
        # Ensure upload directory exists
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, filename: str, size: int) -> None:
        """
        Validate a file before processing.
        
        Args:
            filename: Original filename from upload
            size: File size in bytes
            
        Raises:
            UnsupportedFileError: If file extension is not allowed
            FileTooLargeError: If file exceeds MAX_FILE_SIZE
            
        Why validate before saving?
        ---------------------------
        - Save disk space by rejecting bad files early
        - Provide clear error messages to user
        - Prevent security issues
        """
        # Check file extension
        file_extension = Path(filename).suffix.lower()
        # Path(filename).suffix gets the file extension including the dot
        # .lower() makes it lowercase so ".CSV" and ".csv" both work
        
        if file_extension not in ALLOWED_EXTENSIONS:
            allowed = ", ".join(ALLOWED_EXTENSIONS)
            raise UnsupportedFileError(
                f"File type '{file_extension}' not supported. "
                f"Allowed types: {allowed}"
            )
        
        # Check file size
        if size > MAX_FILE_SIZE:
            max_mb = MAX_FILE_SIZE / (1024 * 1024)
            actual_mb = size / (1024 * 1024)
            raise FileTooLargeError(
                f"File too large ({actual_mb:.2f} MB). "
                f"Maximum size: {max_mb:.2f} MB"
            )
    
    def generate_unique_filename(self, original_filename: str) -> str:
        """
        Generate a unique filename for storing the uploaded file.
        
        Why use unique filenames?
        -------------------------
        1. Prevent filename collisions (two users uploading "data.csv")
        2. Prevent directory traversal attacks (filenames like "../../../etc/passwd")
        3. Make it easy to organize by date
        
        Args:
            original_filename: Original name from user
            
        Returns:
            Unique filename like "data_2024-01-15_a1b2c3d4.csv"
        """
        # Extract the file extension
        extension = Path(original_filename).suffix
        # Path("file.csv").suffix = ".csv"
        
        # Generate unique ID (first 8 chars are enough for uniqueness)
        unique_id = uuid.uuid4().hex[:8]
        # uuid4() generates a random UUID
        # .hex converts to hexadecimal string (32 chars)
        # [:8] takes first 8 characters
        
        # Get current date for organization
        date_str = datetime.now().strftime("%Y-%m-%d")
        # strftime formats the date as a string
        # %Y = 4-digit year, %m = month, %d = day
        
        # Build filename: date_uuid.extension
        # Example: "2024-01-15_a1b2c3d4.csv"
        filename = f"{date_str}_{unique_id}{extension}"
        
        return filename
    
    def save_file(self, file_content: bytes, filename: str) -> Path:
        """
        Save uploaded file content to disk.
        
        Args:
            file_content: Raw bytes from the uploaded file
            filename: Unique filename to save as
            
        Returns:
            Path object pointing to saved file
            
        Note:
            We save as bytes, not text, to handle any encoding properly.
            Pandas will handle encoding detection when reading.
        """
        # Build full path
        file_path = UPLOAD_DIR / filename
        
        # Write file to disk
        # 'wb' mode = Write Binary (preserves exact bytes)
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return file_path
    
    def read_csv(self, file_path: Path) -> pd.DataFrame:
        """
        Read a CSV file into a Pandas DataFrame.
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Pandas DataFrame containing the data
            
        Raises:
            InvalidCSVError: If file cannot be read as CSV
            
        What is a DataFrame?
        --------------------
        A DataFrame is like an Excel spreadsheet in code:
        - Rows are numbered (0, 1, 2, ...)
        - Columns have names ("date", "sales", etc.)
        - You can do calculations on entire columns at once
        """
        try:
            # Try to read with default settings
            df = pd.read_csv(file_path)
            # pd.read_csv() is smart - it auto-detects:
            # - Delimiter (comma, semicolon, tab)
            # - Header row (usually row 0)
            # - Data types
            
            return df
            
        except pd.errors.EmptyDataError:
            # File exists but has no data
            raise InvalidCSVError("The uploaded file is empty")
            
        except pd.errors.ParserError as e:
            # File is not valid CSV format
            raise InvalidCSVError(f"Invalid CSV format: {str(e)}")
            
        except Exception as e:
            # Any other error
            raise InvalidCSVError(f"Could not read CSV file: {str(e)}")
    
    def detect_column_types(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Analyze each column and detect its data type.
        
        This is crucial for choosing the right visualizations:
        - Numeric columns (numbers) → Line charts, bar charts
        - Categorical columns (categories) → Pie charts, grouped bars
        - Datetime columns (dates) → Time series charts
        
        Args:
            df: Pandas DataFrame to analyze
            
        Returns:
            List of dictionaries with column info:
            [
                {"name": "date", "type": "datetime", "unique": 365, "nulls": 0},
                {"name": "sales", "type": "numeric", "unique": 500, "nulls": 2}
            ]
        """
        columns_info = []
        
        for column in df.columns:
            # Get column data
            col_data = df[column]
            
            # Basic stats
            unique_count = col_data.nunique()
            # nunique() = number of unique values
            
            null_count = col_data.isnull().sum()
            # isnull() creates True/False for each cell (True if null)
            # sum() counts True values (True = 1, False = 0)
            
            # Detect type
            dtype = str(col_data.dtype)
            # Pandas dtypes: int64, float64, object, datetime64[ns], etc.
            
            if 'datetime' in dtype:
                col_type = "datetime"
            elif 'int' in dtype or 'float' in dtype:
                col_type = "numeric"
            elif col_data.dtype == 'object':
                # Object type could be text or categories
                # Check if it's likely categorical (few unique values)
                total_rows = len(df)
                unique_ratio = unique_count / total_rows if total_rows > 0 else 0
                
                if unique_ratio < 0.1 and unique_count <= 50:
                    # Less than 10% unique AND max 50 categories
                    col_type = "categorical"
                else:
                    col_type = "text"
            else:
                col_type = "text"
            
            columns_info.append({
                "name": column,
                "type": col_type,
                "dtype": dtype,  # Original pandas dtype
                "unique_count": int(unique_count),
                "null_count": int(null_count),
                "sample_values": col_data.dropna().head(3).tolist()
                # Get first 3 non-null values as examples
            })
        
        return columns_info
    
    async def process_upload(self, filename: str, content: bytes) -> Dict[str, Any]:
        """
        Main method to process an uploaded CSV file.
        
        This is the "orchestrator" method that calls other methods in order:
        1. Validate the file
        2. Generate unique filename
        3. Save to disk
        4. Read and analyze
        5. Return comprehensive info
        
        Args:
            filename: Original filename from upload
            content: Raw file content as bytes
            
        Returns:
            Dictionary with:
            - original_filename: Original name
            - stored_filename: Unique name we saved it as
            - file_path: Full path on disk
            - size: File size in bytes
            - columns: List of column info
            - row_count: Number of data rows
            - data_sample: First 5 rows as dict
            
        This is an async method because it might take time for large files.
        The 'async' keyword lets other requests run while this processes.
        """
        # Get file size
        size = len(content)
        
        # Step 1: Validate
        self.validate_file(filename, size)
        
        # Step 2: Generate unique filename
        stored_filename = self.generate_unique_filename(filename)
        
        # Step 3: Save to disk
        file_path = self.save_file(content, stored_filename)
        
        # Step 4: Read CSV into DataFrame
        df = self.read_csv(file_path)
        
        # Step 5: Analyze structure
        columns_info = self.detect_column_types(df)
        
        # Step 6: Get data sample (first 5 rows)
        # Convert to dictionary with records orientation
        # orient='records' = [{col1: val1, col2: val2}, ...]
        data_sample = df.head(5).to_dict(orient='records')
        
        # Step 7: Get column names as JSON string (for database storage)
        column_names = df.columns.tolist()
        
        # Return all information
        return {
            "original_filename": filename,
            "stored_filename": stored_filename,
            "file_path": str(file_path),
            "size": size,
            "columns": columns_info,
            "column_names": column_names,
            "column_names_json": json.dumps(column_names),
            "row_count": len(df),
            "data_sample": data_sample,
            "dataframe": df  # Include the actual DataFrame for further processing
        }
    
    def get_file_info(self, file_path: Path) -> Dict[str, Any]:
        """
        Get information about an already-saved file.
        
        Useful when you want to re-analyze a file without re-uploading.
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Dictionary with file information
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Read the file
        df = self.read_csv(file_path)
        
        # Get file stats
        stat = file_path.stat()
        
        return {
            "file_path": str(file_path),
            "filename": file_path.name,
            "size": stat.st_size,
            "columns": df.columns.tolist(),
            "row_count": len(df),
            "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }

# -----------------------------------------------------------------------------
# SINGLETON INSTANCE
# -----------------------------------------------------------------------------
# Create a single instance that can be imported and used across the app
# This is a simple form of dependency injection
csv_processor = CSVProcessor()

# -----------------------------------------------------------------------------
# USAGE EXAMPLE
# -----------------------------------------------------------------------------
# async def handle_upload(file):
#     try:
#         processor = CSVProcessor()
#         result = await processor.process_upload(file.filename, file.content)
#         print(f"Processed {result['row_count']} rows")
#         return result
#     except UnsupportedFileError as e:
#         print(f"Invalid file: {e}")
#     except InvalidCSVError as e:
#         print(f"CSV error: {e}")
