import { useParams, Navigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import PlatformTabs from '../components/PlatformTabs';
import ConversationList from '../components/ConversationList';
import ChatHeader from '../components/ChatHeader';
import MessageList from '../components/MessageList';
import MessageComposer from '../components/MessageComposer';
import { PLATFORMS } from '../mock/data';
import { useInboxState } from '../hooks/useInboxState';
import { salesforceTheme } from '../theme/salesforceTheme';

function isValidPlatform(platform) {
  return PLATFORMS.some((p) => p.key === platform);
}

export default function InboxPage() {
  const { platform } = useParams();
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);
  const [isTablet, setIsTablet] = useState(window.innerWidth >= 768 && window.innerWidth < 1024);
  const [showConversationList, setShowConversationList] = useState(true);

  // Handle window resize
  useEffect(() => {
    function handleResize() {
      const width = window.innerWidth;
      setIsMobile(width < 768);
      setIsTablet(width >= 768 && width < 1024);
    }

    window.addEventListener('resize', handleResize);
    handleResize(); // Initial check
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  if (!platform) return <Navigate to="/inbox/facebook" replace />;
  if (!isValidPlatform(platform)) return <Navigate to="/inbox/facebook" replace />;

  const {
    query,
    setQuery,
    conversations,
    selectedConversation,
    messages,
    loading,
    error,
    selectConversation,
    sendMessage,
    toggleAi,
  } = useInboxState(platform);

  // On mobile, hide conversation list when a conversation is selected
  useEffect(() => {
    if (isMobile && selectedConversation) {
      setShowConversationList(false);
    }
  }, [isMobile, selectedConversation]);

  // Responsive styles with Salesforce theme
  const containerStyle = {
    padding: isMobile ? 12 : 20,
    maxWidth: 1200,
    margin: '0 auto',
    width: '100%',
    backgroundColor: salesforceTheme.background.default,
    minHeight: '100vh',
  };

  const titleStyle = {
    fontSize: isMobile ? 18 : 20,
    fontWeight: salesforceTheme.typography.fontWeight.bold,
    marginBottom: 12,
    color: salesforceTheme.text.primary,
  };

  const gridStyle = {
    marginTop: 14,
    display: 'grid',
    gridTemplateColumns: isMobile ? '1fr' : isTablet ? '300px 1fr' : '360px 1fr',
    gap: isMobile ? 10 : 14,
    height: isMobile ? 'calc(100vh - 180px)' : '70vh',
    minHeight: isMobile ? 400 : 'auto',
  };

  return (
    <div style={containerStyle}>
      <div style={titleStyle}>Inbox</div>
      <PlatformTabs />

      {error && (
        <div style={{ 
          padding: 12, 
          background: salesforceTheme.error.light, 
          color: salesforceTheme.error.main, 
          borderRadius: salesforceTheme.borderRadius.md, 
          marginTop: 12, 
          fontSize: isMobile ? 13 : 14,
          border: `1px solid ${salesforceTheme.error.main}`,
        }}>
          Error: {error}
        </div>
      )}

      <div style={gridStyle}>
        {/* Conversation List - Hidden on mobile when chat is open */}
        <div 
          style={{ 
            border: `1px solid ${salesforceTheme.border.default}`, 
            borderRadius: salesforceTheme.borderRadius.lg, 
            overflow: 'hidden',
            display: isMobile && !showConversationList ? 'none' : 'block',
            backgroundColor: salesforceTheme.background.default,
            boxShadow: salesforceTheme.shadows.sm,
          }}
        >
          {loading ? (
            <div style={{ 
              padding: 20, 
              textAlign: 'center', 
              color: salesforceTheme.text.secondary, 
              fontSize: isMobile ? 13 : 14 
            }}>
              Loading conversations...
            </div>
          ) : (
            <ConversationList
              conversations={conversations}
              selectedId={selectedConversation?.id}
              onSelect={(id) => {
                selectConversation(id);
                if (isMobile) {
                  setShowConversationList(false);
                }
              }}
              query={query}
              onQueryChange={setQuery}
            />
          )}
        </div>

        {/* Chat Area - Hidden on mobile when conversation list is shown */}
        <div 
          style={{ 
            border: `1px solid ${salesforceTheme.border.default}`, 
            borderRadius: salesforceTheme.borderRadius.lg, 
            overflow: 'hidden', 
            display: isMobile && showConversationList ? 'none' : 'flex',
            flexDirection: 'column',
            backgroundColor: salesforceTheme.background.default,
            boxShadow: salesforceTheme.shadows.sm,
          }}
        >
          {/* Back button for mobile */}
          {isMobile && selectedConversation && (
            <button
              onClick={() => setShowConversationList(true)}
              style={{
                padding: '8px 12px',
                border: 'none',
                background: 'transparent',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: 8,
                fontSize: 14,
                color: salesforceTheme.primary.main,
                borderBottom: `1px solid ${salesforceTheme.border.default}`,
                fontWeight: salesforceTheme.typography.fontWeight.medium,
              }}
              onMouseEnter={(e) => e.target.style.backgroundColor = salesforceTheme.background.hover}
              onMouseLeave={(e) => e.target.style.backgroundColor = 'transparent'}
            >
              ← Back
            </button>
          )}
          <ChatHeader
            title={selectedConversation?.title}
            aiEnabled={selectedConversation?.aiEnabled}
            onToggleAi={toggleAi}
          />
          <MessageList messages={messages} />
          <MessageComposer
            disabled={!selectedConversation || loading}
            onSend={sendMessage}
          />
        </div>
      </div>
    </div>
  );
}
