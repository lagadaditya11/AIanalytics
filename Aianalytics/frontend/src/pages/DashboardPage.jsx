// =============================================================================
// DASHBOARD PAGE - pages/DashboardPage.jsx
// =============================================================================
//
// WHAT IS THIS FILE?
// ------------------
// This is the main analytics dashboard page. It displays:
// - Upload information
// - Statistics overview
// - Recommended charts
// - Insights
// - Data preview
//
// It receives an analysis ID from the URL and fetches the full analysis.
//
// =============================================================================

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
// useParams: Get URL parameters (like /dashboard/:id)

import StatsOverview from '../components/StatsOverview';
import ChartRenderer from '../components/ChartRenderer';
import { getAnalysis } from '../services/api';

// -----------------------------------------------------------------------------
// COMPONENT
// -----------------------------------------------------------------------------
const DashboardPage = () => {
  // Get the analysis ID from URL
  const { id } = useParams();
  // useParams returns an object: { id: '123' }

  const navigate = useNavigate();

  // State
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');
  // Active tab: 'overview', 'charts', 'data', 'correlations'

  // Fetch analysis on mount
  useEffect(() => {
    fetchAnalysis();
  }, [id]);
  // [id] means: re-run effect when id changes

  const fetchAnalysis = async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await getAnalysis(id);
      setAnalysis(data);
    } catch (err) {
      setError('Failed to load analysis');
    } finally {
      setLoading(false);
    }
  };

  // Go back to home
  const handleBack = () => {
    navigate('/');
  };

  // Format file size
  const formatSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  // Loading state
  if (loading) {
    return (
      <div style={styles.loadingContainer}>
        <div style={styles.spinner}>📊</div>
        <p>Loading analysis...</p>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div style={styles.errorContainer}>
        <div style={styles.errorMessage}>{error}</div>
        <button onClick={handleBack} style={styles.backButton}>
          ← Back to Home
        </button>
      </div>
    );
  }

  // No analysis found
  if (!analysis) {
    return (
      <div style={styles.errorContainer}>
        <div style={styles.errorMessage}>Analysis not found</div>
        <button onClick={handleBack} style={styles.backButton}>
          ← Back to Home
        </button>
      </div>
    );
  }

  const { upload, analysis: analysisData } = analysis;

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <button onClick={handleBack} style={styles.backLink}>
          ← Back
        </button>
        <h1 style={styles.title}>Analytics Dashboard</h1>
        <div style={styles.fileInfo}>
          <span style={styles.fileName}>{upload.filename}</span>
          <span style={styles.fileMeta}>
            {upload.row_count.toLocaleString()} rows • {formatSize(upload.size)}
          </span>
        </div>
      </div>

      {/* Tab Navigation */}
      <div style={styles.tabs}>
        <button
          style={{
            ...styles.tab,
            ...(activeTab === 'overview' ? styles.tabActive : {}),
          }}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button
          style={{
            ...styles.tab,
            ...(activeTab === 'charts' ? styles.tabActive : {}),
          }}
          onClick={() => setActiveTab('charts')}
        >
          Charts
        </button>
        <button
          style={{
            ...styles.tab,
            ...(activeTab === 'data' ? styles.tabActive : {}),
          }}
          onClick={() => setActiveTab('data')}
        >
          Data Preview
        </button>
        <button
          style={{
            ...styles.tab,
            ...(activeTab === 'correlations' ? styles.tabActive : {}),
          }}
          onClick={() => setActiveTab('correlations')}
        >
          Correlations
        </button>
      </div>

      {/* Tab Content */}
      <div style={styles.content}>
        {/* OVERVIEW TAB */}
        {activeTab === 'overview' && (
          <StatsOverview analysis={analysisData} />
        )}

        {/* CHARTS TAB */}
        {activeTab === 'charts' && (
          <div>
            <h2 style={styles.sectionTitle}>Recommended Visualizations</h2>
            {analysisData.chart_recommendations?.length === 0 ? (
              <div style={styles.emptyState}>
                No chart recommendations available
              </div>
            ) : (
              <div style={styles.chartsGrid}>
                {analysisData.chart_recommendations.map((chart, index) => (
                  <ChartRenderer
                    key={index}
                    analysisId={analysisData.id}
                    chartConfig={chart}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {/* DATA PREVIEW TAB */}
        {activeTab === 'data' && (
          <div>
            <h2 style={styles.sectionTitle}>Data Preview</h2>
            {analysisData.data_sample?.length === 0 ? (
              <div style={styles.emptyState}>No data available</div>
            ) : (
              <div style={styles.tableContainer}>
                <table style={styles.table}>
                  <thead>
                    <tr>
                      {analysisData.column_info?.map((col) => (
                        <th key={col.name} style={styles.th}>
                          {col.name}
                          <span style={styles.typeTag}>{col.type}</span>
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {analysisData.data_sample?.map((row, i) => (
                      <tr key={i} style={styles.tr}>
                        {analysisData.column_info?.map((col) => (
                          <td key={col.name} style={styles.td}>
                            {row[col.name] !== null
                              ? String(row[col.name])
                              : 'null'}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* CORRELATIONS TAB */}
        {activeTab === 'correlations' && (
          <div>
            <h2 style={styles.sectionTitle}>Correlation Analysis</h2>
            {analysisData.correlations?.strong_correlations?.length === 0 ? (
              <div style={styles.emptyState}>
                No strong correlations found in your data
              </div>
            ) : (
              <div style={styles.correlationsList}>
                {analysisData.correlations.strong_correlations.map(
                  (corr, index) => (
                    <div key={index} style={styles.correlationCard}>
                      <div style={styles.correlationHeader}>
                        <span style={styles.correlationColumns}>
                          {corr.column1} ↔ {corr.column2}
                        </span>
                        <span
                          style={{
                            ...styles.correlationValue,
                            color:
                              corr.direction === 'positive'
                                ? '#4CAF50'
                                : '#F44336',
                          }}
                        >
                          {corr.correlation > 0 ? '+' : ''}
                          {corr.correlation.toFixed(3)}
                        </span>
                      </div>
                      <div style={styles.correlationBar}>
                        <div
                          style={{
                            ...styles.correlationBarFill,
                            width: `${Math.abs(corr.correlation) * 100}%`,
                            backgroundColor:
                              corr.direction === 'positive'
                                ? '#4CAF50'
                                : '#F44336',
                          }}
                        />
                      </div>
                      <div style={styles.correlationMeta}>
                        {corr.strength} {corr.direction} correlation
                      </div>
                    </div>
                  )
                )}
              </div>
            )}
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
    maxWidth: '1400px',
    margin: '0 auto',
    padding: '20px',
  },
  loadingContainer: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    minHeight: '60vh',
    fontSize: '18px',
    color: '#666',
  },
  spinner: {
    fontSize: '48px',
    marginBottom: '20px',
  },
  errorContainer: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    minHeight: '60vh',
  },
  errorMessage: {
    padding: '20px 40px',
    backgroundColor: '#ffebee',
    color: '#c62828',
    borderRadius: '8px',
    marginBottom: '20px',
  },
  backButton: {
    padding: '10px 20px',
    backgroundColor: '#f5f5f5',
    border: '1px solid #ddd',
    borderRadius: '6px',
    cursor: 'pointer',
  },
  header: {
    marginBottom: '30px',
    paddingBottom: '20px',
    borderBottom: '1px solid #e0e0e0',
  },
  backLink: {
    background: 'none',
    border: 'none',
    color: '#666',
    cursor: 'pointer',
    fontSize: '14px',
    marginBottom: '10px',
    padding: 0,
  },
  title: {
    fontSize: '32px',
    fontWeight: 'bold',
    marginBottom: '10px',
    color: '#333',
  },
  fileInfo: {
    display: 'flex',
    gap: '15px',
    alignItems: 'center',
  },
  fileName: {
    fontSize: '16px',
    color: '#333',
  },
  fileMeta: {
    fontSize: '14px',
    color: '#666',
  },
  tabs: {
    display: 'flex',
    gap: '10px',
    marginBottom: '30px',
    borderBottom: '2px solid #e0e0e0',
  },
  tab: {
    padding: '12px 24px',
    background: 'none',
    border: 'none',
    borderBottom: '3px solid transparent',
    cursor: 'pointer',
    fontSize: '16px',
    color: '#666',
    transition: 'all 0.2s',
  },
  tabActive: {
    color: '#4CAF50',
    borderBottomColor: '#4CAF50',
    fontWeight: '500',
  },
  content: {
    minHeight: '400px',
  },
  sectionTitle: {
    fontSize: '24px',
    fontWeight: '600',
    marginBottom: '20px',
    color: '#333',
  },
  emptyState: {
    padding: '60px',
    textAlign: 'center',
    color: '#999',
    backgroundColor: '#f5f5f5',
    borderRadius: '8px',
  },
  chartsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
    gap: '20px',
  },
  tableContainer: {
    overflowX: 'auto',
    backgroundColor: 'white',
    borderRadius: '8px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
  },
  th: {
    padding: '12px',
    textAlign: 'left',
    borderBottom: '2px solid #e0e0e0',
    fontWeight: '600',
    color: '#333',
    whiteSpace: 'nowrap',
  },
  typeTag: {
    display: 'block',
    fontSize: '11px',
    color: '#999',
    fontWeight: 'normal',
    marginTop: '2px',
  },
  tr: {
    borderBottom: '1px solid #f0f0f0',
  },
  td: {
    padding: '10px 12px',
    color: '#666',
    fontSize: '14px',
  },
  correlationsList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '15px',
  },
  correlationCard: {
    backgroundColor: 'white',
    borderRadius: '8px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
  },
  correlationHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '10px',
  },
  correlationColumns: {
    fontWeight: '600',
    color: '#333',
  },
  correlationValue: {
    fontSize: '20px',
    fontWeight: 'bold',
  },
  correlationBar: {
    height: '8px',
    backgroundColor: '#e0e0e0',
    borderRadius: '4px',
    overflow: 'hidden',
    marginBottom: '8px',
  },
  correlationBarFill: {
    height: '100%',
    borderRadius: '4px',
    transition: 'width 0.5s ease',
  },
  correlationMeta: {
    fontSize: '13px',
    color: '#666',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default DashboardPage;
