import requests
from typing import Optional, List, Dict, Any
from sqlmodel import Session, select
from database.models.whatsapp.user import User as WhatsAppUser
from database.models.whatsapp.thread import Thread as WhatsAppThread
from database.models.connections import get_session
from dotenv import load_dotenv
from datetime import datetime
import os
import json
import uuid

load_dotenv()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
GRAPH_API_BASE_URL = os.getenv("GRAPH_API_BASE_URL")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")

def send_whatsapp_message(to: str, message: str):
    """Send message via WhatsApp Cloud API"""
    # Check if tokens are configured
    if not WHATSAPP_TOKEN or not GRAPH_API_BASE_URL or not PHONE_NUMBER_ID:
        print("Warning: WhatsApp tokens not configured. Message not sent.")
        return {"error": "WhatsApp tokens not configured", "status": "skipped"}
    
    url = f"{GRAPH_API_BASE_URL}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message}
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
        print(f"Exception sending WhatsApp message: {e}")
        return {"error": str(e), "status": "error"}

def extract_whatsapp_info(data: dict):
    """
    Extract sender's WhatsApp ID, sender name, and display phone number
    """
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        wa_id = entry["contacts"][0]["wa_id"]
        name = entry["contacts"][0]["profile"]["name"]
        display_number = entry["metadata"]["display_phone_number"]
        return wa_id, name, display_number
    except Exception as e:
        print("Error extracting WhatsApp info:", e)
        return None, None, None

def get_user_by_wa_id(session: Session, wa_id: str) -> Optional[WhatsAppUser]:
    """
    Get user by WhatsApp ID
    
    Args:
        session: Database session
        wa_id: WhatsApp ID (e.g., "919876543210@c.us" or phone number)
    
    Returns:
        WhatsAppUser object if found, None otherwise
    """
    statement = select(WhatsAppUser).where(WhatsAppUser.wa_id == wa_id)
    user = session.exec(statement).first()
    return user

def create_or_get_user(session: Session, wa_id: str, number: Optional[str] = None, username: Optional[str] = None, ai_enabled: bool = False) -> WhatsAppUser:
    """
    Create or get WhatsApp user
    
    Args:
        session: Database session
        wa_id: WhatsApp ID
        number: Phone number (optional)
        username: Username (optional)
        ai_enabled: Whether AI is enabled for this user
    
    Returns:
        WhatsAppUser object
    """
    user = get_user_by_wa_id(session, wa_id)
    if not user:
        user = WhatsAppUser(
            wa_id=wa_id,
            number=number,
            username=username,
            ai_enabled=ai_enabled
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    return user

def get_thread_by_user_id(session: Session, user_id: str) -> Optional[WhatsAppThread]:
    """
    Get the latest thread for a user
    
    Args:
        session: Database session
        user_id: User ID (wa_id)
    
    Returns:
        WhatsAppThread object if found, None otherwise
    """
    statement = select(WhatsAppThread).where(WhatsAppThread.user_id == user_id).order_by(WhatsAppThread.updated_at.desc())
    thread = session.exec(statement).first()
    return thread

def create_thread(session: Session, user_id: str) -> WhatsAppThread:
    """
    Create a new thread for a user
    
    Args:
        session: Database session
        user_id: User ID (wa_id)
    
    Returns:
        WhatsAppThread object
    """
    thread = WhatsAppThread(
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

def get_or_create_thread(session: Session, user_id: str) -> WhatsAppThread:
    """
    Get existing thread or create a new one for a user
    
    Args:
        session: Database session
        user_id: User ID (wa_id)
    
    Returns:
        WhatsAppThread object
    """
    thread = get_thread_by_user_id(session, user_id)
    if not thread:
        thread = create_thread(session, user_id)
    return thread

def add_message_to_thread(
    session: Session,
    thread: WhatsAppThread,
    content: str,
    role: str = "user",
    is_ai_generated: bool = False
) -> WhatsAppThread:
    """
    Add a message to a thread
    
    Args:
        session: Database session
        thread: WhatsAppThread object
        content: Message content
        role: Message role ("user" or "assistant")
        is_ai_generated: Whether this message is AI-generated
    
    Returns:
        Updated WhatsAppThread object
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
    wa_id: str,
    number: Optional[str] = None,
    username: Optional[str] = None,
    message_text: str = "",
    ai_enabled: bool = False
) -> Dict[str, Any]:
    """
    Handle incoming WhatsApp message and store in database
    
    Args:
        session: Database session
        wa_id: WhatsApp ID
        number: Phone number (optional)
        username: Username (optional)
        message_text: Message text content
        ai_enabled: Whether AI is enabled for this user
    
    Returns:
        Dictionary with user, thread, and message info
    """
    # Create or get user
    user = create_or_get_user(session, wa_id, number, username, ai_enabled)
    
    # Get or create thread
    thread = get_or_create_thread(session, user.wa_id)
    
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
    wa_id: str,
    number: Optional[str] = None,
    username: Optional[str] = None,
    ai_enabled: Optional[bool] = None
) -> Optional[WhatsAppUser]:
    """
    Update user by WhatsApp ID
    
    Args:
        session: Database session
        wa_id: WhatsApp ID of the user to update
        number: Phone number to update (optional)
        username: Username to update (optional)
        ai_enabled: AI enabled status to update (optional)
    
    Returns:
        Updated WhatsAppUser object if found and updated, None if user not found
    """
    user = get_user_by_wa_id(session, wa_id)
    if not user:
        return None
    
    # Update only provided fields
    if number is not None:
        user.number = number
    if username is not None:
        user.username = username
    if ai_enabled is not None:
        user.ai_enabled = ai_enabled
    
    session.add(user)
    session.commit()
    session.refresh(user)
    return user