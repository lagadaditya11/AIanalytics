// =============================================================================
// FILE UPLOADER COMPONENT - components/FileUploader.jsx
// =============================================================================
//
// WHAT IS THIS COMPONENT?
// -----------------------
// This is a React component that provides a drag-and-drop file upload interface.
// It handles:
// - File selection (click or drag-and-drop)
// - File validation (type, size)
// - Upload progress indication
// - Error display
// - Success feedback
//
// REACT COMPONENT STRUCTURE:
// --------------------------
// Components in React are JavaScript functions that return JSX (HTML-like syntax).
// They can have:
// - Props: Data passed from parent (like onUploadSuccess function)
// - State: Internal data that can change (like selectedFile, loading)
// - Effects: Side effects (like calling API when button clicked)
//
// =============================================================================

import React, { useState, useCallback } from 'react';
// React: Core React library
// useState: Hook for managing component state
// useCallback: Hook for memoizing functions

import { useUpload } from '../hooks/useApi';
// Custom hook we created for handling uploads

// -----------------------------------------------------------------------------
// COMPONENT DEFINITION
// -----------------------------------------------------------------------------
const FileUploader = ({ onUploadSuccess }) => {
  // Props:
  // onUploadSuccess - function passed from parent to call when upload succeeds

  // ---------------------------------------------------------------------------
  // STATE MANAGEMENT
  // ---------------------------------------------------------------------------
  // useState returns an array: [currentValue, setterFunction]
  // When state changes, React re-renders the component

  const [dragActive, setDragActive] = useState(false);
  // Track if user is currently dragging over the drop zone

  const [selectedFile, setSelectedFile] = useState(null);
  // Store the file selected by user

  const [validationError, setValidationError] = useState(null);
  // Store validation errors (wrong file type, too large, etc.)

  // Use our custom hook for upload
  const { upload, loading, error, progress, reset } = useUpload();
  // upload: function to start upload
  // loading: boolean indicating upload in progress
  // error: error message if upload failed
  // progress: upload percentage
  // reset: function to clear all states

  // ---------------------------------------------------------------------------
  // VALIDATION
  // ---------------------------------------------------------------------------
  const validateFile = (file) => {
    // Check file type
    if (!file.name.endsWith('.csv')) {
      return 'Please upload a CSV file (.csv)';
    }

    // Check file size (10MB limit)
    const maxSize = 10 * 1024 * 1024; // 10MB in bytes
    if (file.size > maxSize) {
      return `File too large. Maximum size is 10MB`;
    }

    return null; // No error
  };

  // ---------------------------------------------------------------------------
  // EVENT HANDLERS
  // ---------------------------------------------------------------------------

  // Handle file selection (from input or drop)
  const handleFile = (file) => {
    setValidationError(null);
    reset(); // Clear any previous upload states

    const error = validateFile(file);
    if (error) {
      setValidationError(error);
      setSelectedFile(null);
      return;
    }

    setSelectedFile(file);
  };

  // Handle drag events
  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    // preventDefault/stopPropagation prevent browser's default drag behavior

    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  // Handle drop event
  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  }, []);

  // Handle file input change
  const handleChange = (e) => {
    e.preventDefault();

    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  // Handle upload button click
  const handleUpload = async () => {
    if (!selectedFile) return;

    try {
      const result = await upload(selectedFile);
      // upload() comes from our custom hook

      // Call parent's success callback
      if (onUploadSuccess) {
        onUploadSuccess(result);
      }

      // Clear selection after successful upload
      setSelectedFile(null);
    } catch (err) {
      // Error is already handled by the hook
      console.error('Upload failed:', err);
    }
  };

  // Handle cancel
  const handleCancel = () => {
    setSelectedFile(null);
    setValidationError(null);
    reset();
  };

  // ---------------------------------------------------------------------------
  // RENDER
  // ---------------------------------------------------------------------------
  return (
    <div style={styles.container}>
      {/* Header */}
      <h2 style={styles.title}>Upload Your Data</h2>
      <p style={styles.subtitle}>
        Upload a CSV file and get instant analytics
      </p>

      {/* Drag and Drop Area */}
      <div
        style={{
          ...styles.dropZone,
          ...(dragActive ? styles.dropZoneActive : {}),
        }}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="file-upload"
          accept=".csv"
          onChange={handleChange}
          style={styles.input}
        />

        <label htmlFor="file-upload" style={styles.label}>
          {selectedFile ? (
            // Show selected file info
            <div style={styles.fileInfo}>
              <div style={styles.fileIcon}>📄</div>
              <div style={styles.fileName}>{selectedFile.name}</div>
              <div style={styles.fileSize}>
                {(selectedFile.size / 1024).toFixed(2)} KB
              </div>
            </div>
          ) : (
            // Show upload prompt
            <>
              <div style={styles.uploadIcon}>☁️</div>
              <div style={styles.uploadText}>
                <strong>Click to upload</strong> or drag and drop
              </div>
              <div style={styles.uploadHint}>CSV files only (max 10MB)</div>
            </>
          )}
        </label>
      </div>

      {/* Validation Error */}
      {validationError && (
        <div style={styles.errorMessage}>
          ❌ {validationError}
        </div>
      )}

      {/* Upload Error */}
      {error && (
        <div style={styles.errorMessage}>
          ❌ {error}
        </div>
      )}

      {/* Upload Progress */}
      {loading && (
        <div style={styles.progressContainer}>
          <div style={styles.progressBar}>
            <div
              style={{
                ...styles.progressFill,
                width: `${progress}%`,
              }}
            />
          </div>
          <div style={styles.progressText}>
            {progress < 100 ? 'Uploading...' : 'Processing...'}
          </div>
        </div>
      )}

      {/* Action Buttons */}
      {selectedFile && !loading && (
        <div style={styles.buttonContainer}>
          <button
            onClick={handleUpload}
            style={styles.uploadButton}
          >
            🚀 Analyze Data
          </button>
          <button
            onClick={handleCancel}
            style={styles.cancelButton}
          >
            Cancel
          </button>
        </div>
      )}

      {/* Success Message */}
      {!selectedFile && !loading && progress === 100 && (
        <div style={styles.successMessage}>
          ✅ Upload successful! Redirecting to dashboard...
        </div>
      )}
    </div>
  );
};

