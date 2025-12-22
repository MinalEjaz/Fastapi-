"""
WebSocket Connection Manager
Handles multiple concurrent WebSocket connections for real-time updates
"""

from typing import Dict, Set, List
from fastapi import WebSocket
import json
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for multiple users
    
    Architecture:
    - Each user can have multiple connections (multiple tabs/devices)
    - Connections are grouped by user_id
    - Can send messages to specific users or broadcast to all
    """
    
    def __init__(self):
        # Store active connections
        # Format: {user_id: Set[WebSocket]}
        # Example: {"user123": {ws1, ws2}, "user456": {ws3}}
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        
        # Store connection metadata (optional, for debugging)
        # Format: {WebSocket: {"user_id": str, "connected_at": datetime}}
        self.connection_metadata: Dict[WebSocket, dict] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """
        Accept a new WebSocket connection and associate it with a user
        
        Args:
            websocket: The WebSocket connection
            user_id: The authenticated user's ID
        """
        await websocket.accept()
        
        # Add connection to user's set
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        self.connection_metadata[websocket] = {
            "user_id": user_id,
            "connected_at": None  # Can add timestamp if needed
        }
        
        logger.info(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
        logger.info(f"Total users connected: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        """
        Remove a WebSocket connection when user disconnects
        
        Args:
            websocket: The WebSocket connection to remove
            user_id: The user's ID
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Remove user's connection set if empty
            if len(self.active_connections[user_id]) == 0:
                del self.active_connections[user_id]
        
        # Remove metadata
        self.connection_metadata.pop(websocket, None)
        
        logger.info(f"User {user_id} disconnected. Remaining connections: {len(self.active_connections.get(user_id, set()))}")
        logger.info(f"Total users connected: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, user_id: str):
        """
        Send a message to a specific user (all their connections)
        
        Use case: When a new message arrives for a conversation that user is viewing
        
        Args:
            message: The message data to send
            user_id: Target user's ID
        """
        if user_id not in self.active_connections:
            logger.debug(f"User {user_id} not connected, skipping message")
            return
        
        disconnected = set()
        message_json = json.dumps(message)
        
        # Send to all connections of this user (multiple tabs/devices)
        for connection in self.active_connections[user_id]:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.error(f"Error sending to user {user_id}: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected connections
        for conn in disconnected:
            self.disconnect(conn, user_id)
    
    async def broadcast(self, message: dict):
        """
        Send a message to ALL connected users
        
        Use case: System-wide notifications, admin announcements
        
        Args:
            message: The message data to broadcast
        """
        message_json = json.dumps(message)
        disconnected = []
        
        for user_id, connections in self.active_connections.items():
            for connection in connections:
                try:
                    await connection.send_text(message_json)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id}: {e}")
                    disconnected.append((connection, user_id))
        
        # Clean up disconnected connections
        for conn, user_id in disconnected:
            self.disconnect(conn, user_id)
    
    async def send_to_conversation_viewers(self, message: dict, conversation_id: str, viewing_users: Set[str]):
        """
        Send update to users who are currently viewing a specific conversation
        
        Use case: When a new message arrives in a conversation,
                  only notify users who have that conversation open
        
        Args:
            message: The message data
            conversation_id: The conversation ID
            viewing_users: Set of user_ids who are viewing this conversation
        """
        for user_id in viewing_users:
            if user_id in self.active_connections:
                await self.send_personal_message(message, user_id)
    
    def get_connected_users(self) -> List[str]:
        """Get list of all currently connected user IDs"""
        return list(self.active_connections.keys())
    
    def get_connection_count(self) -> int:
        """Get total number of active connections"""
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_user_connection_count(self, user_id: str) -> int:
        """Get number of connections for a specific user"""
        return len(self.active_connections.get(user_id, set()))


# Global instance - shared across all requests
manager = ConnectionManager()
