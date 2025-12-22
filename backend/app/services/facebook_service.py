import requests
from typing import Optional, List, Dict, Any
from sqlmodel import Session, select
from database.models.facebook.user import User as FacebookUser
from database.models.facebook.message import Message as FacebookMessage, MessageRole
from database.models.connections import get_session
from dotenv import load_dotenv
from datetime import datetime
import os
import json
import uuid
import logging

load_dotenv()

MESSENGER_PAGE_ACCESS_TOKEN = os.getenv("MESSENGER_PAGE_ACCESS_TOKEN")
MESSENGER_API_BASE_URL = os.getenv("MESSENGER_API_BASE_URL", "https://graph.facebook.com/v24.0")


logger = logging.getLogger(__name__)


def get_token_info(access_token: str = None) -> Optional[Dict[str, Any]]:
    """
    Get information about a Facebook access token including expiration time.
    
    Args:
        access_token: Token to check (defaults to MESSENGER_PAGE_ACCESS_TOKEN)
    
    Returns:
        dict with token info including expires_at, or None if error
    """
    token = access_token or MESSENGER_PAGE_ACCESS_TOKEN
    if not token:
        logger.error("No access token provided")
        return None
    
    try:
        url = f"{MESSENGER_API_BASE_URL}/debug_token"
        params = {
            "input_token": token,
            "access_token": token  # Can use the same token for debugging
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "data" in data:
                token_data = data["data"]
                expires_at = token_data.get("expires_at")
                
                if expires_at:
                    from datetime import datetime
                    exp_time = datetime.fromtimestamp(expires_at)
                    days_left = (exp_time - datetime.now()).days
                    logger.info(
                        "Token expiration info",
                        extra={
                            "expires_at": exp_time.isoformat(),
                            "days_remaining": days_left,
                            "is_valid": token_data.get("is_valid", False)
                        }
                    )
                    return {
                        "expires_at": exp_time.isoformat(),
                        "expires_at_timestamp": expires_at,
                        "days_remaining": days_left,
                        "is_valid": token_data.get("is_valid", False),
                        "scopes": token_data.get("scopes", [])
                    }
                else:
                    logger.info("Token does not expire (long-lived or permanent)")
                    return {
                        "expires_at": None,
                        "is_valid": token_data.get("is_valid", False),
                        "scopes": token_data.get("scopes", [])
                    }
        else:
            logger.error("Failed to get token info", extra={"status_code": response.status_code})
            return None
    except Exception as e:
        logger.error("Exception getting token info", extra={"error": str(e)}, exc_info=True)
        return None


def exchange_for_long_lived_token(short_lived_token: str) -> Optional[str]:
    """
    Exchange a short-lived Page Access Token (1-2 hours) for a long-lived token (60 days).
    
    Args:
        short_lived_token: Short-lived Page Access Token
    
    Returns:
        Long-lived token string, or None if error
    
    Note:
        You need FACEBOOK_APP_ID and FACEBOOK_APP_SECRET in environment variables.
        Long-lived tokens expire in 60 days and need to be refreshed.
    """
    if not FACEBOOK_APP_ID or not FACEBOOK_APP_SECRET:
        logger.error("FACEBOOK_APP_ID and FACEBOOK_APP_SECRET required for token exchange")
        return None
    
    try:
        url = f"{MESSENGER_API_BASE_URL}/oauth/access_token"
        params = {
            "grant_type": "fb_exchange_token",
            "client_id": FACEBOOK_APP_ID,
            "client_secret": FACEBOOK_APP_SECRET,
            "fb_exchange_token": short_lived_token
        }
        
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            long_lived_token = data.get("access_token")
            expires_in = data.get("expires_in", 0)  # seconds
            
            if long_lived_token:
                days = expires_in // 86400  # Convert seconds to days
                logger.info(
                    "Successfully exchanged for long-lived token",
                    extra={"expires_in_days": days}
                )
                return long_lived_token
            else:
                logger.error("No access_token in response", extra={"response": data})
                return None
        else:
            logger.error(
                "Failed to exchange token",
                extra={"status_code": response.status_code, "response": response.text}
            )
            return None
    except Exception as e:
        logger.error("Exception exchanging token", extra={"error": str(e)}, exc_info=True)
        return None

def send_messenger_message(recipient_id: str, message: str):
    """
    Send message via Messenger API
    
    Args:
        recipient_id: Facebook user ID (PSID)
        message: Message text to send
    
    Returns:
        dict: API response or error information
    """
    # Check if tokens are configured
    if not MESSENGER_PAGE_ACCESS_TOKEN:
        error_msg = "MESSENGER_PAGE_ACCESS_TOKEN is not configured"
        logger.error(error_msg)
        return {"error": error_msg, "status": "failed", "status_code": None}
    
    if not MESSENGER_API_BASE_URL:
        error_msg = "MESSENGER_API_BASE_URL is not configured"
        logger.error(error_msg)
        return {"error": error_msg, "status": "failed", "status_code": None}
    
    # Facebook API: /me/messages or /{page-id}/messages
    url = f"{MESSENGER_API_BASE_URL}/me/messages"
    
    # Facebook accepts token in both header and query parameter
    # Using query parameter as primary method (more reliable)
    params = {
        "access_token": MESSENGER_PAGE_ACCESS_TOKEN
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message},
        "messaging_type": "RESPONSE"  # Required for replying to user messages within 24h window
    }
    
    logger.info("Sending Facebook Messenger message", extra={"recipient_id": recipient_id, "url": url})

    try:
        response = requests.post(url, headers=headers, json=payload, params=params, timeout=10)
        
        logger.info(
            "Facebook API response received",
            extra={"recipient_id": recipient_id, "status_code": response.status_code}
        )
        
        if response.status_code != 200:
            error_body = response.text
            logger.error(
                "Facebook API returned error",
                extra={
                    "recipient_id": recipient_id,
                    "status_code": response.status_code,
                    "response_body": error_body[:500]  # Limit log size
                }
            )
            
            # Parse error for better debugging
            try:
                error_data = response.json()
                if "error" in error_data:
                    error_info = error_data["error"]
                    error_code = error_info.get('code')
                    error_type = error_info.get('type', 'Unknown')
                    error_message = error_info.get('message', 'Unknown')
                    
                    logger.error(
                        "Facebook API error details",
                        extra={
                            "recipient_id": recipient_id,
                            "error_code": error_code,
                            "error_type": error_type,
                            "error_message": error_message
                        }
                    )
                    
                    # Common error codes with helpful messages
                    if error_code == 190:
                        logger.error("Token expired or invalid! Please regenerate your Page Access Token.")
                    elif error_code == 10:
                        logger.error("Permission denied! Check if your app has 'pages_messaging' permission.")
                    elif error_code == 200:
                        logger.error("Invalid recipient! Check if the recipient_id is correct.")
                    elif response.status_code == 403:
                        logger.error("403 Forbidden - Check token permissions, expiration, or app mode.")
            except Exception:
                pass  # If JSON parsing fails, we already logged the raw response
            
            return {"error": error_body, "status": "failed", "status_code": response.status_code}
        else:
            try:
                response_data = response.json()
                logger.info(
                    "Facebook Messenger message sent successfully",
                    extra={
                        "recipient_id": recipient_id,
                        "message_id": response_data.get("message_id"),
                        "status": "success"
                    }
                )
                return response_data
            except Exception as e:
                logger.warning(
                    "Could not parse response JSON",
                    extra={"recipient_id": recipient_id, "error": str(e)}
                )
                return {"status": "success", "raw_response": response.text}
    except requests.exceptions.RequestException as e:
        logger.error(
            "Exception sending Facebook Messenger message",
            extra={"recipient_id": recipient_id, "error": str(e)},
            exc_info=True
        )
        return {"error": str(e), "status": "error"}

