import requests
from typing import Optional, List, Dict, Any
from sqlmodel import Session, select
from database.models.facebook.user import User as FacebookUser
from database.models.facebook.thread import Thread as FacebookThread
from database.models.connections import get_session
from dotenv import load_dotenv
from datetime import datetime
import os
import json
import uuid

load_dotenv()

MESSENGER_PAGE_ACCESS_TOKEN = os.getenv("MESSENGER_PAGE_ACCESS_TOKEN")
MESSENGER_API_BASE_URL = os.getenv("MESSENGER_API_BASE_URL", "https://graph.facebook.com/v18.0")

def send_messenger_message(recipient_id: str, message: str):
    """Send message via Messenger API"""
    # Check if tokens are configured
    if not MESSENGER_PAGE_ACCESS_TOKEN or not MESSENGER_API_BASE_URL:
        print("Warning: Messenger tokens not configured. Message not sent.")
        return {"error": "Messenger tokens not configured", "status": "skipped"}
    
    url = f"{MESSENGER_API_BASE_URL}/me/messages"
    headers = {
        "Authorization": f"Bearer {MESSENGER_PAGE_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": message}
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 200:
            print("Error sending message:", response.text)
            return {"error": response.text, "status": "failed"}
        else:
            print("Message sent successfully.")
            return response.json()
    except Exception as e:
        print(f"Exception sending Messenger message: {e}")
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
        entry = data["entry"][0]
        messaging = entry["messaging"][0]
        sender_id = messaging["sender"]["id"]
        message_text = messaging["message"]["text"] if "message" in messaging and "text" in messaging["message"] else None
        
        # Try to get username from webhook (if available in postback or other fields)
        username = None
        if "postback" in messaging:
            # Sometimes username might be in postback
            username = messaging["postback"].get("title") or messaging["postback"].get("payload")
        elif "sender" in messaging and "name" in messaging["sender"]:
            # If name is directly in sender object
            username = messaging["sender"]["name"]
        
        return sender_id, message_text, username
    except Exception as e:
        print("Error extracting Messenger info:", e)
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
        
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            profile = response.json()
            return profile.get("name") or profile.get("first_name") or user_id
        else:
            print(f"Error fetching Facebook profile: {response.text}")
            return None
    except Exception as e:
        print(f"Exception fetching Facebook profile: {e}")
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

def create_or_get_user(session: Session, username_id: str, username: str, ai_enabled: bool = False) -> FacebookUser:
    """
    Create or get Facebook user
    
    Args:
        session: Database session
        username_id: Facebook user ID
        username: Username
        ai_enabled: Whether AI is enabled for this user
    
    Returns:
        FacebookUser object
    """
    user = get_user_by_username_id(session, username_id)
    if not user:
        user = FacebookUser(
            username_id=username_id,
            username=username,
            ai_enabled=ai_enabled
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    return user

def get_thread_by_user_id(session: Session, user_id: str) -> Optional[FacebookThread]:
    """
    Get the latest thread for a user
    
    Args:
        session: Database session
        user_id: User ID (username_id)
    
    Returns:
        FacebookThread object if found, None otherwise
    """
    statement = select(FacebookThread).where(FacebookThread.user_id == user_id).order_by(FacebookThread.updated_at.desc())
    thread = session.exec(statement).first()
    return thread

def create_thread(session: Session, user_id: str) -> FacebookThread:
    """
    Create a new thread for a user
    
    Args:
        session: Database session
        user_id: User ID (username_id)
    
    Returns:
        FacebookThread object
    """
    thread = FacebookThread(
        id=str(uuid.uuid4()),
        user_id=user_id,
        messages="[]",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(thread)
    session.commit()
    session.refresh(thread)
    return thread

def get_or_create_thread(session: Session, user_id: str) -> FacebookThread:
    """
    Get existing thread or create a new one for a user
    
    Args:
        session: Database session
        user_id: User ID (username_id)
    
    Returns:
        FacebookThread object
    """
    thread = get_thread_by_user_id(session, user_id)
    if not thread:
        thread = create_thread(session, user_id)
    return thread

def add_message_to_thread(
    session: Session,
    thread: FacebookThread,
    content: str,
    role: str = "user",
    is_ai_generated: bool = False
) -> FacebookThread:
    """
    Add a message to a thread
    
    Args:
        session: Database session
        thread: FacebookThread object
        content: Message content
        role: Message role ("user" or "assistant")
        is_ai_generated: Whether this message is AI-generated
    
    Returns:
        Updated FacebookThread object
    """
    # Parse existing messages
    messages = json.loads(thread.messages) if thread.messages else []
    
    # Add new message
    new_message = {
        "content": content,
        "role": role,
        "isAIGenerated": is_ai_generated,
        "timestamp": datetime.utcnow().isoformat()
    }
    messages.append(new_message)
    
    # Update thread
    thread.messages = json.dumps(messages)
    thread.updated_at = datetime.utcnow()
    
    session.add(thread)
    session.commit()
    session.refresh(thread)
    return thread

def handle_incoming_message(
    session: Session,
    sender_id: str,
    username: str,
    message_text: str,
    ai_enabled: bool = False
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
    # Create or get user
    user = create_or_get_user(session, sender_id, username, ai_enabled)
    
    # Get or create thread
    thread = get_or_create_thread(session, user.username_id)
    
    # Add user message to thread
    thread = add_message_to_thread(
        session,
        thread,
        message_text,
        role="user",
        is_ai_generated=False
    )
    
    return {
        "user": user,
        "thread": thread,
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
    
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

