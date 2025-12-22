PUBLIC_PATHS = [
    "/",  # Root endpoint
    "/api/users/login",
    "/api/users/",
    "/api/users/me",  # Allow /me endpoint for all authenticated users
    "/docs",
    "/api/openapi.json",
    # Webhook endpoints (no authentication required)
    "/webhook",  # Direct webhook endpoint (Facebook calls this)
    "/api/webhook",  # Alternative path
    "/api/facebook/webhook",
    "/api/whatsapp/webhook",
    "/api/instagram/webhook",
    # Facebook user management (AI toggle/check) - temporarily public
    "/api/facebook/users",
    # Config check endpoints (for debugging)
    "/api/facebook/token-info",
    "/api/instagram/config-check",
    # WebSocket endpoint (auth handled in WebSocket handler)
    "/ws"
]