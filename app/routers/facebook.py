from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session
from database.models.connections import get_session
from app.services.facebook_service import (
    handle_incoming_message,
    send_messenger_message,
    extract_messenger_info,
    get_user_profile_from_facebook,
    get_user_by_username_id,
    get_or_create_thread,
    add_message_to_thread
)
from typing import Dict, Any
from dotenv import load_dotenv
import os
import json

load_dotenv()
VERIFY_TOKEN = os.getenv("MESSENGER_VERIFY_TOKEN", "your_verify_token_here")

router = APIRouter(prefix="/api/facebook", tags=["Facebook/Messenger"])

@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = None,
    hub_verify_token: str = None,
    hub_challenge: str = None
):
    """
    Verify webhook for Messenger
    Facebook will send a GET request to verify the webhook
    """
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    else:
        raise HTTPException(status_code=403, detail="Verification failed")

@router.post("/webhook")
async def messenger_webhook(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    Handle incoming Messenger messages
    Facebook will send POST requests here when messages are received
    """
    try:
        data = await request.json()
        
        # Extract message info
        sender_id, message_text, username_from_webhook = extract_messenger_info(data)
        
        if not sender_id or not message_text:
            return {"status": "ok"}
        
        # Get username - try webhook first, then Facebook API, fallback to sender_id
        username = username_from_webhook
        if not username:
            # Try to fetch from Facebook Graph API
            username = get_user_profile_from_facebook(sender_id)
        if not username:
            # Fallback to sender_id if nothing else works
            username = sender_id
        
        # Handle the message and store in database
        result = handle_incoming_message(
            session=session,
            sender_id=sender_id,
            username=username,
            message_text=message_text,
            ai_enabled=False  # You can check user's ai_enabled status
        )
        
        # Hardcoded response for now (until AI is enabled)
        hardcoded_response = "Thank you for your message! We have received it and will get back to you soon."
        
        # Add response to thread
        add_message_to_thread(
            session=session,
            thread=result["thread"],
            content=hardcoded_response,
            role="assistant",
            is_ai_generated=False
        )
        
        # Send response back to user
        send_messenger_message(sender_id, hardcoded_response)
        
        return {"status": "ok"}
    
    except Exception as e:
        print(f"Error handling Messenger webhook: {e}")
        return {"status": "error", "message": str(e)}

@router.get("/users/{username_id}")
async def get_user(
    username_id: str,
    session: Session = Depends(get_session)
):
    """Get Facebook user by username_id"""
    user = get_user_by_username_id(session, username_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/send-message")
async def send_message(
    recipient_id: str,
    message: str,
    session: Session = Depends(get_session)
):
    """Send a message via Messenger"""
    try:
        response = send_messenger_message(recipient_id, message)
        
        # Optionally store sent message in database
        user = get_user_by_username_id(session, recipient_id)
        if user:
            thread = get_or_create_thread(session, user.username_id)
            add_message_to_thread(
                session=session,
                thread=thread,
                content=message,
                role="assistant",
                is_ai_generated=False
            )
        
        return {"status": "success", "response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

