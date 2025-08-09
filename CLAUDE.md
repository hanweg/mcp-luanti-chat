# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MCP Chat for Minetest/Luanti is a Model Context Protocol server that bridges AI assistants with Minetest game servers. It enables AI-powered building, chat interaction, and command execution through a virtual player system.

## Architecture

The project consists of two main components:

### 1. Minetest Mod (`mcp_chat/`)
- **Language**: Lua
- **Purpose**: Runs inside Minetest server, handles HTTP communication
- **Key Features**:
  - HTTP polling for commands from MCP server
  - Chat message interception and relay
  - Command execution with privilege checking
  - Virtual player "Claude" for WorldEdit operations
  - Position persistence using mod storage

### 2. MCP Server (`mcp_chat_minetest/`)
- **Language**: Python 3.10+
- **Purpose**: Provides MCP interface for Claude Desktop/Code
- **Key Features**:
  - Async HTTP server using aiohttp
  - MCP tool definitions for Minetest interaction
  - Request/response queue management
  - WorldEdit documentation provider

## Communication Flow

1. Claude Desktop sends tool request → MCP Server
2. MCP Server queues request → HTTP endpoint `/poll`
3. Minetest mod polls → Retrieves request
4. Minetest executes → Sends response to `/response`
5. MCP Server returns result → Claude Desktop

## Key Patterns

### Virtual Player System
The mod creates a virtual player "Claude" that:
- Has WorldEdit privileges via privilege override
- Maintains persistent positions across restarts
- Handles commands without requiring real players
- Falls back to direct API calls when player object is needed

### Command Execution
Commands can be executed two ways:
1. Via `send-chat` with "/" prefix (auto-converts to command)
2. Via `execute-command` tool directly

### Error Handling
- Player object errors trigger WorldEdit API fallback
- Commands return various formats (handled by type checking)
- Debug logging tracks execution flow

## Important Files

- `mcp_chat/init.lua` - Core mod logic, virtual player, command handling
- `mcp_chat_minetest/server.py` - MCP server, tool definitions
- `mcp_chat_minetest/worldedit_docs.py` - WorldEdit command reference
- `CLAUDE_DESKTOP_PROMPT.md` - System prompt for Claude Desktop sessions

## Development Guidelines

### When modifying the Lua mod:
- Test with both WorldEdit and WorldEditAdditions
- Ensure position persistence works
- Handle nil values gracefully
- Log important actions for debugging

### When modifying the Python server:
- Maintain async patterns with aiohttp
- Keep tool descriptions clear and accurate
- Handle timeout scenarios
- Preserve request IDs for tracking

## Testing Workflow

1. Start Minetest with mcp_chat and worldedit mods
2. Start MCP server (via Claude Desktop or manually)
3. Test basic commands: chat, player list, status
4. Test WorldEdit: position setting, region operations
5. Verify position persistence across restarts
6. Check debug.txt for error messages

## Common Issues and Solutions

### "player object nil" errors
- Already handled via fallback to direct API
- Use `//fixedpos` instead of `//pos1` without coords

### Command success reporting
- Commands may return different formats
- Type checking ensures proper success detection

### HTTP timeouts
- Default 5-second timeout for command responses
- Polling interval 0.2 seconds

## Dependencies

- **Minetest**: 5.0+
- **WorldEdit**: For building commands
- **Python**: 3.10+
- **aiohttp**: For HTTP server
- **mcp**: Model Context Protocol SDK

## Security Considerations

- Virtual player denied server privilege
- Commands require appropriate privileges
- HTTP server binds to localhost only
- All actions logged for audit