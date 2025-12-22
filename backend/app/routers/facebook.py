from fastapi import APIRouter, Depends, HTTPException, Request, Response, Body
from sqlmodel import Session
from database.models.connections import get_session
from app.services.facebook_service import (
    handle_incoming_message,
    send_messenger_message,
    extract_messenger_info,
    get_user_profile_from_facebook,
    get_user_by_username_id,
    get_token_info,
    get_messages_by_user_id,
    get_all_users_with_messages,
    save_message_to_table
)
from database.models.facebook.message import Message as FacebookMessage, MessageRole
from app.services.ai_service import get_ai_service
from app.services.websocket_manager import manager
from typing import Dict, Any
from dotenv import load_dotenv
from datetime import datetime
import os
import json
import logging

logger = logging.getLogger(__name__)

load_dotenv()
VERIFY_TOKEN = os.getenv("MESSENGER_VERIFY_TOKEN")

router = APIRouter(prefix="/api/facebook", tags=["Facebook/Messenger"])

@router.get("/webhook")
async def verify_webhook(request: Request):
    """
    Verify webhook for Messenger
    Facebook will send a GET request to verify the webhook
    
    Facebook sends query parameters:
    - hub.mode: "subscribe"
    - hub.verify_token: Your verify token
    - hub.challenge: Random string to echo back
    """
    # Get query parameters (Facebook uses dots in parameter names)
    hub_mode = request.query_params.get("hub.mode")
    hub_verify_token = request.query_params.get("hub.verify_token")
    hub_challenge = request.query_params.get("hub.challenge")
    
    # Debug logging
    logger.info(f"🔐 Webhook verification attempt:")
    logger.info(f"   hub.mode: {hub_mode}")
    logger.info(f"   hub.verify_token: {hub_verify_token}")
    logger.info(f"   hub.challenge: {hub_challenge}")
    logger.info(f"   Expected VERIFY_TOKEN: {VERIFY_TOKEN}")
    logger.info(f"   VERIFY_TOKEN is set: {VERIFY_TOKEN is not None}")
    
    # Check if VERIFY_TOKEN is configured
    if not VERIFY_TOKEN:
        logger.error("❌ MESSENGER_VERIFY_TOKEN is not set in environment variables!")
        raise HTTPException(status_code=500, detail="Webhook verification token not configured")
    
    # Verify the webhook
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        logger.info("✅ Webhook verification successful!")
        # Return the challenge as plain text (Facebook expects just the challenge string)
        if hub_challenge:
            return Response(content=str(hub_challenge), media_type="text/plain")
        else:
            logger.error("❌ Challenge parameter missing")
            raise HTTPException(status_code=400, detail="Challenge parameter missing")
    else:
        logger.warning("❌ Webhook verification failed:")
        logger.warning(f"   Mode match: {hub_mode == 'subscribe'}")
        logger.warning(f"   Token match: {hub_verify_token == VERIFY_TOKEN}")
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
        logger.info(f"📥 Received webhook data: {json.dumps(data, indent=2)}")
        
        # Check if this is a messaging event
        if not isinstance(data, dict) or "entry" not in data or len(data.get("entry", [])) == 0:
            logger.warning("⚠️ No entry found in webhook data")
            return {"status": "ok"}
        
        entry = data["entry"][0]
        
        # Check for different event types
        if "messaging" not in entry:
            logger.warning("⚠️ No messaging field in entry")
            return {"status": "ok"}
        
        if len(entry.get("messaging", [])) == 0:
            logger.warning("⚠️ Empty messaging array")
            return {"status": "ok"}
        
        # Check if Messenger tokens are configured
        from app.services.facebook_service import MESSENGER_PAGE_ACCESS_TOKEN, MESSENGER_API_BASE_URL
        if not MESSENGER_PAGE_ACCESS_TOKEN:
            logger.error("❌ MESSENGER_PAGE_ACCESS_TOKEN is not set! Cannot send replies.")
        else:
            logger.info(f"✅ MESSENGER_PAGE_ACCESS_TOKEN is configured (first 10 chars: {MESSENGER_PAGE_ACCESS_TOKEN[:10]}...)")
        
        # Extract message info
        sender_id, message_text, username_from_webhook = extract_messenger_info(data)
        logger.info(f"📨 Extracted - sender_id: {sender_id}, message_text: {message_text[:50] if message_text else None}")
        
        if not sender_id:
            logger.warning("⚠️ No sender_id extracted")
            return {"status": "ok"}
        
        if not message_text:
            # Still return ok - this could be a read receipt, delivery receipt, etc.
            logger.info("ℹ️ No message text (could be read receipt, delivery receipt, etc.)")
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
        # Note: ai_enabled parameter only affects NEW users, existing users keep their current setting
        result = handle_incoming_message(
            session=session,
            sender_id=sender_id,
            username=username,
            message_text=message_text,
            ai_enabled=True  # Default: AI enabled for NEW users only (existing users preserve their setting)
        )
        
        user = result["user"]
        
        logger.info(f"👤 User retrieved: {user.username_id}, ai_enabled: {user.ai_enabled}")
        
        # Check if AI is enabled for this user
        if user.ai_enabled:
            logger.info(f"AI enabled for user {user.username_id}, generating AI response")
            
            try:
                # Get AI service
                ai_service = get_ai_service()
                
                # Build conversation context from messages
                from app.services.facebook_service import build_conversation_context_from_messages
                from app.config.ai_config import get_ai_config
                
                config = get_ai_config()
                context_messages = build_conversation_context_from_messages(
                    session=session,
                    user_id=sender_id,
                    max_messages=config.max_context_messages
                )
                
                # Add system prompt
                formatted_messages = [{
                    "role": "system",
                    "content": config.system_prompt
                }] + context_messages
                
                # Generate AI response using Groq provider directly
                from app.services.providers.groq_provider import GroqProvider
                groq_provider = GroqProvider(
                    api_key=config.groq_api_key,
                    default_model=config.groq_model,
                    base_url=config.groq_base_url
                )
                
                response = await groq_provider.generate_response(
                    messages=formatted_messages,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens
                )
                
                ai_response = response.get("content", "").strip() if response else None
                
                if ai_response:
                    # Save AI response to facebook_messages table
                    save_message_to_table(
                        session=session,
                        user_id=sender_id,
                        message=ai_response,
                        role=MessageRole.AI
                    )
                    
                    # Send AI response to user
                    logger.info(f"📤 Sending AI response to {sender_id}: {ai_response[:50]}...")
                    try:
                        send_result = send_messenger_message(sender_id, ai_response)
                        logger.info(f"📤 Send result: {send_result}")
                        if send_result.get("status") == "failed" or send_result.get("error"):
                            logger.error(f"❌ Failed to send message: {send_result}")
                        else:
                            logger.info(f"✅ AI response sent successfully to user {user.username_id}")
                    except Exception as send_error:
                        logger.error(f"❌ Exception sending AI response: {str(send_error)}", exc_info=True)
                else:
                    # AI generation failed, use fallback
                    logger.warning(f"AI response generation failed for user {user.username_id}, using default response")
                    fallback_response = "I'm having trouble processing that right now. Please try again later."
                    
                    # Save fallback to facebook_messages table
                    save_message_to_table(
                        session=session,
                        user_id=sender_id,
                        message=fallback_response,
                        role=MessageRole.AI
                    )
                    
                    logger.info(f"📤 Sending fallback response to {sender_id}")
                    try:
                        send_result = send_messenger_message(sender_id, fallback_response)
                        logger.info(f"📤 Fallback send result: {send_result}")
                        if send_result.get("status") == "failed" or send_result.get("error"):
                            logger.error(f"❌ Failed to send fallback message: {send_result}")
                    except Exception as send_error:
                        logger.error(f"❌ Exception sending fallback response: {str(send_error)}", exc_info=True)
                    
            except Exception as ai_error:
                logger.error(f"Error in AI service: {str(ai_error)}", exc_info=True)
                # Fallback to default response
                fallback_response = "I'm having trouble processing that right now. Please try again later."
                
                # Save error fallback to facebook_messages table
                save_message_to_table(
                    session=session,
                    user_id=sender_id,
                    message=fallback_response,
                    role=MessageRole.AI
                )
                
                logger.info(f"📤 Sending error fallback response to {sender_id}")
                try:
                    send_result = send_messenger_message(sender_id, fallback_response)
                    logger.info(f"📤 Error fallback send result: {send_result}")
                    if send_result.get("status") == "failed" or send_result.get("error"):
                        logger.error(f"❌ Failed to send error fallback message: {send_result}")
                except Exception as send_error:
                    logger.error(f"❌ Exception sending error fallback response: {str(send_error)}", exc_info=True)
        else:
            # AI not enabled - do NOT send any response to Facebook
            logger.info(f"AI not enabled for user {user.username_id}, skipping automatic response")
            # Message is already saved to database, but no reply will be sent
            # User can manually respond via the frontend if needed
        
        # Broadcast conversation update via WebSocket to all connected users
        try:
            # Get user info for the conversation
            user = get_user_by_username_id(session, sender_id)
            if user:
                # Broadcast to all connected users that a new message arrived
                await manager.broadcast({
                    "type": "conversation_update",
                    "platform": "facebook",
                    "conversation_id": sender_id,  # Use user_id as conversation_id
                    "user_id": sender_id,
                    "title": user.username or sender_id,
                    "last_message": message_text[:100] if message_text else "",
                    "updated_at": int(datetime.utcnow().timestamp() * 1000),
                })
                logger.info(f"📡 WebSocket: Broadcasted conversation update for user {sender_id}")
        except Exception as ws_error:
            logger.error(f"❌ WebSocket broadcast error: {str(ws_error)}", exc_info=True)
            # Don't fail the webhook if WebSocket fails
        
        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Error handling Facebook webhook: {str(e)}", exc_info=True)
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

