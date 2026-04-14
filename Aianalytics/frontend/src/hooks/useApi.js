// =============================================================================
// CUSTOM HOOKS - hooks/useApi.js
// =============================================================================
//
// WHAT IS A CUSTOM HOOK?
// ----------------------
// Custom hooks are JavaScript functions that start with "use" and can
// call other React hooks (useState, useEffect, etc.). They let you extract
// and reuse stateful logic between components.
//
// WHY CUSTOM HOOKS?
// -----------------
// - Reuse logic across components
// - Keep components clean and focused on UI
// - Easier testing
// - Better organization
//
// THE useApi HOOK:
// ----------------
// This hook manages API calls with loading states and error handling.
// Instead of writing useState for loading, error, and data in every component,
// we use this hook.
//
// =============================================================================

import { useState, useCallback } from 'react';
// useState: For tracking loading, error, and data
// useCallback: For memoizing functions (prevents unnecessary re-renders)

import * as api from '../services/api';
// Import all our API functions

// -----------------------------------------------------------------------------
// useUpload Hook
// -----------------------------------------------------------------------------
/**
 * Hook for managing file uploads with loading and error states
 *
 * Usage:
 *   const { upload, loading, error } = useUpload();
 *   const result = await upload(file);
 *
 * @returns {Object} - upload function, loading state, error state
 */
export const useUpload = () => {
  // State for tracking upload progress
  const [loading, setLoading] = useState(false);
  // loading: true when uploading, false otherwise

  const [error, setError] = useState(null);
  // error: error message string or null

  const [progress, setProgress] = useState(0);
  // progress: upload progress percentage (0-100)

  // The upload function
  // useCallback ensures the function reference stays stable
  const upload = useCallback(async (file) => {
    setLoading(true);
    setError(null);
    setProgress(0);

    try {
      // Call the API
      const result = await api.uploadFile(file);
      // The api.uploadFile handles the FormData creation

      setProgress(100);
      return result;
      // Return the result so the component can use it

    } catch (err) {
      // Handle error
      const message = err.response?.data?.detail || err.message || 'Upload failed';
      // err.response?.data?.detail: FastAPI returns errors in 'detail'
      // The ?. is "optional chaining" - safe property access

      setError(message);
      throw err;
      // Re-throw so component can handle it if needed

    } finally {
      setLoading(false);
      // Always set loading to false, whether success or error
    }
  }, []);
  // Empty dependency array means this function never changes

  // Reset function to clear state
  const reset = useCallback(() => {
    setLoading(false);
    setError(null);
    setProgress(0);
  }, []);

  return {
    upload,      // Function to call for uploading
    loading,     // Boolean: is uploading?
    error,       // String: error message or null
    progress,    // Number: upload progress
    reset,       // Function: reset all state
  };
};

// -----------------------------------------------------------------------------
// useAnalyses Hook
// -----------------------------------------------------------------------------
/**
 * Hook for fetching and managing analysis data
 *
 * Usage:
 *   const { analyses, loading, error, fetchAnalyses } = useAnalyses();
 *   useEffect(() => { fetchAnalyses(); }, []);
 *
 * @returns {Object} - analyses data, loading state, error, fetch function
 */
export const useAnalyses = () => {
  const [analyses, setAnalyses] = useState([]);
  // analyses: array of analysis objects

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch all analyses
  const fetchAnalyses = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await api.getAnalyses();
      setAnalyses(data);
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || err.message || 'Failed to fetch analyses';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Fetch a single analysis
  const fetchAnalysis = useCallback(async (analysisId) => {
    setLoading(true);
    setError(null);

    try {
      const data = await api.getAnalysis(analysisId);
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || err.message || 'Failed to fetch analysis';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  // Delete an analysis
  const deleteAnalysis = useCallback(async (uploadId) => {
    try {
      await api.deleteUpload(uploadId);
      // Remove from local state
      setAnalyses(prev => prev.filter(a => a.upload_id !== uploadId));
    } catch (err) {
      setError(err.message);
      throw err;
    }
  }, []);

  return {
    analyses,
    loading,
    error,
    fetchAnalyses,
    fetchAnalysis,
    deleteAnalysis,
  };
};

// -----------------------------------------------------------------------------
// useChartData Hook
// -----------------------------------------------------------------------------
/**
 * Hook for generating chart data
 *
 * Usage:
 *   const { data, loading, generateChart } = useChartData();
 *   const chartData = await generateChart(analysisId, chartConfig);
 *
 * @returns {Object} - chart data, loading state, generate function
 */
export const useChartData = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generateChart = useCallback(async (analysisId, chartConfig) => {
    setLoading(true);
    setError(null);

    try {
      const result = await api.generateChartData(analysisId, chartConfig);
      setData(result);
      return result;
    } catch (err) {
      const message = err.response?.data?.detail || err.message || 'Failed to generate chart';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => {
    setData(null);
    setError(null);
  }, []);

  return {
    data,
    loading,
    error,
    generateChart,
    reset,
  };
};

// -----------------------------------------------------------------------------
// useHealthCheck Hook
// -----------------------------------------------------------------------------
/**
 * Hook for checking API health status
 *
 * Usage:
 *   const { isHealthy, checkHealth } = useHealthCheck();
 *   useEffect(() => { checkHealth(); }, []);
 *
 * @returns {Object} - health status and check function
 */
export const useHealthCheck = () => {
  const [isHealthy, setIsHealthy] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const checkHealth = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await api.checkHealth();
      setIsHealthy(result.status === 'healthy');
      return result;
    } catch (err) {
      setIsHealthy(false);
      setError('API is not responding');
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    isHealthy,
    loading,
    error,
    checkHealth,
  };
};

// -----------------------------------------------------------------------------
// useAsync Hook (Generic)
// -----------------------------------------------------------------------------
/**
 * Generic hook for any async operation
 *
 * Usage:
 *   const { execute, loading, error, value } = useAsync(myAsyncFunction);
 *   const result = await execute(arg1, arg2);
 *
 * This is a more flexible hook that works with any async function.
 */
export const useAsync = (asyncFunction) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [value, setValue] = useState(null);

  const execute = useCallback(
    async (...args) => {
      setLoading(true);
      setError(null);
      setValue(null);

      try {
        const result = await asyncFunction(...args);
        setValue(result);
        return result;
      } catch (err) {
        setError(err);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [asyncFunction] // Recreate if the function changes
  );

  return {
    execute,
    loading,
    error,
    value,
  };
};

// =============================================================================
// EXPORTS
// =============================================================================
// Export all hooks
export default {
  useUpload,
  useAnalyses,
  useChartData,
  useHealthCheck,
  useAsync,
};
