import { Navigate, Route, Routes } from 'react-router-dom';
import InboxPage from './pages/InboxPage';
import ErrorBoundary from './components/ErrorBoundary';

export default function App() {
  return (
    <ErrorBoundary>
      <Routes>
        <Route path="/" element={<Navigate to="/inbox/facebook" replace />} />
        <Route path="/inbox/:platform" element={<InboxPage />} />
        <Route path="*" element={<Navigate to="/inbox/facebook" replace />} />
      </Routes>
    </ErrorBoundary>
  );
}
