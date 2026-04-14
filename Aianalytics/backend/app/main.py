# =============================================================================
# MAIN APPLICATION ENTRY POINT - main.py######3
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This is the entry point of our FastAPI application. When you run the server,
# this is the file that gets executed first. It:
# 1. Creates the FastAPI application instance
# 2. Sets up middleware (like CORS for frontend communication)
# 3. Includes all the routers (API endpoints)
# 4. Defines startup and shutdown events
# 5. Configures the application
#
# HOW TO RUN:
# -----------
# From the backend directory:
#   uvicorn app.main:app --reload
#
# Breakdown:
#   uvicorn        - The ASGI server that runs our app
#   app.main:app   - "In the app/main.py file, look for variable 'app'"
#   --reload       - Auto-restart when code changes (dev only!)
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from fastapi import FastAPI
# FastAPI: The main class that creates our web application
# It's like the blueprint for our API

from fastapi.middleware.cors import CORSMiddleware
# CORS = Cross-Origin Resource Sharing
# This middleware allows our frontend (on a different port) to talk to our backend
# Without this, browsers block requests for security reasons

from fastapi.staticfiles import StaticFiles
# StaticFiles: Serves static files like images, CSS, JavaScript
# We use this to serve uploaded files

import uvicorn
# Uvicorn is the ASGI server (the thing that actually runs our app)

import os
# For file system operations

# Import our application components
from app.config import APP_NAME, DEBUG, API_PREFIX, ALLOWED_ORIGINS, UPLOAD_DIR
# Configuration settings we defined earlier

from app.database import init_db
# Database initialization function

# Import our routers
from app.routers import uploads, analytics
# These contain our API endpoint definitions

# -----------------------------------------------------------------------------
# CREATE FASTAPI APPLICATION
# -----------------------------------------------------------------------------
# This is the core of our application - everything else plugs into this
app = FastAPI(
    title=APP_NAME,
    # The name shown in API documentation
    
    description="Automatic analytics generation for CSV files",
    # Description shown in API documentation
    
    version="1.0.0",
    # API version
    
    docs_url="/docs",
    # URL for automatic API documentation (Swagger UI)
    # Visit http://localhost:8000/docs to see interactive API docs!
    
    redoc_url="/redoc",
    # Alternative documentation (ReDoc)
    # Visit http://localhost:8000/redoc
    
    debug=DEBUG,
    # Enable debug mode (shows detailed errors, auto-reload)
)

# -----------------------------------------------------------------------------
# SETUP CORS MIDDLEWARE
# -----------------------------------------------------------------------------
# CORS allows our frontend (React on port 5173) to communicate with
# our backend (FastAPI on port 8000). Without this, the browser blocks
# the requests for security reasons.

app.add_middleware(
    CORSMiddleware,
    # The middleware class
    
    allow_origins=ALLOWED_ORIGINS,
    # List of origins (websites) allowed to make requests
    # In development: ["http://localhost:5173"]
    # In production: add your domain here
    
    allow_credentials=True,
    # Allow cookies to be sent with requests
    # Important if we add authentication later
    
    allow_methods=["*"],
    # Allowed HTTP methods: GET, POST, PUT, DELETE, etc.
    # "*" means allow all methods
    
    allow_headers=["*"],
    # Allowed HTTP headers
    # "*" means allow all headers
)

# -----------------------------------------------------------------------------
# MOUNT STATIC FILES
# -----------------------------------------------------------------------------
# This allows files in the uploads directory to be accessed via URLs
# Example: http://localhost:8000/uploads/data_2024-01-15_abc123.csv

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
# "/uploads" is the URL path
# UPLOAD_DIR is the file system directory
# name="uploads" is an internal identifier

# -----------------------------------------------------------------------------
# INCLUDE ROUTERS
# -----------------------------------------------------------------------------
# Routers define our API endpoints. We include them here so FastAPI knows
# about all the endpoints in our application.

# Uploads router (file upload, list, delete)
app.include_router(
    uploads.router,
    prefix=API_PREFIX,
    # All uploads endpoints will be at /api/v1/uploads
    tags=["uploads"]
)

# Analytics router (get analysis results)
app.include_router(
    analytics.router,
    prefix=API_PREFIX,
    # All analytics endpoints will be at /api/v1/analytics
    tags=["analytics"]
)

# -----------------------------------------------------------------------------
# STARTUP EVENT
# -----------------------------------------------------------------------------
# This code runs when the application starts
# We use it to initialize the database

@app.on_event("startup")
async def startup_event():
    """
    Code that runs when the application starts.
    
    Initializes the database by creating tables if they don't exist.
    """
    print("🚀 Starting AutoAnalytics backend...")
    print("📊 Initializing database...")
    
    try:
        await init_db()
        # Create all database tables if they don't exist
        print("✅ Database initialized successfully!")
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        print("⚠️  Make sure PostgreSQL is running: docker-compose up -d")
        # Don't raise - app might still work for testing

# -----------------------------------------------------------------------------
# SHUTDOWN EVENT
# -----------------------------------------------------------------------------
# Code that runs when the application stops

@app.on_event("shutdown")
async def shutdown_event():
    """
    Code that runs when the application shuts down.
    """
    print("👋 Shutting down AutoAnalytics backend...")

# -----------------------------------------------------------------------------
# ROOT ENDPOINT
# -----------------------------------------------------------------------------
# A simple endpoint to check if the API is running

@app.get("/")
async def root():
    """
    Root endpoint - returns basic API info.
    
    Useful for health checks and verifying the API is running.
    """
    return {
        "message": f"Welcome to {APP_NAME} API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }

# -----------------------------------------------------------------------------
# HEALTH CHECK ENDPOINT
# -----------------------------------------------------------------------------
# Used by monitoring tools and load balancers to check if the app is healthy

@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns 200 OK if the server is running.
    Used by monitoring tools, load balancers, etc.
    """
    return {
        "status": "healthy",
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }

# -----------------------------------------------------------------------------
# RUN THE APPLICATION (for development)
# -----------------------------------------------------------------------------
# This allows running the app directly: python app/main.py
# In production, you'd use: uvicorn app.main:app --host 0.0.0.0 --port 8000

if __name__ == "__main__":
    # Only runs if this file is executed directly (not imported)
    
    print("Starting development server...")
    print("Visit http://localhost:8000/docs for API documentation")
    
    uvicorn.run(
        "app.main:app",
        # The app to run (module:variable)
        
        host="0.0.0.0",
        # Listen on all network interfaces
        # "127.0.0.1" would only allow local connections
        
        port=8000,
        # Port to run on
        
        reload=True,
        # Auto-reload when code changes (development only!)
        
        log_level="info"
        # Logging verbosity
    )
