// =============================================================================
// CHART RENDERER COMPONENT - components/ChartRenderer.jsx
// =============================================================================
//
// WHAT IS THIS COMPONENT?
// -----------------------
// This component renders charts based on the backend's recommendations.
// It uses Recharts (a React charting library) to display:
// - Line charts (for time series)
// - Bar charts (for categories)
// - Pie charts (for distributions)
// - Scatter plots (for relationships)
// - Histograms (for distributions)
//
// WHAT IS RECHARTS?
// -----------------
// Recharts is a composable charting library built on React components.
// It's declarative - you describe what you want, not how to draw it.
//
// =============================================================================

import React, { useEffect, useState } from 'react';

// Import Recharts components
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell,
} from 'recharts';

import { generateChartData } from '../services/api';

// -----------------------------------------------------------------------------
// COMPONENT
// -----------------------------------------------------------------------------
const ChartRenderer = ({ analysisId, chartConfig, data = null }) => {
  const [chartData, setChartData] = useState(data);
  const [loading, setLoading] = useState(!data);
  const [error, setError] = useState(null);

  // Fetch chart data if not provided
  useEffect(() => {
    if (data || !analysisId) return;

    const fetchData = async () => {
      setLoading(true);
      try {
        const result = await generateChartData(analysisId, chartConfig);
        setChartData(result);
      } catch (err) {
        setError('Failed to load chart data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [analysisId, chartConfig, data]);

  // Loading state
  if (loading) {
    return (
      <div style={styles.loading}>
        <div style={styles.spinner}>📊</div>
        <div>Loading chart...</div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div style={styles.error}>
        {error}
      </div>
    );
  }

  // No data
  if (!chartData || !chartData.datasets || chartData.datasets.length === 0) {
    return (
      <div style={styles.noData}>
        No data available for this chart
      </div>
    );
  }

  // Render based on chart type
  const chartType = chartConfig.type || chartData.type;

  return (
    <div style={styles.container}>
      <h3 style={styles.title}>{chartData.title || chartConfig.title}</h3>

      <div style={styles.chartContainer}>
        <ResponsiveContainer width="100%" height={300}>
          {chartType === 'line' && (
            <LineChart data={prepareLineData(chartData)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="label" />
              <YAxis />
              <Tooltip />
              <Legend />
              {chartData.datasets.map((dataset, index) => (
                <Line
                  key={index}
                  type="monotone"
                  dataKey={dataset.label}
                  stroke={getColor(index)}
                  strokeWidth={2}
                  dot={{ fill: getColor(index) }}
                />
              ))}
            </LineChart>
          )}

          {chartType === 'bar' && (
            <BarChart data={prepareBarData(chartData)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="label" />
              <YAxis />
              <Tooltip />
              <Legend />
              {chartData.datasets.map((dataset, index) => (
                <Bar
                  key={index}
                  dataKey={dataset.label}
                  fill={getColor(index)}
                />
              ))}
            </BarChart>
          )}

          {chartType === 'pie' && (
            <PieChart>
              <Pie
                data={preparePieData(chartData)}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {preparePieData(chartData).map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={getColor(index)} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          )}

          {chartType === 'scatter' && (
            <ScatterChart>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                type="number"
                dataKey="x"
                name={chartConfig.x_axis}
              />
              <YAxis
                type="number"
                dataKey="y"
                name={chartConfig.y_axis}
              />
              <Tooltip cursor={{ strokeDasharray: '3 3' }} />
              <Legend />
              {chartData.datasets.map((dataset, index) => (
                <Scatter
                  key={index}
                  name={dataset.label}
                  data={dataset.data}
                  fill={getColor(index)}
                />
              ))}
            </ScatterChart>
          )}

          {chartType === 'histogram' && (
            <BarChart data={prepareHistogramData(chartData)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="range" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#8884d8" />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>

      {chartConfig.description && (
        <p style={styles.description}>{chartConfig.description}</p>
      )}
    </div>
  );
};

// -----------------------------------------------------------------------------
// DATA PREPARATION HELPERS
// -----------------------------------------------------------------------------

const prepareLineData = (chartData) => {
  if (!chartData.labels || !chartData.datasets) return [];

  return chartData.labels.map((label, i) => {
    const point = { label };
    chartData.datasets.forEach(dataset => {
      point[dataset.label] = dataset.data[i];
    });
    return point;
  });
};

const prepareBarData = (chartData) => {
  return prepareLineData(chartData);
};

const preparePieData = (chartData) => {
  if (!chartData.labels || !chartData.datasets[0]) return [];

  return chartData.labels.map((label, i) => ({
    name: label,
    value: chartData.datasets[0].data[i],
  }));
};

const prepareHistogramData = (chartData) => {
  if (!chartData.labels) return [];

  return chartData.labels.map((label, i) => ({
    range: label,
    count: chartData.datasets[0]?.data[i] || 0,
  }));
};

// -----------------------------------------------------------------------------
// COLOR PALETTE
// -----------------------------------------------------------------------------
const getColor = (index) => {
  const colors = [
    '#4CAF50', // Green
    '#2196F3', // Blue
    '#FF9800', // Orange
    '#9C27B0', // Purple
    '#F44336', // Red
    '#00BCD4', // Cyan
    '#FFEB3B', // Yellow
    '#795548', // Brown
  ];
  return colors[index % colors.length];
};

// -----------------------------------------------------------------------------
// STYLES
// -----------------------------------------------------------------------------
const styles = {
  container: {
    backgroundColor: 'white',
    borderRadius: '12px',
    padding: '20px',
    marginBottom: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
  },
  title: {
    fontSize: '18px',
    fontWeight: '600',
    marginBottom: '15px',
    color: '#333',
  },
  chartContainer: {
    width: '100%',
  },
  description: {
    fontSize: '14px',
    color: '#666',
    marginTop: '15px',
    textAlign: 'center',
  },
  loading: {
    padding: '40px',
    textAlign: 'center',
    color: '#666',
  },
  spinner: {
    fontSize: '32px',
    marginBottom: '10px',
  },
  error: {
    padding: '20px',
    textAlign: 'center',
    color: '#c62828',
    backgroundColor: '#ffebee',
    borderRadius: '8px',
  },
  noData: {
    padding: '40px',
    textAlign: 'center',
    color: '#999',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default ChartRenderer;
