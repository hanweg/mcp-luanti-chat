#!/usr/bin/env python3
import asyncio
import json
import sys
from aiohttp import web
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types
from datetime import datetime
from typing import Optional, Dict, Any, List
from .worldedit_docs import get_worldedit_help, get_building_example, get_all_examples

# Helper for debug logging (to stderr)
def debug_log(msg):
    print(f"[MCP Chat] {msg}", file=sys.stderr)

class MinetestChatServer:
    def __init__(self, host="localhost", port=8081):
        self.app = web.Application()
        self.app.router.add_get('/poll', self.handle_poll)
        self.app.router.add_post('/response', self.handle_response)
        self.host = host
        self.port = port
        self.pending_request = None
        self.response_event = asyncio.Event()
        self.last_response = None
        self.chat_messages = []  # Store incoming chat messages
        self.server_status = "disconnected"
        
    async def start(self):
        self.runner = web.AppRunner(self.app)
        await self.runner.setup()
        self.site = web.TCPSite(self.runner, self.host, self.port)
        await self.site.start()
        debug_log(f"HTTP server started at http://{self.host}:{self.port}")
        
    async def stop(self):
        await self.runner.cleanup()
            
    async def handle_poll(self, request):
        if self.pending_request:
            # Return pending request and clear it
            req = self.pending_request
            self.pending_request = None
            return web.json_response(req)
        return web.Response(status=204)  # No Content
        
    async def handle_response(self, request):
        try:
            data = await request.json()
            debug_log(f"Received response: {data}")
            
            # Handle different response types
            if data.get('type') == 'chat_message':
                # Store incoming chat message
                self.chat_messages.append({
                    'author': data.get('author'),
                    'message': data.get('message'),
                    'timestamp': data.get('timestamp', datetime.now().isoformat())
                })
                # Keep only last 100 messages
                if len(self.chat_messages) > 100:
                    self.chat_messages = self.chat_messages[-100:]
                    
            elif data.get('type') == 'server_status':
                self.server_status = data.get('status', 'unknown')
                debug_log(f"Server status: {self.server_status}")
                
            else:
                # Regular command response
                self.last_response = data
                self.response_event.set()
                
            return web.Response()
        except Exception as e:
            debug_log(f"Error handling response: {e}")
            return web.Response(status=400)
            
    async def send_request(self, request_data: Dict[str, Any], wait_response: bool = True) -> Optional[Dict[str, Any]]:
        """Send a request to Minetest and optionally wait for response"""
        # Reset state
        self.response_event.clear()
        self.last_response = None
        
        # Add request ID for tracking
        if 'request_id' not in request_data:
            request_data['request_id'] = f"req_{datetime.now().timestamp()}"
        
        # Set pending request
        self.pending_request = request_data
        
        if not wait_response:
            return None
            
        try:
            # Wait for response with timeout
            await asyncio.wait_for(self.response_event.wait(), timeout=5.0)
            
            if not self.last_response:
                raise Exception("No response received from Minetest")
                
            return self.last_response
            
        except asyncio.TimeoutError:
            raise Exception("Request to Minetest timed out")

