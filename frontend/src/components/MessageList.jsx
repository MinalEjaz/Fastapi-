import { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import { salesforceTheme } from '../theme/salesforceTheme';

export default function MessageList({ messages }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div style={{ 
      flex: 1, 
      overflow: 'auto', 
      padding: 12,
      backgroundColor: salesforceTheme.background.paper,
    }}>
      {messages.map((m) => (
        <MessageBubble key={m.id} message={m} />
      ))}
      {messages.length === 0 && (
        <div style={{ 
          color: salesforceTheme.text.secondary,
          textAlign: 'center',
          padding: 40,
          fontSize: salesforceTheme.typography.fontSize.sm,
        }}>
          No messages yet. Start the conversation!
        </div>
      )}
      <div ref={endRef} />
    </div>
  );
}
