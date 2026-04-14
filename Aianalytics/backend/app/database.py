# =============================================================================
# DATABASE FILE - database.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This file sets up SQLAlchemy, which is Python's most popular ORM
# (Object-Relational Mapper). An ORM lets us work with database tables
# as if they were Python classes and objects.
#
# WHY USE SQLALCHEMY?
# -------------------
# Instead of writing SQL like:
#   INSERT INTO uploads (filename, size) VALUES ('data.csv', 1024);
# 
# We write Python like:
#   upload = Upload(filename='data.csv', size=1024)
#   db.add(upload)
#   db.commit()
#
# Benefits:
# - More readable code
# - Database agnostic (works with PostgreSQL, MySQL, SQLite, etc.)
# - Automatic data validation
# - Handles connections and transactions
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
# SQLAlchemy 2.0+ supports async/await for better performance
# create_async_engine: Creates a database connection pool
# AsyncSession: Manages database transactions asynchronously
# async_sessionmaker: Factory for creating AsyncSession instances

from sqlalchemy.orm import declarative_base
# declarative_base: Creates a base class for our models
# All our database models will inherit from this base

# Import our configuration
from app.config import DATABASE_URL

# -----------------------------------------------------------------------------
# DATABASE ENGINE SETUP
# -----------------------------------------------------------------------------
# The engine is the "brain" of SQLAlchemy - it manages database connections
# Think of it like a connection pool that can handle multiple requests

engine = create_async_engine(
    DATABASE_URL,
    # The connection string from our config (points to PostgreSQL)
    
    echo=False
    # echo=True would print every SQL query to the console (good for debugging)
    # Set to False in production for cleaner logs
)

# -----------------------------------------------------------------------------
# SESSION SETUP
# -----------------------------------------------------------------------------
# A "session" is like a conversation with the database.
# We create a session, perform operations (add, update, delete), then commit.
# 
# Sessions ensure that:
# - Multiple operations can be grouped (transactions)
# - Changes don't happen until we commit (safety)
# - Connections are properly closed when done

AsyncSessionLocal = async_sessionmaker(
    engine,
    # The engine to use for connections
    
    class_=AsyncSession,
    # Use the async version of Session
    
    expire_on_commit=False
    # Don't expire objects after commit - keeps them usable
    # In async code, we often want to keep objects after the session closes
)

# -----------------------------------------------------------------------------
# BASE MODEL CLASS
# -----------------------------------------------------------------------------
# This is the foundation that all our database models will build on.
# When we create a model (like Upload or Analysis), we inherit from Base.
# Base provides:
# - Table name management
# - Column definitions
# - Query capabilities

Base = declarative_base()

# -----------------------------------------------------------------------------
# DATABASE DEPENDENCY (for FastAPI)
# -----------------------------------------------------------------------------
# FastAPI uses "dependency injection" to provide resources to API endpoints.
# This function will be used as a dependency that provides database sessions.
#
# HOW IT WORKS:
# ------------
# 1. API endpoint requests a database session via dependency
# 2. This function creates a new session
# 3. The endpoint uses the session to query/update data
# 4. After the endpoint finishes, the session automatically closes
# 5. Changes are committed or rolled back based on success/failure

async def get_db():
    """
    Dependency that provides a database session to API endpoints.
    
    Usage in an API endpoint:
        @router.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            # db is now a database session
            items = await db.execute(select(Item))
            return items.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        # 'async with' ensures the session is properly closed
        # even if an error occurs
        
        try:
            yield session
            # 'yield' provides the session to the endpoint
            # When the endpoint finishes, execution continues here
            
            await session.commit()
            # Automatically commit if no exceptions occurred
            
        except Exception:
            await session.rollback()
            # Roll back any changes if there was an error
            # This keeps the database consistent
            raise
            # Re-raise the exception so FastAPI can handle it
            
        finally:
            await session.close()
            # Always close the session, even if there was an error

# -----------------------------------------------------------------------------
# HELPER FUNCTION: Create Tables
# -----------------------------------------------------------------------------
async def init_db():
    """
    Initialize the database by creating all tables.
    
    Call this when the application starts to ensure all tables exist.
    In production, you'd use Alembic migrations instead (more professional).
    """
    async with engine.begin() as conn:
        # engine.begin() starts a connection with transaction support
        
        await conn.run_sync(Base.metadata.create_all)
        # Base.metadata contains all table definitions from our models
        # create_all() generates CREATE TABLE statements for each model
        # run_sync() runs this in a sync context (SQLAlchemy requirement)
        
        print("Database tables created successfully!")

# -----------------------------------------------------------------------------
# HELPER FUNCTION: Drop Tables (for testing/reset)
# -----------------------------------------------------------------------------
async def drop_db():
    """
    Drop all tables. WARNING: This deletes all data!
    Only use for testing or complete resets.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        print("All tables dropped!")
