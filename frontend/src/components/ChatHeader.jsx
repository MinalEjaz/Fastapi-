import { useState, useEffect } from 'react';
import { salesforceTheme } from '../theme/salesforceTheme';

export default function ChatHeader({ title, aiEnabled, onToggleAi }) {
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  useEffect(() => {
    function handleResize() {
      setIsMobile(window.innerWidth < 768);
    }
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return (
    <div
      style={{
        padding: isMobile ? 10 : 12,
        borderBottom: `1px solid ${salesforceTheme.border.default}`,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: isMobile ? 8 : 12,
        backgroundColor: salesforceTheme.background.default,
      }}
    >
      <div style={{ 
        fontWeight: salesforceTheme.typography.fontWeight.bold, 
        fontSize: isMobile ? 14 : 16, 
        flex: 1, 
        overflow: 'hidden', 
        textOverflow: 'ellipsis', 
        whiteSpace: 'nowrap',
        color: salesforceTheme.text.primary,
      }}>
        {title || 'Select a conversation'}
      </div>

      <label
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: isMobile ? 6 : 10,
          cursor: title ? 'pointer' : 'not-allowed',
          opacity: title ? 1 : 0.5,
          flexShrink: 0,
        }}
      >
        <span style={{ 
          fontSize: isMobile ? 12 : 13, 
          color: salesforceTheme.text.secondary, 
          fontWeight: salesforceTheme.typography.fontWeight.medium 
        }}>
          {isMobile ? 'AI' : 'AI Responses'}
        </span>
        <div
          style={{
            position: 'relative',
            width: isMobile ? 40 : 44,
            height: isMobile ? 22 : 24,
            borderRadius: isMobile ? 11 : 12,
            backgroundColor: aiEnabled ? salesforceTheme.success.main : salesforceTheme.border.default,
            transition: 'background-color 0.2s',
            cursor: title ? 'pointer' : 'not-allowed',
          }}
          onClick={() => {
            if (title) {
              onToggleAi(!aiEnabled);
            }
          }}
        >
          <div
            style={{
              position: 'absolute',
              top: 2,
              left: aiEnabled ? (isMobile ? 20 : 22) : 2,
              width: isMobile ? 18 : 20,
              height: isMobile ? 18 : 20,
              borderRadius: '50%',
              backgroundColor: salesforceTheme.neutral.white,
              boxShadow: salesforceTheme.shadows.md,
              transition: 'left 0.2s',
            }}
          />
        </div>
      </label>
    </div>
  );
}
