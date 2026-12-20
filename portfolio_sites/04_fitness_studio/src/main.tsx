import React from 'react';
import ReactDOM from 'react-dom/client';

export const App = () => {
  return null;
};

// Site is self-contained static HTML in index.html
const root = document.getElementById('root');
if (root) {
  ReactDOM.createRoot(root).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
}
