# =============================================================================
# CONFIGURATION FILE - config.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This file manages all configuration settings for our application.
# Instead of hardcoding values (like database URLs) throughout our code,
# we centralize them here. This makes the app easier to configure and
# keeps secrets (like passwords) out of our code.
#
# WHY USE A CONFIG FILE?
# ----------------------
# 1. Single source of truth for settings
# 2. Different configs for dev vs production
# 3. Keep sensitive data (passwords) out of code
# 4. Easy to change without touching business logic
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
import os
# Python's built-in library for interacting with the operating system
# We'll use it to read environment variables

from pathlib import Path
# pathlib is a modern way to work with file paths in Python
# It's better than using strings because it works on all operating systems
# (Windows uses \\, Mac/Linux use / - pathlib handles both)

# -----------------------------------------------------------------------------
# BASE DIRECTORY SETUP
# -----------------------------------------------------------------------------
# Get the absolute path to the directory containing this file
# This ensures that file paths work regardless of where we run the app from
BASE_DIR = Path(__file__).resolve().parent
# __file__ is the path to this current file (config.py)
# .parent gets the directory containing config.py (the 'app' folder)
# .resolve() converts it to an absolute path (removes any ".." etc.)

# Get the backend directory (one level up from app)
BACKEND_DIR = BASE_DIR.parent

# Define where uploaded files will be stored
UPLOAD_DIR = BACKEND_DIR / "uploads"
# The / operator joins paths - works on all operating systems!

# -----------------------------------------------------------------------------
# DATABASE CONFIGURATION
# -----------------------------------------------------------------------------
# PostgreSQL connection string
# Format: postgresql+asyncpg://user:password@host:port/database
# 
# We use os.environ.get() to read from environment variables.
# This is a security best practice - never hardcode passwords!
#
# For local development, you can set these in a .env file or export them:
# export DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/autoanalytics"
# 
# asyncpg is the async PostgreSQL driver we specified in requirements.txt

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    # Default value if environment variable is not set
    "postgresql+asyncpg://postgres:password@localhost:5432/autoanalytics"
)

# Alternative: you can also construct the URL from individual parts
# This is more flexible if you want to change just one part
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "password")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "autoanalytics")

# Construct URL from parts (commented out, just showing the technique)
# DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# -----------------------------------------------------------------------------
# APPLICATION SETTINGS
# -----------------------------------------------------------------------------
APP_NAME = "AutoAnalytics"
# The name of our application - used in API docs, emails, etc.

DEBUG = os.environ.get("DEBUG", "true").lower() == "true"
# Debug mode shows detailed error messages and enables auto-reload
# In production, this should be false for security

API_PREFIX = "/api/v1"
# All our API endpoints will be prefixed with this
# This is a REST API best practice - allows versioning
# Example: /api/v1/uploads, /api/v1/analytics

# -----------------------------------------------------------------------------
# FILE UPLOAD SETTINGS
# -----------------------------------------------------------------------------
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB in bytes
# Limit upload size to prevent abuse and server overload

ALLOWED_EXTENSIONS = {".csv"}
# Only allow CSV files (for now, as requested)

# -----------------------------------------------------------------------------
# CORS SETTINGS
# -----------------------------------------------------------------------------
# CORS (Cross-Origin Resource Sharing) allows our frontend to communicate
# with our backend even though they run on different ports
# In development: frontend on port 5173, backend on port 8000

ALLOWED_ORIGINS = [
    "http://localhost:5173",  # Vite dev server (frontend)
    "http://localhost:3000",  # Alternative React dev server
]
# When you deploy, add your production domain here too

# -----------------------------------------------------------------------------
# ENSURE UPLOAD DIRECTORY EXISTS
# -----------------------------------------------------------------------------
# Create the uploads directory if it doesn't exist
# This prevents errors when trying to save files
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# parents=True: create parent directories if needed
# exist_ok=True: don't error if directory already exists
