from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session
from database.models.connections import get_session
from app.services.whatsapp_service import (
    handle_incoming_message,
    send_whatsapp_message,
    extract_whatsapp_info,
    get_user_by_wa_id,
    get_or_create_thread,
    add_message_to_thread
)
from typing import Dict, Any
from dotenv import load_dotenv
import os
import json

load_dotenv()
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "your_verify_token_here")

router = APIRouter(prefix="/api/whatsapp", tags=["WhatsApp"])

@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = None,
    hub_verify_token: str = None,
    hub_challenge: str = None
):
    """
    Verify webhook for WhatsApp
    Meta will send a GET request to verify the webhook
    """
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    else:
        raise HTTPException(status_code=403, detail="Verification failed")

@router.post("/webhook")
async def whatsapp_webhook(
    request: Request,
    session: Session = Depends(get_session)
):
    """
    Handle incoming WhatsApp messages
    Meta will send POST requests here when messages are received
    """
    try:
        data = await request.json()
        
        # Extract message info
        wa_id, name, display_number = extract_whatsapp_info(data)
        
        if not wa_id:
            return {"status": "ok"}
        
        # Extract message text from WhatsApp webhook
        try:
            entry = data["entry"][0]["changes"][0]["value"]
            message_text = entry["messages"][0]["text"]["body"] if "messages" in entry and len(entry["messages"]) > 0 and "text" in entry["messages"][0] else ""
        except:
            message_text = ""
        
        if not message_text:
            return {"status": "ok"}
        
        # Handle the message and store in database
        result = handle_incoming_message(
            session=session,
            wa_id=wa_id,
            number=display_number,
            username=name,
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
        send_whatsapp_message(wa_id, hardcoded_response)
        
        return {"status": "ok"}
    
    except Exception as e:
        print(f"Error handling WhatsApp webhook: {e}")
        return {"status": "error", "message": str(e)}

@router.get("/users/{wa_id}")
async def get_user(
    wa_id: str,
    session: Session = Depends(get_session)
):
    """Get WhatsApp user by wa_id"""
    user = get_user_by_wa_id(session, wa_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/send-message")
async def send_message(
    to: str,
    message: str,
    session: Session = Depends(get_session)
):
    """Send a message via WhatsApp"""
    try:
        response = send_whatsapp_message(to, message)
        
        # Optionally store sent message in database
        user = get_user_by_wa_id(session, to)
        if user:
            thread = get_or_create_thread(session, user.wa_id)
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

