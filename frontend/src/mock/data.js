const now = Date.now();

export const PLATFORMS = [
  { key: 'facebook', label: 'Facebook' },
  { key: 'whatsapp', label: 'WhatsApp' },
  { key: 'instagram', label: 'Instagram' },
  { key: 'email', label: 'Email' },
];

/**
 * Unified conversation model:
 * { id, platform, title, lastMessage, updatedAt, unreadCount, aiEnabled }
 */
const conversations = [
  {
    id: 'fb-1',
    platform: 'facebook',
    title: 'John Doe',
    lastMessage: 'Hello, I need help',
    updatedAt: now - 1000 * 60 * 5,
    unreadCount: 2,
    aiEnabled: true,
  },
  {
    id: 'fb-2',
    platform: 'facebook',
    title: 'Sarah',
    lastMessage: 'Thanks!',
    updatedAt: now - 1000 * 60 * 60,
    unreadCount: 0,
    aiEnabled: false,
  },
  {
    id: 'wa-1',
    platform: 'whatsapp',
    title: '+1 555 010 2020',
    lastMessage: 'Is this available?',
    updatedAt: now - 1000 * 60 * 8,
    unreadCount: 1,
    aiEnabled: true,
  },
  {
    id: 'ig-1',
    platform: 'instagram',
    title: '@meenal_ejaz',
    lastMessage: 'Can you share details?',
    updatedAt: now - 1000 * 60 * 20,
    unreadCount: 0,
    aiEnabled: true,
  },
  {
    id: 'em-1',
    platform: 'email',
    title: 'Customer <customer@example.com>',
    lastMessage: 'Invoice request',
    updatedAt: now - 1000 * 60 * 60 * 6,
    unreadCount: 0,
    aiEnabled: false,
  },
];

/**
 * Unified message model:
 * { id, conversationId, role: 'user'|'assistant', text, createdAt }
 */
const messages = [
  {
    id: 'm-1',
    conversationId: 'fb-1',
    role: 'user',
    text: 'Hello',
    createdAt: now - 1000 * 60 * 10,
  },
  {
    id: 'm-2',
    conversationId: 'fb-1',
    role: 'assistant',
    text: 'Hi! How can I help you today?',
    createdAt: now - 1000 * 60 * 9,
  },
  {
    id: 'm-3',
    conversationId: 'fb-1',
    role: 'user',
    text: 'I need help with my order.',
    createdAt: now - 1000 * 60 * 7,
  },
  {
    id: 'm-4',
    conversationId: 'wa-1',
    role: 'user',
    text: 'Is this available?',
    createdAt: now - 1000 * 60 * 8,
  },
  {
    id: 'm-5',
    conversationId: 'wa-1',
    role: 'assistant',
    text: 'Yes, it is available. What would you like to know?',
    createdAt: now - 1000 * 60 * 7,
  },
  {
    id: 'm-6',
    conversationId: 'ig-1',
    role: 'user',
    text: 'Can you share details?',
    createdAt: now - 1000 * 60 * 20,
  },
  {
    id: 'm-7',
    conversationId: 'em-1',
    role: 'user',
    text: 'Hi, please send me the invoice for last month.',
    createdAt: now - 1000 * 60 * 60 * 6,
  },
];

export function getConversations(platform) {
  return conversations
    .filter((c) => c.platform === platform)
    .sort((a, b) => b.updatedAt - a.updatedAt);
}

export function getMessages(conversationId) {
  return messages
    .filter((m) => m.conversationId === conversationId)
    .sort((a, b) => a.createdAt - b.createdAt);
}

export function addMessage({ conversationId, role, text }) {
  const msg = {
    id: `m-${Math.random().toString(16).slice(2)}`,
    conversationId,
    role,
    text,
    createdAt: Date.now(),
  };
  messages.push(msg);

  const convo = conversations.find((c) => c.id === conversationId);
  if (convo) {
    convo.lastMessage = text;
    convo.updatedAt = msg.createdAt;
  }

  return msg;
}

export function setConversationAiEnabled(conversationId, enabled) {
  const convo = conversations.find((c) => c.id === conversationId);
  if (convo) convo.aiEnabled = enabled;
  return convo;
}
