import { salesforceTheme } from '../theme/salesforceTheme';

function formatTime(ts) {
  const d = new Date(ts);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export default function MessageBubble({ message }) {
  // Messages from assistant (AI or Admin) should be on right side
  // Messages from user (external Facebook user) should be on left side
  // Backend sends: 'user' (from Facebook), 'assistant' (from AI), 'admin' (from admin/frontend)
  const isAssistant = message.role === 'assistant' || message.role === 'admin';

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: isAssistant ? 'flex-end' : 'flex-start',
        marginBottom: 10,
        padding: '0 4px',
      }}
    >
      <div
        style={{
          maxWidth: '70%',
          padding: '10px 14px',
          borderRadius: salesforceTheme.borderRadius.lg,
          background: isAssistant ? salesforceTheme.primary.main : salesforceTheme.background.hover,
          color: isAssistant ? salesforceTheme.primary.contrast : salesforceTheme.text.primary,
          whiteSpace: 'pre-wrap',
          boxShadow: salesforceTheme.shadows.sm,
          border: isAssistant ? 'none' : `1px solid ${salesforceTheme.border.light}`,
        }}
      >
        <div style={{ 
          fontSize: salesforceTheme.typography.fontSize.sm,
          lineHeight: '1.5',
          wordWrap: 'break-word',
        }}>
          {message.text}
        </div>
        <div style={{ 
          fontSize: salesforceTheme.typography.fontSize.xs, 
          opacity: 0.7, 
          marginTop: 6, 
          textAlign: 'right',
          color: isAssistant ? salesforceTheme.primary.contrast : salesforceTheme.text.secondary,
        }}>
          {formatTime(message.createdAt)}
        </div>
      </div>
    </div>
  );
}