// -----------------------------------------------------------------------------
// STYLES
// -----------------------------------------------------------------------------
// We're using inline styles for simplicity.
// In a real app, you might use CSS modules, styled-components, or Tailwind.

const styles = {
  container: {
    maxWidth: '600px',
    margin: '0 auto',
    padding: '20px',
  },
  title: {
    fontSize: '28px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '10px',
    textAlign: 'center',
  },
  subtitle: {
    fontSize: '16px',
    color: '#666',
    marginBottom: '30px',
    textAlign: 'center',
  },
  dropZone: {
    border: '2px dashed #ccc',
    borderRadius: '12px',
    padding: '40px 20px',
    textAlign: 'center',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    backgroundColor: '#fafafa',
  },
  dropZoneActive: {
    borderColor: '#4CAF50',
    backgroundColor: '#f0f8f0',
  },
  input: {
    display: 'none', // Hide the default file input
  },
  label: {
    cursor: 'pointer',
    display: 'block',
  },
  uploadIcon: {
    fontSize: '48px',
    marginBottom: '10px',
  },
  uploadText: {
    fontSize: '16px',
    color: '#333',
    marginBottom: '8px',
  },
  uploadHint: {
    fontSize: '14px',
    color: '#999',
  },
  fileInfo: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px',
  },
  fileIcon: {
    fontSize: '36px',
  },
  fileName: {
    fontSize: '16px',
    fontWeight: '500',
    color: '#333',
  },
  fileSize: {
    fontSize: '14px',
    color: '#666',
  },
  errorMessage: {
    marginTop: '15px',
    padding: '12px',
    backgroundColor: '#ffebee',
    color: '#c62828',
    borderRadius: '6px',
    fontSize: '14px',
  },
  progressContainer: {
    marginTop: '20px',
  },
  progressBar: {
    width: '100%',
    height: '8px',
    backgroundColor: '#e0e0e0',
    borderRadius: '4px',
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#4CAF50',
    transition: 'width 0.3s ease',
  },
  progressText: {
    marginTop: '8px',
    textAlign: 'center',
    fontSize: '14px',
    color: '#666',
  },
  buttonContainer: {
    display: 'flex',
    gap: '10px',
    marginTop: '20px',
    justifyContent: 'center',
  },
  uploadButton: {
    padding: '12px 24px',
    backgroundColor: '#4CAF50',
    color: 'white',
    border: 'none',
    borderRadius: '6px',
    fontSize: '16px',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
  cancelButton: {
    padding: '12px 24px',
    backgroundColor: '#f5f5f5',
    color: '#333',
    border: '1px solid #ddd',
    borderRadius: '6px',
    fontSize: '16px',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
  successMessage: {
    marginTop: '20px',
    padding: '12px',
    backgroundColor: '#e8f5e9',
    color: '#2e7d32',
    borderRadius: '6px',
    textAlign: 'center',
    fontSize: '14px',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default FileUploader;
