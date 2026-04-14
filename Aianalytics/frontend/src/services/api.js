// =============================================================================
// API SERVICE - services/api.js
// =============================================================================
//
// WHAT IS THIS FILE?
// ------------------
// This file contains all the functions that communicate with our backend API.
// Instead of writing fetch() calls everywhere in our components, we centralize
// them here. This makes the code:
// - More organized
// - Easier to maintain
// - Easier to test
// - Easier to change the API URL in one place
//
// WHAT IS AXIOS?
// --------------
// Axios is a popular HTTP client library. It's like fetch() but with more features:
// - Automatic JSON parsing
// - Request/response interceptors
// - Better error handling
// - Request cancellation
// - Timeout handling
//
// =============================================================================

import axios from 'axios';
// Import the Axios library

// -----------------------------------------------------------------------------
// CREATE AXIOS INSTANCE
// -----------------------------------------------------------------------------
// We create an "instance" with default settings that all requests will use

const api = axios.create({
  baseURL: '/api/v1',
  // Use relative URL - Vite's proxy will forward to backend
  // This avoids CORS issues in development
  // In production, set VITE_API_URL env var to full URL

  headers: {
    'Content-Type': 'application/json',
    // Default content type for requests
  },

  timeout: 30000,
  // Request timeout: 30 seconds
  // If the server doesn't respond in 30 seconds, the request fails
});

// -----------------------------------------------------------------------------
// REQUEST INTERCEPTOR
// -----------------------------------------------------------------------------
// Interceptors let us modify requests before they're sent
// or responses before they're returned to the caller

api.interceptors.request.use(
  (config) => {
    // This runs before every request
    console.log(`📤 API Request: ${config.method.toUpperCase()} ${config.url}`);

    // You could add authentication headers here if needed
    // const token = localStorage.getItem('token');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }

    return config;
  },
  (error) => {
    // Handle request errors
    console.error('❌ API Request Error:', error);
    return Promise.reject(error);
  }
);

// -----------------------------------------------------------------------------
// RESPONSE INTERCEPTOR
// -----------------------------------------------------------------------------
api.interceptors.response.use(
  (response) => {
    // This runs when a response is received
    console.log(`✅ API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    // Handle response errors
    console.error('❌ API Response Error:', error.message);

    if (error.response) {
      // Server responded with an error status
      console.error('Error data:', error.response.data);
      console.error('Error status:', error.response.status);
    } else if (error.request) {
      // Request was made but no response received
      console.error('No response received');
    }

    return Promise.reject(error);
  }
);

// =============================================================================
// UPLOAD API FUNCTIONS
// =============================================================================

/**
 * Upload a CSV file to the server
 *
 * @param {File} file - The file to upload (from file input)
 * @returns {Promise} - The upload and analysis results
 *
 * Note: We use FormData for file uploads because
 * files need special multipart/form-data encoding
 */
export const uploadFile = async (file) => {
  // Create a FormData object
  const formData = new FormData();
  // FormData is a special object for sending files and form data

  // Append the file
  formData.append('file', file);
  // 'file' is the field name the backend expects
  // file is the actual File object from the input

  // Make the request
  // We DON'T set Content-Type header because the browser
  // will set it automatically with the correct boundary
  const response = await api.post('/uploads/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
      // Must specify this for file uploads
    },
  });

  return response.data;
};

/**
 * Get a list of all uploads
 *
 * @param {number} skip - Number of records to skip (pagination)
 * @param {number} limit - Max records to return
 * @returns {Promise} - List of uploads
 */
export const getUploads = async (skip = 0, limit = 100) => {
  const response = await api.get('/uploads/', {
    params: { skip, limit },
    // params are converted to query string: ?skip=0&limit=100
  });
  return response.data;
};

/**
 * Get details of a specific upload
 *
 * @param {number} uploadId - The upload ID
 * @returns {Promise} - Upload details with analysis
 */
export const getUpload = async (uploadId) => {
  const response = await api.get(`/uploads/${uploadId}`);
  return response.data;
};

/**
 * Delete an upload
 *
 * @param {number} uploadId - The upload ID to delete
 * @returns {Promise}
 */
export const deleteUpload = async (uploadId) => {
  const response = await api.delete(`/uploads/${uploadId}`);
  return response.data;
};

// =============================================================================
// ANALYTICS API FUNCTIONS
// =============================================================================

/**
 * Get all analyses
 *
 * @param {number} skip - Number of records to skip
 * @param {number} limit - Max records to return
 * @returns {Promise} - List of analyses
 */
export const getAnalyses = async (skip = 0, limit = 100) => {
  const response = await api.get('/analytics/', {
    params: { skip, limit },
  });
  return response.data;
};

/**
 * Get a specific analysis
 *
 * @param {number} analysisId - The analysis ID
 * @returns {Promise} - Complete analysis data
 */
export const getAnalysis = async (analysisId) => {
  const response = await api.get(`/analytics/${analysisId}`);
  return response.data;
};

/**
 * Get chart recommendations for an analysis
 *
 * @param {number} analysisId - The analysis ID
 * @returns {Promise} - Chart recommendations
 */
export const getChartRecommendations = async (analysisId) => {
  const response = await api.get(`/analytics/${analysisId}/charts`);
  return response.data;
};

/**
 * Generate data for a specific chart
 *
 * @param {number} analysisId - The analysis ID
 * @param {Object} chartConfig - Chart configuration
 * @returns {Promise} - Chart data ready for rendering
 */
export const generateChartData = async (analysisId, chartConfig) => {
  const response = await api.post(
    `/analytics/${analysisId}/chart-data`,
    chartConfig
  );
  return response.data;
};

/**
 * Get insights from an analysis
 *
 * @param {number} analysisId - The analysis ID
 * @returns {Promise} - List of insights
 */
export const getInsights = async (analysisId) => {
  const response = await api.get(`/analytics/${analysisId}/insights`);
  return response.data;
};

/**
 * Get summary statistics
 *
 * @param {number} analysisId - The analysis ID
 * @param {string} column - Optional column name to filter
 * @returns {Promise} - Statistics data
 */
export const getStatistics = async (analysisId, column = null) => {
  const params = column ? { column } : {};
  const response = await api.get(`/analytics/${analysisId}/stats`, { params });
  return response.data;
};

/**
 * Get correlations
 *
 * @param {number} analysisId - The analysis ID
 * @returns {Promise} - Correlation data
 */
export const getCorrelations = async (analysisId) => {
  const response = await api.get(`/analytics/${analysisId}/correlations`);
  return response.data;
};

// =============================================================================
// HEALTH CHECK
// =============================================================================

/**
 * Check if the API is running
 *
 * @returns {Promise} - Health status
 */
export const checkHealth = async () => {
  // We use the full URL here because health is at root, not under /api/v1
  const response = await axios.get('http://localhost:8000/health');
  return response.data;
};

// Export the configured api instance
export default api;
