// =============================================================================
// STATS OVERVIEW COMPONENT - components/StatsOverview.jsx
// =============================================================================
//
// WHAT IS THIS COMPONENT?
// -----------------------
// This component displays summary statistics for the uploaded data.
// It shows key metrics like:
// - Total rows and columns
// - Numeric statistics (mean, median, min, max)
// - Column information
// - Quick insights
//
// =============================================================================

import React from 'react';

// -----------------------------------------------------------------------------
// COMPONENT
// -----------------------------------------------------------------------------
const StatsOverview = ({ analysis }) => {
  // Props:
  // - analysis: The complete analysis object from the backend

  if (!analysis) {
    return <div style={styles.loading}>Loading statistics...</div>;
  }

  const { summary_stats, column_info, insights } = analysis;

  return (
    <div style={styles.container}>
      {/* Header with basic info */}
      <div style={styles.header}>
        <div style={styles.statCard}>
          <div style={styles.statNumber}>{column_info?.length || 0}</div>
          <div style={styles.statLabel}>Columns</div>
        </div>

        <div style={styles.statCard}>
          <div style={styles.statNumber}>
            {Object.keys(summary_stats || {}).length}
          </div>
          <div style={styles.statLabel}>Numeric Fields</div>
        </div>
      </div>

      {/* Insights Section */}
      {insights && insights.length > 0 && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>💡 Key Insights</h3>
          <div style={styles.insightsList}>
            {insights.slice(0, 5).map((insight, index) => (
              <div
                key={index}
                style={{
                  ...styles.insightCard,
                  borderLeft: `4px solid ${getSeverityColor(insight.severity)}`,
                }}
              >
                <div style={styles.insightTitle}>{insight.title}</div>
                <div style={styles.insightDescription}>
                  {insight.description}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Column Statistics */}
      {summary_stats && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>📊 Column Statistics</h3>
          <div style={styles.statsGrid}>
            {Object.entries(summary_stats)
              .filter(([_, stats]) => stats.type === 'numeric')
              .slice(0, 6)
              .map(([columnName, stats]) => (
                <div key={columnName} style={styles.columnStats}>
                  <div style={styles.columnName}>{columnName}</div>
                  <div style={styles.statRow}>
                    <span>Mean:</span>
                    <strong>{formatNumber(stats.mean)}</strong>
                  </div>
                  <div style={styles.statRow}>
                    <span>Median:</span>
                    <strong>{formatNumber(stats.median)}</strong>
                  </div>
                  <div style={styles.statRow}>
                    <span>Range:</span>
                    <strong>
                      {formatNumber(stats.min)} - {formatNumber(stats.max)}
                    </strong>
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}
    </div>
  );
};

// -----------------------------------------------------------------------------
// HELPER FUNCTIONS
// -----------------------------------------------------------------------------

const formatNumber = (num) => {
  if (num === null || num === undefined) return 'N/A';
  if (typeof num !== 'number') return String(num);

  // Format large numbers
  if (Math.abs(num) >= 1000000) {
    return (num / 1000000).toFixed(2) + 'M';
  }
  if (Math.abs(num) >= 1000) {
    return (num / 1000).toFixed(2) + 'K';
  }

  // Format decimals
  return num.toLocaleString(undefined, {
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  });
};

const getSeverityColor = (severity) => {
  switch (severity) {
    case 'high':
      return '#F44336'; // Red
    case 'medium':
      return '#FF9800'; // Orange
    case 'low':
      return '#2196F3'; // Blue
    default:
      return '#4CAF50'; // Green
  }
};

// -----------------------------------------------------------------------------
// STYLES
// -----------------------------------------------------------------------------
const styles = {
  container: {
    padding: '20px',
  },
  header: {
    display: 'flex',
    gap: '20px',
    marginBottom: '30px',
  },
  statCard: {
    flex: 1,
    backgroundColor: 'white',
    borderRadius: '12px',
    padding: '20px',
    textAlign: 'center',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
  },
  statNumber: {
    fontSize: '36px',
    fontWeight: 'bold',
    color: '#4CAF50',
    marginBottom: '5px',
  },
  statLabel: {
    fontSize: '14px',
    color: '#666',
  },
  section: {
    marginBottom: '30px',
  },
  sectionTitle: {
    fontSize: '20px',
    fontWeight: '600',
    marginBottom: '15px',
    color: '#333',
  },
  insightsList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '10px',
  },
  insightCard: {
    backgroundColor: 'white',
    borderRadius: '8px',
    padding: '15px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  insightTitle: {
    fontWeight: '600',
    marginBottom: '5px',
    color: '#333',
  },
  insightDescription: {
    fontSize: '14px',
    color: '#666',
    lineHeight: '1.5',
  },
  statsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))',
    gap: '15px',
  },
  columnStats: {
    backgroundColor: 'white',
    borderRadius: '8px',
    padding: '15px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  columnName: {
    fontWeight: '600',
    fontSize: '16px',
    marginBottom: '10px',
    color: '#333',
    borderBottom: '2px solid #4CAF50',
    paddingBottom: '5px',
  },
  statRow: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '5px 0',
    fontSize: '14px',
    color: '#666',
  },
  loading: {
    padding: '40px',
    textAlign: 'center',
    color: '#666',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default StatsOverview;
