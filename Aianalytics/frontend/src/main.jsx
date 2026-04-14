// =============================================================================
// MAIN ENTRY POINT - main.jsx
// =============================================================================
//
// WHAT IS THIS FILE?
// ------------------
// This is the JavaScript entry point for our React application. It:
// 1. Imports React and ReactDOM
// 2. Imports our App component
// 3. Renders the App into the DOM
//
// WHAT IS REACTDOM?
// -----------------
// ReactDOM is React's package for interacting with the browser's DOM.
// It renders React components into the actual HTML page.
//
// CREATE ROOT:
// -----------
// React 18 uses createRoot instead of ReactDOM.render.
// It's more efficient and enables new features like Concurrent Mode.
//
// =============================================================================

// Import React - the core library
import React from 'react';

// Import ReactDOM - for rendering to the DOM
import ReactDOM from 'react-dom/client';

// Import our main App component
import App from './App';

// =============================================================================
// RENDER THE APPLICATION
// =============================================================================

// Find the root element in index.html
const rootElement = document.getElementById('root');
// This looks for <div id="root"></div> in index.html

// Create a React root
const root = ReactDOM.createRoot(rootElement);
// createRoot creates a "root" - the starting point of our React app
// It's like saying "React, take over this part of the page"

// Render the App component
root.render(
  // StrictMode: Helps find potential problems in development
  // It runs components twice to detect side effects
  <React.StrictMode>
    {/* Our App component */}
    <App />
  </React.StrictMode>
);

// =============================================================================
// WHAT HAPPENS HERE?
// =============================================================================
//
// 1. React takes over the <div id="root"> element
// 2. It renders our App component inside that div
// 3. App contains our Router, which renders the correct Page
// 4. Page components render our custom components
// 5. Components render HTML elements (div, h1, p, etc.)
// 6. Users see the rendered page in their browser
//
// ALL STARTS HERE!
// =============================================================================
