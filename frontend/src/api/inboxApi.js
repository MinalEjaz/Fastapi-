/**
 * API functions for inbox/conversations
 * Platform-specific API calls
 */

import { http } from './http';

/**
 * Get conversations for a platform
 * @param {string} platform - 'facebook', 'whatsapp', 'instagram', 'email'
 * @returns {Promise<Array>} List of conversations
 */
export async function getConversations(platform) {
  if (platform === 'facebook') {
    const response = await http.get('/api/facebook/conversations');
    return response.conversations || [];
  }
  
  // For other platforms, return empty array (will use mock data)
  return [];
}

/**
 * Get messages for a conversation
 * @param {string} platform - Platform name
 * @param {string} conversationId - Conversation/thread ID
 * @returns {Promise<Array>} List of messages
 */
export async function getMessages(platform, conversationId) {
  if (platform === 'facebook') {
    const response = await http.get(`/api/facebook/conversations/${conversationId}/messages`);
    return response.messages || [];
  }
  
  // For other platforms, return empty array (will use mock data)
  return [];
}

/**
 * Send a message to a conversation
 * @param {string} platform - Platform name
 * @param {string} conversationId - Conversation/thread ID
 * @param {string} text - Message text
 * @returns {Promise<Object>} Response from API
 */
export async function sendMessage(platform, conversationId, text) {
  if (platform === 'facebook') {
    return await http.post(`/api/facebook/conversations/${conversationId}/messages`, { message: text });
  }
  
  // For other platforms, return success (will use mock data)
  return { status: 'success' };
}

/**
 * Toggle AI for a user
 * @param {string} platform - Platform name
 * @param {string} userId - User ID (username_id for Facebook)
 * @param {boolean} enabled - Enable or disable AI
 * @returns {Promise<Object>} Updated user info
 */
export async function toggleAi(platform, userId, enabled) {
  if (platform === 'facebook') {
    return await http.patch(`/api/facebook/users/${userId}/ai`, { enabled });
  }
  
  // For other platforms, return success (will use mock data)
  return { ai_enabled: enabled };
}
