/**
 * Utility functions for text manipulation
 */

/**
 * Truncate text to a specific number of words
 * Similar to WhatsApp message preview
 * 
 * @param {string} text - The text to truncate
 * @param {number} maxWords - Maximum number of words (default: 6)
 * @returns {string} - Truncated text with ellipsis if needed
 */
export function truncateWords(text, maxWords = 6) {
  if (!text || typeof text !== 'string') {
    return '';
  }

  // Split text into words
  const words = text.trim().split(/\s+/);
  
  // If text has fewer words than max, return as is
  if (words.length <= maxWords) {
    return text;
  }

  // Take first maxWords and join them
  const truncated = words.slice(0, maxWords).join(' ');
  
  // Add ellipsis
  return truncated + '...';
}

/**
 * Truncate text to a specific number of characters
 * 
 * @param {string} text - The text to truncate
 * @param {number} maxLength - Maximum number of characters (default: 50)
 * @returns {string} - Truncated text with ellipsis if needed
 */
export function truncateChars(text, maxLength = 50) {
  if (!text || typeof text !== 'string') {
    return '';
  }

  if (text.length <= maxLength) {
    return text;
  }

  return text.slice(0, maxLength) + '...';
}