def extract_messenger_info(data: dict):
    """
    Extract sender's Messenger ID, username, and message content
    Facebook webhook structure:
    {
        "entry": [{
            "messaging": [{
                "sender": {"id": "USER_ID"},
                "recipient": {"id": "PAGE_ID"},
                "message": {"text": "message text"}
            }]
        }]
    }
    """
    try:
        logger.debug("Extracting Messenger info from webhook data")
        
        entry = data["entry"][0]
        messaging = entry["messaging"][0]
        sender_id = messaging["sender"]["id"]
        
        # Extract message content from multiple payload shapes
        message_text = None
        message_payload = messaging.get("message", {}) if "message" in messaging else {}
        postback_payload = messaging.get("postback", {})

        # 1) Regular text message
        if "text" in message_payload:
            message_text = message_payload["text"]
        # 2) Quick reply payload
        elif "quick_reply" in message_payload and "payload" in message_payload["quick_reply"]:
            message_text = message_payload["quick_reply"]["payload"]
        # 3) Postback payload/title
        elif postback_payload:
            message_text = postback_payload.get("payload") or postback_payload.get("title")
        # 4) Attachments (take a basic description)
        elif "attachments" in message_payload and message_payload["attachments"]:
            first_attachment = message_payload["attachments"][0]
            attachment_type = first_attachment.get("type")
            message_text = f"[attachment:{attachment_type}]"
        
        # Try to get username from webhook (if available in postback or other fields)
        username = None
        if postback_payload:
            username = postback_payload.get("title") or postback_payload.get("payload")
        elif "sender" in messaging and "name" in messaging["sender"]:
            # If name is directly in sender object
            username = messaging["sender"]["name"]
        
        logger.info(
            "Extracted Messenger info",
            extra={
                "sender_id": sender_id,
                "has_message": message_text is not None,
                "has_username": username is not None
            }
        )
        
        return sender_id, message_text, username
    except Exception as e:
        logger.error("Error extracting Messenger info", extra={"error": str(e)}, exc_info=True)
        return None, None, None