class MCPChatServer:
    def __init__(self):
        # Initialize MCP server
        self.server = Server("minetest-chat")
        self.chat_server = MinetestChatServer()
        
        # Register tool handlers
        self.setup_tools()

    async def setup(self):
        await self.chat_server.start()

    async def cleanup(self):
        await self.chat_server.stop()

    def setup_tools(self):
        @self.server.list_tools()
        async def handle_list_tools() -> list[types.Tool]:
            return [
                types.Tool(
                    name="send-chat",
                    description="Send a chat message to all players in Minetest. Commands starting with / will be executed (e.g., '//pos1' for WorldEdit)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "message": {
                                "type": "string",
                                "description": "The chat message to send, or a command starting with / (e.g., '//set stone')"
                            },
                            "author": {
                                "type": "string",
                                "description": "Author name (default: Claude)",
                                "default": "Claude"
                            }
                        },
                        "required": ["message"]
                    }
                ),
                types.Tool(
                    name="execute-command",
                    description="Execute a Minetest server command. For WorldEdit use double slash commands like /pos1, /set, etc.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "Command name without the first / (e.g., 'status' or '/pos1' for WorldEdit)"
                            },
                            "params": {
                                "type": "string",
                                "description": "Command parameters (e.g., 'stone' for //set stone)",
                                "default": ""
                            }
                        },
                        "required": ["command"]
                    }
                ),
                types.Tool(
                    name="get-players",
                    description="Get list of connected players",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                types.Tool(
                    name="get-chat-history",
                    description="Get recent chat messages",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Number of messages to retrieve (default: 20)",
                                "default": 20,
                                "minimum": 1,
                                "maximum": 50
                            }
                        }
                    }
                ),
                types.Tool(
                    name="get-server-status",
                    description="Get current server connection status",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                types.Tool(
                    name="get-worldedit-help",
                    description="Get WorldEdit command documentation and building instructions",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "topic": {
                                "type": "string",
                                "description": "Specific topic: 'general', 'examples', or building type like 'castle', 'house', 'bridge'",
                                "default": "general"
                            }
                        }
                    }
                ),
                types.Tool(
                    name="get-worldedit-status",
                    description="Get current WorldEdit selection status (positions and region info)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "player": {
                                "type": "string",
                                "description": "Player name to check WorldEdit status for",
                                "default": "Claude"
                            }
                        }
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> list[types.TextContent]:
            try:
                if name == "send-chat":
                    message = arguments.get('message')
                    author = arguments.get('author', 'Claude')
                    
                    request = {
                        'type': 'send_chat',
                        'message': message,
                        'author': author
                    }
                    
                    response = await self.chat_server.send_request(request)
                    
                    if response and response.get('success'):
                        # Check if this was a command execution
                        if message.startswith('/'):
                            result = response.get('result', 'Command executed')
                            return [types.TextContent(
                                type="text",
                                text=f"Executed command: {message}\nResult: {result}"
                            )]
                        else:
                            return [types.TextContent(
                                type="text",
                                text=f"Sent chat message as {author}: {message}"
                            )]
                    else:
                        error = response.get('error', 'Unknown error') if response else 'No response'
                        return [types.TextContent(
                            type="text",
                            text=f"Failed to send message: {error}"
                        )]

                elif name == "execute-command":
                    command = arguments.get('command')
                    params = arguments.get('params', '')
                    
                    request = {
                        'type': 'execute_command',
                        'command': command,
                        'params': params,
                        'executor': 'Claude'
                    }
                    
                    response = await self.chat_server.send_request(request)
                    
                    if response and response.get('success'):
                        result = response.get('result', 'Command executed')
                        return [types.TextContent(
                            type="text",
                            text=f"Command /{command} {params}: {result}"
                        )]
                    else:
                        error = response.get('error', 'Unknown error') if response else 'No response'
                        return [types.TextContent(
                            type="text",
                            text=f"Command failed: {error}"
                        )]

                elif name == "get-players":
                    request = {'type': 'get_players'}
                    response = await self.chat_server.send_request(request)
                    
                    if response and response.get('success'):
                        players = response.get('players', [])
                        if players:
                            player_list = []
                            for p in players:
                                pos = p.get('pos', {})
                                player_list.append(f"- {p['name']} at ({pos.get('x', 0):.1f}, {pos.get('y', 0):.1f}, {pos.get('z', 0):.1f})")
                            return [types.TextContent(
                                type="text",
                                text=f"Connected players ({len(players)}):\n" + "\n".join(player_list)
                            )]
                        else:
                            return [types.TextContent(
                                type="text",
                                text="No players currently connected"
                            )]
                    else:
                        return [types.TextContent(
                            type="text",
                            text="Failed to get player list"
                        )]

                elif name == "get-chat-history":
                    limit = arguments.get('limit', 20)
                    request = {
                        'type': 'get_chat_history',
                        'limit': limit
                    }
                    
                    response = await self.chat_server.send_request(request)
                    
                    if response and response.get('success'):
                        history = response.get('history', [])
                        if history:
                            messages = []
                            for msg in history:
                                timestamp = datetime.fromtimestamp(msg.get('timestamp', 0)).strftime('%H:%M:%S')
                                msg_type = msg.get('type', 'chat')
                                author = msg.get('author', 'Unknown')
                                content = msg.get('message', '')
                                messages.append(f"[{timestamp}] <{author}> {content}")
                            
                            return [types.TextContent(
                                type="text",
                                text=f"Chat history (last {len(history)} messages):\n" + "\n".join(messages)
                            )]
                        else:
                            return [types.TextContent(
                                type="text",
                                text="No chat history available"
                            )]
                    else:
                        return [types.TextContent(
                            type="text",
                            text="Failed to get chat history"
                        )]

                elif name == "get-server-status":
                    status = self.chat_server.server_status
                    recent_messages = len(self.chat_server.chat_messages)
                    
                    return [types.TextContent(
                        type="text",
                        text=f"Server status: {status}\nRecent messages in buffer: {recent_messages}"
                    )]

                elif name == "get-worldedit-help":
                    topic = arguments.get('topic', 'general').lower()
                    
                    if topic == 'general':
                        help_text = get_worldedit_help()
                    elif topic == 'examples':
                        help_text = get_all_examples()
                    else:
                        # Try to get specific building example
                        help_text = get_building_example(topic)
                    
                    return [types.TextContent(
                        type="text",
                        text=help_text
                    )]

                elif name == "get-worldedit-status":
                    player = arguments.get('player', 'Claude')
                    
                    request = {
                        'type': 'get_worldedit_status',
                        'player': player
                    }
                    
                    response = await self.chat_server.send_request(request)
                    
                    if response and response.get('success'):
                        pos1 = response.get('pos1')
                        pos2 = response.get('pos2')
                        volume = response.get('volume', 0)
                        
                        status_text = f"WorldEdit status for {player}:\n"
                        
                        if pos1:
                            status_text += f"Position 1: ({pos1['x']:.1f}, {pos1['y']:.1f}, {pos1['z']:.1f})\n"
                        else:
                            status_text += "Position 1: Not set\n"
                            
                        if pos2:
                            status_text += f"Position 2: ({pos2['x']:.1f}, {pos2['y']:.1f}, {pos2['z']:.1f})\n"
                        else:
                            status_text += "Position 2: Not set\n"
                            
                        if pos1 and pos2:
                            status_text += f"Region volume: {volume} nodes\n"
                            # Calculate dimensions
                            width = abs(pos2['x'] - pos1['x']) + 1
                            height = abs(pos2['y'] - pos1['y']) + 1
                            length = abs(pos2['z'] - pos1['z']) + 1
                            status_text += f"Dimensions: {width:.0f} x {height:.0f} x {length:.0f}"
                        
                        return [types.TextContent(
                            type="text",
                            text=status_text
                        )]
                    else:
                        return [types.TextContent(
                            type="text",
                            text="Failed to get WorldEdit status. Make sure WorldEdit is installed."
                        )]

                else:
                    return [types.TextContent(
                        type="text",
                        text=f"Unknown tool: {name}"
                    )]

            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]

    async def run(self):
        await self.setup()
        try:
            # Run the server using stdin/stdout streams
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
        finally:
            await self.cleanup()

async def async_main():
    server = MCPChatServer()
    await server.run()

def main():
    """Entry point for the mcp-chat-minetest command"""
    asyncio.run(async_main())

if __name__ == "__main__":
    main()