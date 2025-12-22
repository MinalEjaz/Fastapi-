import { truncateWords } from '../utils/textUtils';
import { useState, useEffect } from 'react';
import { salesforceTheme } from '../theme/salesforceTheme';

function formatTime(ts) {
  const d = new Date(ts);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

export default function ConversationListItem({ conversation, isActive, onClick }) {
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);
  
  useEffect(() => {
    function handleResize() {
      setIsMobile(window.innerWidth < 768);
    }
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Truncate last message to 6 words (like WhatsApp)
  const previewMessage = truncateWords(conversation.lastMessage || '', 6);

  return (
    <button
      onClick={onClick}
      style={{
        width: '100%',
        textAlign: 'left',
        border: `1px solid ${salesforceTheme.border.default}`,
        background: isActive ? salesforceTheme.primary.light : salesforceTheme.background.default,
        borderRadius: isMobile ? salesforceTheme.borderRadius.md : salesforceTheme.borderRadius.lg,
        padding: isMobile ? 10 : 12,
        marginBottom: isMobile ? 8 : 10,
        cursor: 'pointer',
        transition: 'all 0.2s',
      }}
      onMouseEnter={(e) => {
        if (!isActive) {
          e.target.style.backgroundColor = salesforceTheme.background.hover;
          e.target.style.borderColor = salesforceTheme.primary.main;
        }
      }}
      onMouseLeave={(e) => {
        if (!isActive) {
          e.target.style.backgroundColor = salesforceTheme.background.default;
          e.target.style.borderColor = salesforceTheme.border.default;
        }
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
        <div style={{ 
          fontWeight: salesforceTheme.typography.fontWeight.bold, 
          fontSize: isMobile ? 13 : 14,
          color: salesforceTheme.text.primary,
        }}>
          {conversation.title}
        </div>
        <div style={{ 
          fontSize: isMobile ? 11 : 12, 
          color: salesforceTheme.text.secondary 
        }}>
          {formatTime(conversation.updatedAt)}
        </div>
      </div>
      <div style={{ 
        fontSize: isMobile ? 12 : 13, 
        color: salesforceTheme.text.secondary, 
        marginTop: 6, 
        lineHeight: '1.4' 
      }}>
        {previewMessage}
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: isMobile ? 8 : 10 }}>
        <div style={{ 
          fontSize: isMobile ? 11 : 12, 
          color: conversation.aiEnabled ? salesforceTheme.success.main : salesforceTheme.text.disabled,
          fontWeight: salesforceTheme.typography.fontWeight.medium,
        }}>
          {conversation.aiEnabled ? 'AI ON' : 'AI OFF'}
        </div>
        {conversation.unreadCount > 0 && (
          <div
            style={{
              minWidth: isMobile ? 20 : 22,
              height: isMobile ? 20 : 22,
              padding: '0 6px',
              borderRadius: salesforceTheme.borderRadius.full,
              background: salesforceTheme.error.main,
              color: salesforceTheme.text.inverse,
              fontSize: isMobile ? 11 : 12,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: salesforceTheme.typography.fontWeight.bold,
            }}
          >
            {conversation.unreadCount}
          </div>
        )}
      </div>
    </button>
  );
}
