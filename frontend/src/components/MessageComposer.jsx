import { useState, useEffect } from 'react';
import { salesforceTheme } from '../theme/salesforceTheme';

export default function MessageComposer({ disabled, onSend }) {
  const [text, setText] = useState('');
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  useEffect(() => {
    function handleResize() {
      setIsMobile(window.innerWidth < 768);
    }
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  function submit(e) {
    e.preventDefault();
    if (disabled) return;
    const trimmed = text.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setText('');
  }

  return (
    <form
      onSubmit={submit}
      style={{
        padding: isMobile ? 10 : 12,
        borderTop: `1px solid ${salesforceTheme.border.default}`,
        display: 'flex',
        gap: isMobile ? 8 : 10,
        alignItems: 'center',
        backgroundColor: salesforceTheme.background.default,
      }}
    >
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder={disabled ? 'Select a conversation...' : 'Type a message...'}
        disabled={disabled}
        style={{
          flex: 1,
          padding: isMobile ? '10px 12px' : '12px 14px',
          borderRadius: isMobile ? salesforceTheme.borderRadius.md : salesforceTheme.borderRadius.lg,
          border: `1px solid ${salesforceTheme.border.default}`,
          fontSize: isMobile ? 14 : 16,
          color: salesforceTheme.text.primary,
          backgroundColor: salesforceTheme.background.default,
          fontFamily: salesforceTheme.typography.fontFamily,
        }}
        onFocus={(e) => {
          e.target.style.borderColor = salesforceTheme.primary.main;
          e.target.style.boxShadow = `0 0 0 2px ${salesforceTheme.primary.light}`;
        }}
        onBlur={(e) => {
          e.target.style.borderColor = salesforceTheme.border.default;
          e.target.style.boxShadow = 'none';
        }}
      />
      <button
        type="submit"
        disabled={disabled}
        style={{
          width: isMobile ? 40 : 44,
          height: isMobile ? 40 : 44,
          borderRadius: isMobile ? salesforceTheme.borderRadius.md : salesforceTheme.borderRadius.lg,
          border: 'none',
          background: disabled ? salesforceTheme.border.default : salesforceTheme.primary.main,
          color: disabled ? salesforceTheme.text.disabled : salesforceTheme.primary.contrast,
          cursor: disabled ? 'not-allowed' : 'pointer',
          fontSize: isMobile ? 16 : 18,
          transition: 'all 0.2s',
          fontWeight: salesforceTheme.typography.fontWeight.medium,
        }}
        onMouseEnter={(e) => {
          if (!disabled) {
            e.target.style.background = salesforceTheme.primary.dark;
            e.target.style.transform = 'scale(1.05)';
          }
        }}
        onMouseLeave={(e) => {
          if (!disabled) {
            e.target.style.background = salesforceTheme.primary.main;
            e.target.style.transform = 'scale(1)';
          }
        }}
        title="Send"
      >
        ➤
      </button>
    </form>
  );
}
