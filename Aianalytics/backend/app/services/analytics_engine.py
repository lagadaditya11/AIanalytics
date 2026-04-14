# =============================================================================
# ANALYTICS ENGINE SERVICE - services/analytics_engine.py
# =============================================================================
#
# WHAT IS THIS FILE?
# ------------------
# This is the HEART of our AutoInsight platform! This service automatically
# analyzes CSV data and generates:
# - Summary statistics (mean, median, std, etc.)
# - Data visualizations (charts and graphs)
# - Insights (trends, correlations, outliers)
# - Recommendations (what charts would be most useful)
#
# HOW IT WORKS:
# -------------
# 1. Takes a Pandas DataFrame (from CSV processor)
# 2. Analyzes each column's data type
# 3. Calculates statistics for numeric columns
# 4. Suggests visualizations based on data patterns
# 5. Detects insights (trends, anomalies, etc.)
# 6. Returns everything in a structured format for the API
#
# This is what makes your platform "automatic" - no manual work needed!
#
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
import pandas as pd
# Pandas for data manipulation and analysis

import numpy as np
# NumPy for numerical operations (used by Pandas)

from typing import Dict, List, Any, Optional, Tuple
# Type hints for better code clarity

from datetime import datetime
# For timestamping and date operations

import json
# For JSON serialization