@router.patch("/users/{username_id}/ai")
async def set_ai_enabled(
    username_id: str,
    enabled: bool = Body(..., embed=True, description="Set to true to enable AI responses"),
    session: Session = Depends(get_session)
):
    """Enable or disable AI replies for a Facebook user"""
    user = get_user_by_username_id(session, username_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.ai_enabled = enabled
    user.updated_at = datetime.utcnow()  # Update timestamp when ai_enabled changes
    session.add(user)
    session.commit()
    session.refresh(user)
    
    return {
        "username_id": username_id,
        "ai_enabled": user.ai_enabled
    }

@router.post("/send-message")
async def send_message(
    recipient_id: str,
    message: str,
    session: Session = Depends(get_session)
):
    """Send a message via Messenger"""
    try:
        response = send_messenger_message(recipient_id, message)
        
        # Store sent message in database
        user = get_user_by_username_id(session, recipient_id)
        if user:
            save_message_to_table(
                session=session,
                user_id=recipient_id,
                message=message,
                role=MessageRole.ADMIN
            )
        
        return {"status": "success", "response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversations")
async def list_conversations(
    session: Session = Depends(get_session)
):
    """
    List all Facebook conversations with user info
    Returns conversations in format suitable for frontend inbox
    """
    try:
        # Get all users that have messages
        user_ids = get_all_users_with_messages(session)
        
        conversations = []
        for user_id in user_ids:
            # Get user info
            user = get_user_by_username_id(session, user_id)
            if not user:
                continue
            
            # Get last message for this user
            messages = get_messages_by_user_id(session, user_id)
            last_message = messages[0].message if messages else ""
            
            # Get last message timestamp
            last_message_time = messages[0].created_at if messages else datetime.utcnow()
            
            conversations.append({
                "id": user_id,  # Use user_id as conversation ID
                "platform": "facebook",
                "title": user.username or user_id,
                "userId": user_id,
                "lastMessage": last_message,
                "updatedAt": int(last_message_time.timestamp() * 1000),  # Convert to milliseconds
                "unreadCount": 0,  # TODO: Implement unread count logic
                "aiEnabled": user.ai_enabled,
            })
        
        # Sort by updatedAt (newest first)
        conversations.sort(key=lambda x: x["updatedAt"], reverse=True)
        
        return {"conversations": conversations}
    except Exception as e:
        logger.error(f"Error listing conversations: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversations/{user_id}/messages")
async def get_conversation_messages(
    user_id: str,
    session: Session = Depends(get_session)
):
    """
    Get messages for a specific user/conversation
    """
    try:
        # Verify user exists
        user = get_user_by_username_id(session, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get messages from facebook_messages table
        messages_data = get_messages_by_user_id(session, user_id)
        
        # Reverse to get chronological order (oldest first)
        messages_data = list(reversed(messages_data))
        
        # Transform to frontend format
        messages = []
        for msg in messages_data:
            # Map role: MessageRole enum to string
            role_str = "user" if msg.role == MessageRole.USER else ("assistant" if msg.role == MessageRole.AI else "admin")
            
            messages.append({
                "id": msg.id,
                "conversationId": user_id,
                "role": role_str,
                "text": msg.message,
                "createdAt": int(msg.created_at.timestamp() * 1000),
            })
        
        return {"messages": messages}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conversations/{user_id}/messages")
async def send_conversation_message(
    user_id: str,
    message: str = Body(..., embed=True),
    session: Session = Depends(get_session)
):
    """
    Send a message to a user conversation
    """
    try:
        # Verify user exists
        user = get_user_by_username_id(session, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Send via Messenger API
        send_result = send_messenger_message(user_id, message)
        
        # Save to facebook_messages table
        save_message_to_table(
            session=session,
            user_id=user_id,
            message=message,
            role=MessageRole.ADMIN  # Admin sends via frontend
        )
        
        # Broadcast message update via WebSocket
        try:
            await manager.broadcast({
                "type": "new_message",
                "platform": "facebook",
                "conversation_id": user_id,
                "message": {
                    "role": "assistant",
                    "text": message,
                    "createdAt": int(datetime.utcnow().timestamp() * 1000),
                }
            })
            logger.info(f"📡 WebSocket: Broadcasted new message for user {user_id}")
        except Exception as ws_error:
            logger.error(f"❌ WebSocket broadcast error: {str(ws_error)}", exc_info=True)
        
        return {"status": "success", "response": send_result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/token-info")
async def check_token_info():
    """
    Check Facebook Page Access Token status and expiration
    Useful for debugging why messages aren't being sent
    """
    from app.services.facebook_service import MESSENGER_PAGE_ACCESS_TOKEN, MESSENGER_API_BASE_URL
    
    if not MESSENGER_PAGE_ACCESS_TOKEN:
        return {
            "status": "error",
            "message": "MESSENGER_PAGE_ACCESS_TOKEN is not configured",
            "token_configured": False
        }
    
    if not MESSENGER_API_BASE_URL:
        return {
            "status": "error",
            "message": "MESSENGER_API_BASE_URL is not configured",
            "token_configured": False
        }
    
    # Get token info
    token_info = get_token_info()
    
    if token_info:
        return {
            "status": "success",
            "token_configured": True,
            "token_info": token_info,
            "api_base_url": MESSENGER_API_BASE_URL
        }
    else:
        return {
            "status": "error",
            "message": "Could not retrieve token info. Token might be invalid or expired.",
            "token_configured": True,
            "api_base_url": MESSENGER_API_BASE_URL
        }

