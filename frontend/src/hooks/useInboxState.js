import { useEffect, useMemo, useState, useCallback } from 'react';
import {
  addMessage,
  getConversations as getMockConversations,
  getMessages as getMockMessages,
  setConversationAiEnabled,
} from '../mock/data';
import * as inboxApi from '../api/inboxApi';
import { useWebSocket } from './useWebSocket';

export function useInboxState(platform) {
  const [query, setQuery] = useState('');
  const [selectedConversationId, setSelectedConversationId] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const isFacebook = platform === 'facebook';

  // Load conversations function (memoized with useCallback)
  const loadConversations = useCallback(async () => {
    if (isFacebook) {
      try {
        const list = await inboxApi.getConversations(platform);
        setConversations(list);
        // Only set first conversation if no conversation is selected
        setSelectedConversationId((prev) => {
          if (!prev && list.length > 0) {
            return list[0]?.id ?? null;
          }
          return prev;
        });
        setError(null);
      } catch (err) {
        console.error('Failed to load conversations:', err);
        setError(err.message);
        setConversations([]);
      }
    } else {
      // Use mock data for other platforms
      const list = getMockConversations(platform);
      setConversations(list);
      setSelectedConversationId((prev) => {
        if (!prev && list.length > 0) {
          return list[0]?.id ?? null;
        }
        return prev;
      });
    }
  }, [platform, isFacebook]);

  // Load messages function (memoized with useCallback)
  const loadMessages = useCallback(async () => {
    if (!selectedConversationId) {
      setMessages([]);
      return;
    }

    try {
      let msgList;
      if (isFacebook) {
        // Use real API for Facebook
        msgList = await inboxApi.getMessages(platform, selectedConversationId);
      } else {
        // Use mock data for other platforms
        msgList = getMockMessages(selectedConversationId);
      }
      setMessages(msgList);
    } catch (err) {
      console.error('Failed to load messages:', err);
      setMessages([]);
    }
  }, [platform, isFacebook, selectedConversationId]);

  // Initial load and when platform changes
  useEffect(() => {
    setLoading(true);
    loadConversations().finally(() => setLoading(false));
  }, [loadConversations]);

  // Load messages when selection changes
  useEffect(() => {
    loadMessages();
  }, [loadMessages]);

  // WebSocket message handler (defined after load functions)
  const handleWebSocketMessage = useCallback((data) => {
    if (!isFacebook) return;

    // Handle conversation update (new message in any conversation)
    if (data.type === 'conversation_update') {
      if (data.platform === 'facebook') {
        // Reload conversations to get updated list
        loadConversations();
      }
    }

    // Handle new message in current conversation
    if (data.type === 'new_message') {
      if (data.platform === 'facebook' && data.conversation_id === selectedConversationId) {
        // Reload messages for current conversation
        loadMessages();
        // Also reload conversations to update lastMessage
        loadConversations();
      }
    }
  }, [isFacebook, selectedConversationId, loadMessages, loadConversations]);

  // Connect to WebSocket (Facebook only)
  const { isConnected: wsConnected, error: wsError } = useWebSocket(
    isFacebook ? handleWebSocketMessage : null
  );

  // Fallback polling: Only if WebSocket is not connected (Facebook only)
  useEffect(() => {
    if (!isFacebook || wsConnected) return; // Don't poll if WebSocket is connected

    // Fallback to polling if WebSocket fails
    const interval = setInterval(() => {
      loadConversations();
    }, 10000); // Poll every 10 seconds as fallback (slower than before)

    return () => clearInterval(interval);
  }, [isFacebook, wsConnected, loadConversations]);

  // Fallback polling for messages: Only if WebSocket is not connected
  useEffect(() => {
    if (!isFacebook || !selectedConversationId || wsConnected) return;

    const interval = setInterval(() => {
      loadMessages();
    }, 5000); // Poll every 5 seconds as fallback

    return () => clearInterval(interval);
  }, [isFacebook, selectedConversationId, wsConnected, loadMessages]);

  const filteredConversations = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return conversations;
    return conversations.filter((c) => {
      return (
        c.title.toLowerCase().includes(q) ||
        (c.lastMessage || '').toLowerCase().includes(q)
      );
    });
  }, [conversations, query]);

  const selectedConversation = useMemo(() => {
    return conversations.find((c) => c.id === selectedConversationId) || null;
  }, [conversations, selectedConversationId]);

  function selectConversation(id) {
    setSelectedConversationId(id);
  }

  async function sendMessage(text) {
    if (!selectedConversationId || !selectedConversation) return;
    const trimmed = text.trim();
    if (!trimmed) return;

    try {
      if (isFacebook) {
        // Use real API for Facebook
        await inboxApi.sendMessage(platform, selectedConversationId, trimmed);
        // Reload messages to get updated list
        const msgList = await inboxApi.getMessages(platform, selectedConversationId);
        setMessages(msgList);
        // Reload conversations to update lastMessage
        const convList = await inboxApi.getConversations(platform);
        setConversations(convList);
      } else {
        // Use mock data for other platforms
        addMessage({ conversationId: selectedConversationId, role: 'assistant', text: trimmed });
        setConversations(getMockConversations(platform));
        setMessages(getMockMessages(selectedConversationId));
      }
    } catch (err) {
      console.error('Failed to send message:', err);
      alert('Failed to send message: ' + err.message);
    }
  }

  async function toggleAi(enabled) {
    if (!selectedConversationId || !selectedConversation) return;

    try {
      if (isFacebook) {
        // Use real API for Facebook - need userId from conversation
        const userId = selectedConversation.userId || selectedConversationId;
        await inboxApi.toggleAi(platform, userId, enabled);
        // Reload conversations to get updated aiEnabled status
        const convList = await inboxApi.getConversations(platform);
        setConversations(convList);
      } else {
        // Use mock data for other platforms
        setConversationAiEnabled(selectedConversationId, enabled);
        setConversations(getMockConversations(platform));
      }
    } catch (err) {
      console.error('Failed to toggle AI:', err);
      alert('Failed to toggle AI: ' + err.message);
    }
  }

  return {
    query,
    setQuery,
    conversations: filteredConversations,
    selectedConversation,
    messages,
    loading,
    error,
    selectConversation,
    sendMessage,
    toggleAi,
  };
}
