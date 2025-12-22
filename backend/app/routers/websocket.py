"""
WebSocket endpoints for real-time updates
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.services.websocket_manager import manager
from app.middleware.authentication import get_current_user
from database.models import User
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    
    How it works:
    1. Client connects to /ws
    2. Client sends authentication token
    3. Server validates token and identifies user
    4. Connection is added to manager
    5. Server can send updates to this user
    6. When user disconnects, connection is removed
    
    Message format from client:
    {
        "type": "auth",
        "token": "jwt_token_here"
    }
    
    Message format to client:
    {
        "type": "new_message" | "conversation_update" | "ai_toggle",
        "data": {...}
    }
    """
    user_id = None
    
    try:
        await websocket.accept()
        
        # Wait for authentication message from client
        auth_message = await websocket.receive_text()
        import json
        try:
            auth_data = json.loads(auth_message)
            if auth_data.get("type") == "auth":
                token = auth_data.get("token")
                
                # Validate token and get user (simplified - you'd use your JWT logic)
                # For now, we'll use a simple approach
                # In production, extract user_id from JWT token
                from app.services.auth import get_user_from_token
                user = get_user_from_token(token)
                
                if user:
                    user_id = str(user.id)
                    # Add connection to manager
                    await manager.connect(websocket, user_id)
                    await websocket.send_json({
                        "type": "connected",
                        "message": "WebSocket connected successfully"
                    })
                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Authentication failed"
                    })
                    await websocket.close()
                    return
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": "Authentication required"
                })
                await websocket.close()
                return
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            await websocket.send_json({
                "type": "error",
                "message": "Invalid authentication format"
            })
            await websocket.close()
            return
        
        # Keep connection alive and listen for messages
        while True:
            # Client can send ping messages to keep connection alive
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except:
                pass  # Ignore invalid messages
        
    except WebSocketDisconnect:
        if user_id:
            manager.disconnect(websocket, user_id)
        logger.info(f"Client disconnected: {user_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        if user_id:
            manager.disconnect(websocket, user_id)


# Helper function to get user from token using existing auth system
def get_user_from_token(token: str) -> User:
    """
    Extract user from JWT token using existing auth system
    """
    import jwt
    import os
    from dotenv import load_dotenv
    from database.models.connections import engine
    from database.models import User
    from sqlmodel import Session, select
    
    load_dotenv()
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("id")
        
        if not user_id:
            return None
        
        with Session(engine) as session:
            statement = select(User).where(User.id == user_id)
            return session.exec(statement).first()
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        return None
