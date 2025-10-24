"""
HTTP/SSE transport for MCP server
"""

import logging
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request
from starlette.responses import Response
from mcp.server.sse import SseServerTransport
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions
from .config import Settings
from .server import server as mcp_server

logger = logging.getLogger(__name__)
settings = Settings()


# Create the SSE transport with the message endpoint
sse_transport = SseServerTransport("/messages")


async def handle_sse(scope, receive, send):
    """Handle SSE connections for MCP."""
    logger.info("New SSE connection established")
    
    async with sse_transport.connect_sse(scope, receive, send) as streams:
        await mcp_server.run(
            streams[0],
            streams[1],
            InitializationOptions(
                server_name=settings.APP_NAME,
                server_version=settings.APP_VERSION,
                capabilities=mcp_server.get_capabilities(
                    notification_options=NotificationOptions(resources_changed=True),
                    experimental_capabilities={},
                ),
            ),
        )


async def sse_endpoint(request: Request) -> Response:
    """Starlette endpoint wrapper for SSE."""
    await handle_sse(request.scope, request.receive, request._send)
    return Response()


# Create Starlette application with SSE routes
app = Starlette(
    debug=True,
    routes=[
        Route("/sse", endpoint=sse_endpoint, methods=["GET"]),
        Mount("/messages", app=sse_transport.handle_post_message),
    ],
)


async def run_http_server():
    """Run the HTTP/SSE server using uvicorn."""
    import uvicorn
    
    logger.info(f"Starting MCP HTTP/SSE server on {settings.HOST}:{settings.PORT}")
    logger.info(f"SSE endpoint: http://{settings.HOST}:{settings.PORT}/sse")
    logger.info(f"Messages endpoint: http://{settings.HOST}:{settings.PORT}/messages")
    
    config = uvicorn.Config(
        app,
        host=settings.HOST,
        port=settings.PORT,
        log_level="info",
    )
    server_instance = uvicorn.Server(config)
    await server_instance.serve()





