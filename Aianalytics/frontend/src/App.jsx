// =============================================================================
// APP COMPONENT - App.jsx
// =============================================================================
//
// WHAT IS THIS FILE?
// ------------------
// This is the root component of our React application. It:
// 1. Sets up React Router for navigation between pages
// 2. Defines all the routes in our app
// 3. Renders the current page based on the URL
//
// WHAT IS REACT ROUTER?
// ---------------------
// React Router is the standard routing library for React. It allows
// us to create "Single Page Applications" (SPAs) where different URLs
// show different content without reloading the page.
//
// BROWSER ROUTER:
// ---------------
// BrowserRouter uses the HTML5 history API to keep UI in sync with URL.
// It shows the current URL in the address bar.
//
// =============================================================================

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
// BrowserRouter: Enables routing using browser's URL
// Routes: Container for all routes
// Route: Defines a single route (URL pattern -> Component)
// Link: Navigation without page reload

// Import our pages
import HomePage from './pages/HomePage';
import DashboardPage from './pages/DashboardPage';

// -----------------------------------------------------------------------------
// COMPONENT
// -----------------------------------------------------------------------------
function App() {
  return (
    // Router wraps everything that needs routing
    <Router>
      <div style={styles.app}>
        {/* Navigation Bar */}
        <nav style={styles.nav}>
          <div style={styles.navContent}>
            {/* Logo/Brand */}
            <Link to="/" style={styles.brand}>
              📊 AutoAnalytics
            </Link>

            {/* Navigation Links */}
            <div style={styles.navLinks}>
              <Link to="/" style={styles.navLink}>
                Home
              </Link>
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noopener noreferrer"
                style={styles.navLink}
              >
                API Docs
              </a>
            </div>
          </div>
        </nav>

        {/* Main Content Area */}
        <main style={styles.main}>
          <Routes>
            {/* Route: Home page */}
            <Route path="/" element={<HomePage />} />
            {/* When URL is "/", render HomePage */}

            {/* Route: Dashboard page */}
            <Route path="/dashboard/:id" element={<DashboardPage />} />
            {/* ":id" is a URL parameter - it matches any value */}
            {/* Example: /dashboard/123 -> id="123" */}

            {/* Route: 404 Not Found */}
            <Route
              path="*"
              element={
                <div style={styles.notFound}>
                  <h1>404</h1>
                  <p>Page not found</p>
                  <Link to="/" style={styles.backLink}>
                    ← Back to Home
                  </Link>
                </div>
              }
            />
            {/* "*" matches any path that didn't match above */}
          </Routes>
        </main>

        {/* Footer */}
        <footer style={styles.footer}>
          <p style={styles.footerText}>
            AutoAnalytics - Automatic Data Analysis Platform
          </p>
          <p style={styles.footerSubtext}>
            Built with FastAPI + React + PostgreSQL
          </p>
        </footer>
      </div>
    </Router>
  );
}

// -----------------------------------------------------------------------------
// STYLES
// -----------------------------------------------------------------------------
const styles = {
  app: {
    minHeight: '100vh',
    display: 'flex',
    flexDirection: 'column',
    backgroundColor: '#f5f5f5',
  },
  nav: {
    backgroundColor: 'white',
    boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
    padding: '0 20px',
  },
  navContent: {
    maxWidth: '1200px',
    margin: '0 auto',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    height: '60px',
  },
  brand: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#4CAF50',
    textDecoration: 'none',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  navLinks: {
    display: 'flex',
    gap: '20px',
  },
  navLink: {
    color: '#666',
    textDecoration: 'none',
    fontSize: '16px',
    transition: 'color 0.2s',
    ':hover': {
      color: '#4CAF50',
    },
  },
  main: {
    flex: 1,
    padding: '20px',
  },
  footer: {
    backgroundColor: 'white',
    borderTop: '1px solid #e0e0e0',
    padding: '20px',
    textAlign: 'center',
  },
  footerText: {
    margin: '0 0 5px 0',
    color: '#666',
    fontSize: '14px',
  },
  footerSubtext: {
    margin: 0,
    color: '#999',
    fontSize: '12px',
  },
  notFound: {
    textAlign: 'center',
    padding: '100px 20px',
  },
  backLink: {
    color: '#4CAF50',
    textDecoration: 'none',
    fontSize: '16px',
  },
};

// -----------------------------------------------------------------------------
// EXPORT
// -----------------------------------------------------------------------------
export default App;