# -----------------------------------------------------------------------------
# ANALYTICS ENGINE CLASS
# -----------------------------------------------------------------------------
class AnalyticsEngine:
    """
    Automatically analyzes CSV data and generates insights.
    
    This is the core intelligence of the platform. It looks at data and
    decides what visualizations and insights would be most useful.
    
    Key capabilities:
    - Statistical analysis (descriptive stats)
    - Chart recommendations (which charts make sense)
    - Insight detection (trends, correlations, anomalies)
    - Correlation analysis (relationships between columns)
    
    Example usage:
        engine = AnalyticsEngine()
        results = engine.analyze(df, columns_info)
        # Returns comprehensive analysis ready for the database
    """
    
    def __init__(self):
        """
        Initialize the analytics engine.
        
        We could add configuration here (e.g., thresholds for outlier detection)
        but for now we use sensible defaults.
        """
        # Minimum number of rows for statistical analysis
        self.min_rows_for_stats = 10
        
        # Maximum number of categories to show in categorical charts
        self.max_categories = 20
        
        # Correlation threshold (above this is considered "strong")
        self.correlation_threshold = 0.7
    
    def analyze(self, df: pd.DataFrame, columns_info: List[Dict]) -> Dict[str, Any]:
        """
        Main analysis method - orchestrates all analysis steps.
        
        Args:
            df: Pandas DataFrame with the data
            columns_info: List of column info from CSV processor
            
        Returns:
            Dictionary containing:
            - summary_stats: Statistics for numeric columns
            - column_info: Enhanced column information
            - chart_recommendations: Suggested visualizations
            - insights: Detected insights and patterns
            - data_sample: Preview of data
            - correlations: Correlation matrix
        """
        print(f"🔍 Analyzing {len(df)} rows and {len(df.columns)} columns...")
        
        results = {
            "summary_stats": {},
            "column_info": [],
            "chart_recommendations": [],
            "insights": [],
            "data_sample": [],
            "correlations": {}
        }
        
        # Step 1: Calculate summary statistics
        print("📊 Calculating summary statistics...")
        results["summary_stats"] = self.calculate_summary_stats(df, columns_info)
        
        # Step 2: Enhance column info
        print("🔧 Enhancing column information...")
        results["column_info"] = self.enhance_column_info(df, columns_info)
        
        # Step 3: Generate chart recommendations
        print("📈 Generating chart recommendations...")
        results["chart_recommendations"] = self.generate_chart_recommendations(df, results["column_info"])
        
        # Step 4: Detect insights
        print("💡 Detecting insights...")
        results["insights"] = self.detect_insights(df, results["column_info"], results["summary_stats"])
        
        # Step 5: Get data sample
        print("📝 Getting data sample...")
        results["data_sample"] = self.get_data_sample(df)
        
        # Step 6: Calculate correlations (if we have numeric columns)
        print("🔗 Calculating correlations...")
        results["correlations"] = self.calculate_correlations(df, results["column_info"])
        
        print("✅ Analysis complete!")
        return results
    
    def calculate_summary_stats(self, df: pd.DataFrame, columns_info: List[Dict]) -> Dict[str, Dict]:
        """
        Calculate summary statistics for all columns.
        
        For numeric columns: mean, median, std, min, max, quartiles
        For categorical columns: value counts, mode, unique count
        For datetime columns: date range, most common dates
        
        Args:
            df: DataFrame to analyze
            columns_info: Column information
            
        Returns:
            Dictionary mapping column names to their statistics
        """
        stats = {}
        
        for col_info in columns_info:
            col_name = col_info["name"]
            col_type = col_info["type"]
            col_data = df[col_name]
            
            if col_type == "numeric":
                # Calculate numeric statistics
                # dropna() removes missing values before calculation
                stats[col_name] = {
                    "mean": float(col_data.mean()),
                    "median": float(col_data.median()),
                    "std": float(col_data.std()),
                    "min": float(col_data.min()),
                    "max": float(col_data.max()),
                    "q1": float(col_data.quantile(0.25)),
                    "q3": float(col_data.quantile(0.75)),
                    "iqr": float(col_data.quantile(0.75) - col_data.quantile(0.25)),
                    "count": int(col_data.count()),
                    "null_count": int(col_data.isnull().sum()),
                    "type": "numeric"
                }
                
            elif col_type == "categorical":
                # Calculate categorical statistics
                value_counts = col_data.value_counts()
                stats[col_name] = {
                    "unique_count": int(col_data.nunique()),
                    "most_common": value_counts.index[0] if len(value_counts) > 0 else None,
                    "most_common_count": int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                    "null_count": int(col_data.isnull().sum()),
                    "categories": value_counts.head(10).to_dict(),
                    "type": "categorical"
                }
                
            elif col_type == "datetime":
                # Datetime statistics
                # Convert to datetime if not already
                try:
                    dates = pd.to_datetime(col_data, errors='coerce')
                    stats[col_name] = {
                        "min_date": dates.min().isoformat() if not pd.isna(dates.min()) else None,
                        "max_date": dates.max().isoformat() if not pd.isna(dates.max()) else None,
                        "range_days": (dates.max() - dates.min()).days if not pd.isna(dates.min()) and not pd.isna(dates.max()) else 0,
                        "null_count": int(dates.isnull().sum()),
                        "type": "datetime"
                    }
                except:
                    # If conversion fails, treat as text
                    stats[col_name] = {
                        "type": "text",
                        "unique_count": int(col_data.nunique()),
                        "null_count": int(col_data.isnull().sum())
                    }
            
            else:
                # Text/other columns - basic stats only
                stats[col_name] = {
                    "type": "text",
                    "unique_count": int(col_data.nunique()),
                    "null_count": int(col_data.isnull().sum()),
                    "avg_length": float(col_data.astype(str).str.len().mean()) if len(col_data) > 0 else 0
                }
        
        return stats
    
    def enhance_column_info(self, df: pd.DataFrame, columns_info: List[Dict]) -> List[Dict]:
        """
        Add additional information to column metadata.
        
        This enhances the basic column info with data-driven insights
        like distribution type, cardinality, etc.
        
        Args:
            df: DataFrame
            columns_info: Basic column info from CSV processor
            
        Returns:
            Enhanced column information
        """
        enhanced = []
        
        for col_info in columns_info:
            col_name = col_info["name"]
            col_data = df[col_name]
            
            # Copy existing info
            enhanced_info = col_info.copy()
            
            # Add cardinality ratio (how unique are the values?)
            total_rows = len(df)
            unique_count = col_data.nunique()
            enhanced_info["cardinality_ratio"] = unique_count / total_rows if total_rows > 0 else 0
            
            # Add null percentage
            null_count = col_data.isnull().sum()
            enhanced_info["null_percentage"] = (null_count / total_rows * 100) if total_rows > 0 else 0
            
            # Add additional type-specific info
            if col_info["type"] == "numeric":
                # Detect if it looks like an ID column (mostly unique integers)
                is_id = (
                    enhanced_info["cardinality_ratio"] > 0.9 and
                    col_data.dropna().apply(lambda x: float(x).is_integer()).all() if len(col_data.dropna()) > 0 else False
                )
                enhanced_info["is_likely_id"] = bool(is_id)
                
                # Detect if it's skewed
                skewness = col_data.skew()
                enhanced_info["skewness"] = float(skewness) if not pd.isna(skewness) else 0
                enhanced_info["is_skewed"] = bool(abs(skewness) > 1) if not pd.isna(skewness) else False
            
            enhanced.append(enhanced_info)
        
        return enhanced
    
    def generate_chart_recommendations(self, df: pd.DataFrame, columns_info: List[Dict]) -> List[Dict]:
        """
        Smart visualization recommendation engine.
        
        This is where the magic happens! We look at the data structure
        and suggest the most useful charts for that specific dataset.
        
        Chart types we can recommend:
        - Line chart: Time series data (date + numeric)
        - Bar chart: Categories vs values
        - Pie chart: Distribution of categories
        - Scatter plot: Two numeric columns (relationship)
        - Histogram: Distribution of single numeric column
        - Box plot: Statistical distribution
        
        Args:
            df: DataFrame
            columns_info: Enhanced column information
            
        Returns:
            List of chart recommendations with configuration
        """
        recommendations = []
        
        # Categorize columns
        numeric_cols = [c for c in columns_info if c["type"] == "numeric" and not c.get("is_likely_id", False)]
        categorical_cols = [c for c in columns_info if c["type"] == "categorical"]
        datetime_cols = [c for c in columns_info if c["type"] == "datetime"]
        text_cols = [c for c in columns_info if c["type"] == "text"]
        
        # RECOMMENDATION 1: Time series (if we have datetime + numeric)
        if datetime_cols and numeric_cols:
            for date_col in datetime_cols[:1]:  # Use first datetime column
                for num_col in numeric_cols[:3]:  # Top 3 numeric columns
                    recommendations.append({
                        "type": "line",
                        "title": f"{num_col['name']} Over Time",
                        "x_axis": date_col["name"],
                        "y_axis": num_col["name"],
                        "description": f"Shows how {num_col['name']} changes over time",
                        "priority": "high"
                    })
        
        # RECOMMENDATION 2: Category breakdown (if we have categorical + numeric)
        if categorical_cols and numeric_cols:
            for cat_col in categorical_cols[:2]:  # Top 2 categorical
                for num_col in numeric_cols[:2]:
                    recommendations.append({
                        "type": "bar",
                        "title": f"{num_col['name']} by {cat_col['name']}",
                        "x_axis": cat_col["name"],
                        "y_axis": num_col["name"],
                        "description": f"Compares {num_col['name']} across different {cat_col['name']}",
                        "priority": "high"
                    })
        
        # RECOMMENDATION 3: Category distribution
        if categorical_cols:
            for cat_col in categorical_cols[:2]:
                recommendations.append({
                    "type": "pie",
                    "title": f"Distribution of {cat_col['name']}",
                    "category": cat_col["name"],
                    "description": f"Shows the breakdown of {cat_col['name']} values",
                    "priority": "medium"
                })
        
        # RECOMMENDATION 4: Scatter plots for numeric relationships
        if len(numeric_cols) >= 2:
            for i, col1 in enumerate(numeric_cols[:3]):
                for col2 in numeric_cols[i+1:4]:
                    recommendations.append({
                        "type": "scatter",
                        "title": f"{col1['name']} vs {col2['name']}",
                        "x_axis": col1["name"],
                        "y_axis": col2["name"],
                        "description": f"Shows the relationship between {col1['name']} and {col2['name']}",
                        "priority": "medium"
                    })
        
        # RECOMMENDATION 5: Histograms for numeric distributions
        for num_col in numeric_cols[:3]:
            recommendations.append({
                "type": "histogram",
                "title": f"Distribution of {num_col['name']}",
                "column": num_col["name"],
                "description": f"Shows how {num_col['name']} values are distributed",
                "priority": "low"
            })
        
        # Limit to top recommendations (by priority)
        priority_order = {"high": 0, "medium": 1, "low": 2}
        recommendations.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 2))
        
        return recommendations[:8]  # Return top 8 recommendations
    
    def detect_insights(self, df: pd.DataFrame, columns_info: List[Dict], summary_stats: Dict) -> List[Dict]:
        """
        Automatically detect insights and patterns in the data.
        
        Insights are interesting observations that tell a story:
        - "Sales increased by 20% over the past month"
        - "The top 5 categories account for 80% of all data"
        - "There are 12 outliers in the price column"
        
        Args:
            df: DataFrame
            columns_info: Enhanced column information
            summary_stats: Calculated statistics
            
        Returns:
            List of detected insights
        """
        insights = []
        
        # Insight 1: Data quality issues
        for col_info in columns_info:
            col_name = col_info["name"]
            null_pct = col_info.get("null_percentage", 0)
            
            if null_pct > 50:
                insights.append({
                    "type": "data_quality",
                    "severity": "high",
                    "title": f"High Missing Data in {col_name}",
                    "description": f"{col_name} has {null_pct:.1f}% missing values. Consider excluding this column from analysis.",
                    "column": col_name
                })
            elif null_pct > 20:
                insights.append({
                    "type": "data_quality",
                    "severity": "medium",
                    "title": f"Missing Values in {col_name}",
                    "description": f"{col_name} has {null_pct:.1f}% missing values.",
                    "column": col_name
                })
        
        # Insight 2: Distribution insights for numeric columns
        numeric_cols = [c for c in columns_info if c["type"] == "numeric"]
        for col_info in numeric_cols:
            col_name = col_info["name"]
            stats = summary_stats.get(col_name, {})
            
            if col_info.get("is_skewed"):
                insights.append({
                    "type": "distribution",
                    "severity": "low",
                    "title": f"Skewed Distribution in {col_name}",
                    "description": f"{col_name} has a skewed distribution (skewness: {col_info.get('skewness', 0):.2f}). The mean ({stats.get('mean', 0):.2f}) differs from the median ({stats.get('median', 0):.2f}).",
                    "column": col_name
                })
            
            # Check for negative values
            if stats.get("min", 0) < 0:
                insights.append({
                    "type": "distribution",
                    "severity": "low",
                    "title": f"Negative Values in {col_name}",
                    "description": f"{col_name} contains negative values (min: {stats.get('min', 0):.2f}).",
                    "column": col_name
                })
        
        # Insight 3: Category dominance
        categorical_cols = [c for c in columns_info if c["type"] == "categorical"]
        for col_info in categorical_cols:
            col_name = col_info["name"]
            col_data = df[col_name]
            value_counts = col_data.value_counts()
            
            if len(value_counts) > 0:
                top_pct = (value_counts.iloc[0] / len(df)) * 100
                if top_pct > 50:
                    insights.append({
                        "type": "category",
                        "severity": "medium",
                        "title": f"Dominant Category in {col_name}",
                        "description": f"'{value_counts.index[0]}' represents {top_pct:.1f}% of all {col_name} values.",
                        "column": col_name,
                        "value": value_counts.index[0]
                    })
        
        # Insight 4: ID column detection
        for col_info in columns_info:
            if col_info.get("is_likely_id"):
                insights.append({
                    "type": "metadata",
                    "severity": "low",
                    "title": f"Likely ID Column: {col_info['name']}",
                    "description": f"{col_info['name']} appears to be an ID or key column (highly unique, integer values).",
                    "column": col_info["name"]
                })
        
        # Insight 5: Dataset summary
        insights.insert(0, {
            "type": "summary",
            "severity": "info",
            "title": "Dataset Overview",
            "description": f"This dataset contains {len(df):,} rows and {len(df.columns)} columns with {len(numeric_cols)} numeric and {len(categorical_cols)} categorical fields."
        })
        
        return insights
    
    def get_data_sample(self, df: pd.DataFrame, n: int = 10) -> List[Dict]:
        """
        Get a sample of the data for preview.
        
        Args:
            df: DataFrame
            n: Number of rows to include
            
        Returns:
            List of dictionaries (first n rows)
        """
        sample = df.head(n)
        
        # Convert to list of dictionaries
        # We handle non-serializable values (like NaN, timestamps)
        records = []
        for _, row in sample.iterrows():
            record = {}
            for col in df.columns:
                val = row[col]
                # Convert numpy/pandas types to Python native types
                if pd.isna(val):
                    record[col] = None
                elif isinstance(val, (np.integer, np.floating)):
                    record[col] = float(val)
                elif isinstance(val, pd.Timestamp):
                    record[col] = val.isoformat()
                else:
                    record[col] = val
            records.append(record)
        
        return records
    
    def calculate_correlations(self, df: pd.DataFrame, columns_info: List[Dict]) -> Dict[str, Any]:
        """
        Calculate correlation matrix for numeric columns.
        
        Correlation shows how strongly two variables are related:
        - +1 = perfect positive correlation (when A goes up, B goes up)
        - -1 = perfect negative correlation (when A goes up, B goes down)
        - 0 = no correlation
        
        Args:
            df: DataFrame
            columns_info: Column information
            
        Returns:
            Dictionary with correlation matrix and strongest correlations
        """
        # Get only numeric columns
        numeric_cols = [c["name"] for c in columns_info if c["type"] == "numeric"]
        
        if len(numeric_cols) < 2:
            return {
                "matrix": {},
                "strong_correlations": [],
                "message": "Need at least 2 numeric columns for correlation analysis"
            }
        
        # Calculate correlation matrix
        # method='pearson' is the standard correlation coefficient
        corr_matrix = df[numeric_cols].corr(method='pearson')
        
        # Convert to dictionary format
        corr_dict = {}
        for col in numeric_cols:
            corr_dict[col] = {}
            for other_col in numeric_cols:
                if col != other_col:
                    corr_value = corr_matrix.loc[col, other_col]
                    if not pd.isna(corr_value):
                        corr_dict[col][other_col] = float(corr_value)
        
        # Find strongest correlations
        strong_correlations = []
        for i, col1 in enumerate(numeric_cols):
            for col2 in numeric_cols[i+1:]:
                corr_value = corr_matrix.loc[col1, col2]
                if not pd.isna(corr_value) and abs(corr_value) >= self.correlation_threshold:
                    strong_correlations.append({
                        "column1": col1,
                        "column2": col2,
                        "correlation": float(corr_value),
                        "strength": "strong" if abs(corr_value) > 0.8 else "moderate",
                        "direction": "positive" if corr_value > 0 else "negative"
                    })
        
        # Sort by absolute correlation value
        strong_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
        
        return {
            "matrix": corr_dict,
            "strong_correlations": strong_correlations,
            "message": f"Found {len(strong_correlations)} strong correlations (|r| >= {self.correlation_threshold})"
        }
    
    def prepare_chart_data(self, df: pd.DataFrame, chart_config: Dict) -> Dict[str, Any]:
        """
        Prepare actual data for a chart based on its configuration.
        
        This generates the data that the frontend will use to render charts.
        
        Args:
            df: DataFrame
            chart_config: Chart recommendation from generate_chart_recommendations
            
        Returns:
            Chart data ready for the frontend
        """
        chart_type = chart_config.get("type")
        data = {
            "type": chart_type,
            "title": chart_config.get("title", "Chart"),
            "labels": [],
            "datasets": []
        }
        
        if chart_type == "line" or chart_type == "bar":
            x_col = chart_config.get("x_axis")
            y_col = chart_config.get("y_axis")
            
            if x_col and y_col:
                # Group by x and aggregate y
                grouped = df.groupby(x_col)[y_col].sum().reset_index()
                data["labels"] = grouped[x_col].tolist()
                data["datasets"] = [{
                    "label": y_col,
                    "data": grouped[y_col].tolist()
                }]
        
        elif chart_type == "pie":
            cat_col = chart_config.get("category")
            if cat_col:
                counts = df[cat_col].value_counts()
                data["labels"] = counts.index.tolist()
                data["datasets"] = [{
                    "data": counts.values.tolist()
                }]
        
        elif chart_type == "scatter":
            x_col = chart_config.get("x_axis")
            y_col = chart_config.get("y_axis")
            if x_col and y_col:
                data["datasets"] = [{
                    "label": f"{x_col} vs {y_col}",
                    "data": [
                        {"x": row[x_col], "y": row[y_col]}
                        for _, row in df.head(100).iterrows()  # Limit to 100 points
                        if pd.notna(row[x_col]) and pd.notna(row[y_col])
                    ]
                }]
        
        elif chart_type == "histogram":
            col = chart_config.get("column")
            if col:
                # Create bins
                values = df[col].dropna()
                hist, bins = np.histogram(values, bins=10)
                data["labels"] = [f"{bins[i]:.1f}-{bins[i+1]:.1f}" for i in range(len(bins)-1)]
                data["datasets"] = [{
                    "label": col,
                    "data": hist.tolist()
                }]
        
        return data

# -----------------------------------------------------------------------------
# SINGLETON INSTANCE
# -----------------------------------------------------------------------------
# Create a single instance for the application to use
analytics_engine = AnalyticsEngine()

# -----------------------------------------------------------------------------
# USAGE EXAMPLE
# -----------------------------------------------------------------------------
# from app.services.csv_processor import csv_processor
# 
# async def analyze_uploaded_file(upload_info):
#     # upload_info comes from csv_processor.process_upload()
#     df = upload_info["dataframe"]
#     columns_info = upload_info["columns"]
#     
#     # Run analytics
#     engine = AnalyticsEngine()
#     results = engine.analyze(df, columns_info)
#     
#     # results now contains everything needed for the database
#     return results