def get_user_profile_from_facebook(user_id: str):
    """
    Fetch user profile information from Facebook Graph API
    This requires the user to have granted permissions
    """
    if not MESSENGER_PAGE_ACCESS_TOKEN:
        return None
    
    try:
        url = f"{MESSENGER_API_BASE_URL}/{user_id}"
        headers = {
            "Authorization": f"Bearer {MESSENGER_PAGE_ACCESS_TOKEN}"
        }
        params = {
            "fields": "first_name,last_name,name",
            "access_token": MESSENGER_PAGE_ACCESS_TOKEN
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            profile = response.json()
            name = profile.get("name") or profile.get("first_name") or user_id
            logger.debug("Fetched Facebook user profile", extra={"user_id": user_id, "name": name})
            return name
        else:
            logger.warning("Could not fetch Facebook user profile", extra={"user_id": user_id, "status_code": response.status_code})
            return None
    except Exception as e:
        logger.error("Exception fetching Facebook user profile", extra={"user_id": user_id, "error": str(e)})
        return None

def get_user_by_username_id(session: Session, username_id: str) -> Optional[FacebookUser]:
    """
    Get user by username_id
    
    Args:
        session: Database session
        username_id: Username ID (Facebook user ID)
    
    Returns:
        FacebookUser object if found, None otherwise
    """
    statement = select(FacebookUser).where(FacebookUser.username_id == username_id)
    user = session.exec(statement).first()
    return user

def create_or_get_user(session: Session, username_id: str, username: str, ai_enabled: bool = True) -> FacebookUser:
    """
    Create or get Facebook user
    
    Args:
        session: Database session
        username_id: Facebook user ID
        username: Username
        ai_enabled: Whether AI is enabled for this user (default: True)
    
    Returns:
        FacebookUser object
    """
    user = get_user_by_username_id(session, username_id)
    if not user:
        # Create new user with AI enabled by default
        # created_at and updated_at will be set automatically by default_factory
        user = FacebookUser(
            username_id=username_id,
            username=username,
            ai_enabled=ai_enabled
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        logger.info(f"Created new user with ai_enabled={ai_enabled}", extra={"user_id": username_id})
    else:
        # Update username if provided and different
        if username and user.username != username:
            user.username = username
            session.add(user)
            session.commit()
            session.refresh(user)
        
        # DO NOT change existing user's AI setting - preserve their preference
        # AI can only be changed via the frontend toggle or API endpoint
        logger.debug(f"Existing user found, preserving ai_enabled={user.ai_enabled}", extra={"user_id": username_id})
    
    return user

def get_messages_by_user_id(session: Session, user_id: str) -> List[FacebookMessage]:
    """
    Get all messages for a user ordered by created_at (newest first)
    
    Args:
        session: Database session
        user_id: User ID (username_id)
    
    Returns:
        List of FacebookMessage objects
    """
    statement = select(FacebookMessage).where(
        FacebookMessage.user_id == user_id
    ).order_by(FacebookMessage.created_at.desc())
    messages = session.exec(statement).all()
    return list(messages)

def get_all_users_with_messages(session: Session) -> List[str]:
    """
    Get all user IDs that have messages (for conversations list)
    
    Args:
        session: Database session
    
    Returns:
        List of unique user IDs
    """
    statement = select(FacebookMessage.user_id).distinct()
    user_ids = session.exec(statement).all()
    return list(user_ids)

def save_message_to_table(
    session: Session,
    user_id: str,
    message: str,
    role: MessageRole
) -> FacebookMessage:
    """
    Save a message to the facebook_messages table
    
    Args:
        session: Database session
        user_id: Facebook user ID (username_id)
        message: Message content
        role: Message role (USER, AI, or ADMIN)
    
    Returns:
        FacebookMessage object
    """
    facebook_message = FacebookMessage(
        message=message,
        role=role,
        user_id=user_id
    )
    session.add(facebook_message)
    session.commit()
    session.refresh(facebook_message)
    
    logger.info(
        "Message saved to facebook_messages table",
        extra={
            "message_id": facebook_message.id,
            "user_id": user_id,
            "role": role.value
        }
    )
    
    return facebook_message

def build_conversation_context_from_messages(
    session: Session,
    user_id: str,
    max_messages: int = 10
) -> List[Dict[str, str]]:
    """
    Build conversation context from facebook_messages table for AI generation
    
    Args:
        session: Database session
        user_id: Facebook user ID (username_id)
        max_messages: Maximum number of recent messages to include
    
    Returns:
        List of message dictionaries formatted for AI provider
    """
    # Get recent messages for this user
    statement = select(FacebookMessage).where(
        FacebookMessage.user_id == user_id
    ).order_by(FacebookMessage.created_at.desc()).limit(max_messages)
    
    messages = session.exec(statement).all()
    
    # Reverse to get chronological order (oldest first)
    messages = list(reversed(messages))
    
    # Build formatted messages for AI
    formatted_messages = []
    
    # Add conversation history
    for msg in messages:
        # Map role: MessageRole.USER -> "user", MessageRole.AI -> "assistant"
        role = "user" if msg.role == MessageRole.USER else "assistant"
        content = msg.message
        
        if content:  # Only add non-empty messages
            formatted_messages.append({
                "role": role,
                "content": content
            })
    
    logger.info(f"Built context with {len(formatted_messages)} messages for user {user_id}")
    return formatted_messages


def handle_incoming_message(
    session: Session,
    sender_id: str,
    username: str,
    message_text: str,
    ai_enabled: bool = True
) -> Dict[str, Any]:
    """
    Handle incoming Messenger message and store in database
    
    Args:
        session: Database session
        sender_id: Facebook sender ID
        username: Username
        message_text: Message text content
        ai_enabled: Whether AI is enabled for this user
    
    Returns:
        Dictionary with user, thread, and message info
    """
    logger.info(
        "Handling incoming Messenger message",
        extra={"sender_id": sender_id, "username": username, "has_message": bool(message_text)}
    )
    
    # Create or get user
    user = create_or_get_user(session, sender_id, username, ai_enabled)
    logger.debug("User created/retrieved", extra={"user_id": user.username_id})
    
    # Save message to facebook_messages table
    save_message_to_table(
        session=session,
        user_id=sender_id,
        message=message_text,
        role=MessageRole.USER
    )
    
    logger.info("Incoming message processed and saved", extra={"sender_id": sender_id})
    
    return {
        "user": user,
        "message": message_text
    }

def update_user(
    session: Session,
    username_id: str,
    username: Optional[str] = None,
    ai_enabled: Optional[bool] = None
) -> Optional[FacebookUser]:
    """
    Update user by username_id
    
    Args:
        session: Database session
        username_id: Username ID of the user to update
        username: Username to update (optional)
        ai_enabled: AI enabled status to update (optional)
    
    Returns:
        Updated FacebookUser object if found and updated, None if user not found
    """
    user = get_user_by_username_id(session, username_id)
    if not user:
        return None
    
    # Update only provided fields
    if username is not None:
        user.username = username
    if ai_enabled is not None:
        user.ai_enabled = ai_enabled
    
    # Update timestamp if any field was changed
    if username is not None or ai_enabled is not None:
        user.updated_at = datetime.utcnow()
    
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

