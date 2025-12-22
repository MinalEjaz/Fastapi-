import { Component } from 'react';

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          padding: 40,
          textAlign: 'center',
          fontFamily: 'system-ui, sans-serif',
        }}>
          <h2 style={{ color: '#C23934', marginBottom: 16 }}>
            Something went wrong
          </h2>
          <p style={{ color: '#706E6B', marginBottom: 20 }}>
            {this.state.error?.message || 'An error occurred'}
          </p>
          <button
            onClick={() => {
              this.setState({ hasError: false, error: null });
              window.location.reload();
            }}
            style={{
              padding: '10px 20px',
              backgroundColor: '#00A1E0',
              color: 'white',
              border: 'none',
              borderRadius: 8,
              cursor: 'pointer',
              fontSize: 14,
            }}
          >
            Reload Page
          </button>
          <details style={{ marginTop: 20, textAlign: 'left', maxWidth: 600, margin: '20px auto' }}>
            <summary style={{ cursor: 'pointer', color: '#706E6B' }}>Error Details</summary>
            <pre style={{
              background: '#F5F5F5',
              padding: 16,
              borderRadius: 8,
              overflow: 'auto',
              fontSize: 12,
              marginTop: 10,
            }}>
              {this.state.error?.stack}
            </pre>
          </details>
        </div>
      );
    }

    return this.props.children;
  }
}
