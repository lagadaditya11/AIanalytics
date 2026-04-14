# =============================================================================
# MODELS INIT FILE - models/__init__.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This empty file (well, almost empty) tells Python that the 'models' directory
# is a Python package. Without this file, Python won't recognize the folder
# as importable code.
#
# WHY IS IT NEEDED?
# -----------------
# Python uses __init__.py files to mark directories as packages.
# This allows us to do: from app.models import Upload, Analysis
# Instead of: from app.models.upload import Upload
#
# =============================================================================

# We can optionally import our models here to make them available
# at the package level. This is optional but convenient.

from app.models.upload import Upload
from app.models.analysis import Analysis

# Now you can import both from app.models directly:
# from app.models import Upload, Analysis
