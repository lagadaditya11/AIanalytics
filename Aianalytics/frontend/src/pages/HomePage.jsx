// =============================================================================
// HOME PAGE - pages/HomePage.jsx
// =============================================================================
//
// WHAT IS THIS FILE?
// ------------------
// This is the main landing page of the application. It shows:
// - Welcome message
// - File upload component
// - Recent uploads list
// - Quick actions
//
// PAGES IN REACT ROUTER:
// ---------------------
// Pages are components that represent entire screens.
// They typically match a route (like "/" or "/dashboard").
// They can contain other components.
//
// =============================================================================

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
// useNavigate: Hook to programmatically navigate to other pages

import FileUploader from '../components/FileUploader';
// Our file upload component

import { getAnalyses } from '../services/api';
// API function to fetch recent analyses

// -----------------------------------------------------------------------------
// COMPONENT
// -----------------------------------------------------------------------------
const HomePage = () => {
  // useNavigate hook - returns a function to navigate
  const navigate = useNavigate();

  // State for recent uploads
  const [recentUploads, setRecentUploads] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch recent uploads on mount
  useEffect(() => {
    fetchRecentUploads();
  }, []);

  const fetchRecentUploads = async () => {
    setLoading(true);
    try {
      const data = await getAnalyses(0, 5); // Get first 5
      setRecentUploads(data);
    } catch (err) {
      setError('Failed to load recent uploads');
    } finally {
      setLoading(false);
    }
  };

  // Handle successful upload
  const handleUploadSuccess = (result) => {
    console.log('Upload successful:', result);
    
    // Navigate to dashboard with the analysis ID
    if (result.analysis && result.analysis.id) {
      navigate(`/dashboard/${result.analysis.id}`);
    }
  };

  // Navigate to analysis
  const handleViewAnalysis = (analysisId) => {
    navigate(`/dashboard/${analysisId}`);
  };

  // Format date for display
  const formatDate = (dateString) => {
    if (!dateString) return 'Unknown';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  return (
    <div style={styles.container}>
      {/* Hero Section */}
      <div style={styles.hero}>
        <h1 style={styles.heroTitle}>AutoAnalytics</h1>
        <p style={styles.heroSubtitle}>
          Upload your data and get instant insights. No setup required.
        </p>
      </div>

      {/* Upload Section */}
      <div style={styles.uploadSection}>
        <FileUploader onUploadSuccess={handleUploadSuccess} />
      </div>

      {/* Features Section */}
      <div style={styles.features}>
        <div style={styles.featureCard}>
          <div style={styles.featureIcon}>📊</div>
          <h3 style={styles.featureTitle}>Automatic Analysis</h3>
          <p style={styles.featureDescription}>
            Get instant statistics, charts, and insights from your data.
          </p>
        </div>

        <div style={styles.featureCard}>
          <div style={styles.featureIcon}>📈</div>
          <h3 style={styles.featureTitle}>Smart Visualizations</h3>
          <p style={styles.featureDescription}>
            We automatically suggest the best charts for your data.
          </p>
        </div>

        <div style={styles.featureCard}>
          <div style={styles.featureIcon}>💡</div>
          <h3 style={styles.featureTitle}>Data Insights</h3>
          <p style={styles.featureDescription}>
            Discover trends, correlations, and patterns automatically.
          </p>
        </div>
      </div>

      {/* Recent Uploads Section */}
      <div style={styles.recentSection}>
        <h2 style={styles.sectionTitle}>Recent Analyses</h2>
        
        {loading ? (
          <div style={styles.loading}>Loading...</div>
        ) : error ? (
          <div style={styles.error}>{error}</div>
        ) : recentUploads.length === 0 ? (
          <div style={styles.emptyState}>
            <p>No analyses yet. Upload your first file above!</p>
          </div>
        ) : (
          <div style={styles.uploadsList}>
            {recentUploads.map((upload) => (
              <div
                key={upload.id}
                style={styles.uploadCard}
                onClick={() => handleViewAnalysis(upload.id)}
              >
                <div style={styles.uploadInfo}>
                  <div style={styles.uploadName}>{upload.filename}</div>
                  <div style={styles.uploadMeta}>
                    {upload.row_count.toLocaleString()} rows •{' '}
                    {upload.column_count} columns •{' '}
                    {formatDate(upload.created_at)}
                  </div>
                </div>
                <div style={styles.uploadArrow}>→</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// -----------------------------------------------------------------------------
// STYLES
// -----------------------------------------------------------------------------
const styles = {
  container: {
    maxWidth: '1200px',
    margin: '0 auto',
    padding: '40px 20px',
  },
  hero: {
    textAlign: 'center',
    marginBottom: '40px',
  },
  heroTitle: {
    fontSize: '48px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '10px',
  },
  heroSubtitle: {
    fontSize: '20px',
    color: '#666',
    maxWidth: '600px',
    margin: '0 auto',
  },
  uploadSection: {
    marginBottom: '60px',
  },
  features: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
    gap: '20px',
    marginBottom: '60px',
  },
  featureCard: {
    backgroundColor: 'white',
    borderRadius: '12px',
    padding: '30px',
    textAlign: 'center',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
    transition: 'transform 0.2s, box-shadow 0.2s',
  },
  featureIcon: {
    fontSize: '48px',
    marginBottom: '15px',
  },
  featureTitle: {
    fontSize: '20px',
    fontWeight: '600',
    marginBottom: '10px',
    color: '#333',
  },
  featureDescription: {
    fontSize: '16px',
    color: '#666',
    lineHeight: '1.5',
  },
  recentSection: {
    backgroundColor: 'white',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
  },
  sectionTitle: {
    fontSize: '24px',
    fontWeight: '600',
    marginBottom: '20px',
    color: '#333',
  },
  uploadsList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '10px',
  },
  uploadCard: {
    display: 'flex',
    alignItems: 'center',
    padding: '15px',
    borderRadius: '8px',
    backgroundColor: '#f5f5f5',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
  uploadInfo: {
    flex: 1,
  },
  uploadName: {
    fontWeight: '500',
    fontSize: '16px',
    color: '#333',
    marginBottom: '4px',
  },
  uploadMeta: {
    fontSize: '14px',
    color: '#666',
  },
  uploadArrow: {
    fontSize: '20px',
    color: '#999',
  },
  loading: {
    textAlign: 'center',
    padding: '40px',
    color: '#666',
  },
  error: {
    textAlign: 'center',
    padding: '20px',
    color: '#c62828',
    backgroundColor: '#ffebee',
    borderRadius: '8px',
  },
  emptyState: {
    textAlign: 'center',
    padding: '40px',
    color: '#999',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default HomePage;
