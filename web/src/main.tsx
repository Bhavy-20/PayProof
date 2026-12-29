import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './router';
import './styles/tokens.css';
import './lib/i18n'; // Initialize i18n

const container = document.getElementById('root');

if (!container) {
  throw new Error('Root element not found');
}

createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>
);