# WorldEdit Integration Test Examples

These examples demonstrate how an LLM can use the MCP tools to build structures with WorldEdit.

## Example 1: Build a Simple House

User: "Build a small house at coordinates 50, 10, 50"

Expected LLM workflow:
1. Use `get-worldedit-help` with topic "house" to get building instructions
2. Use `execute-command` to set positions:
   - Command: "/fixedpos", params: "set1 50 10 50"
   - Command: "/fixedpos", params: "set2 60 15 60"
3. Build the floor:
   - Command: "/set", params: "wood"
4. Build walls:
   - Command: "/fixedpos", params: "set1 50 11 50"
   - Command: "/fixedpos", params: "set2 60 15 60"
   - Command: "/set", params: "cobble"
5. Hollow out interior:
   - Command: "/fixedpos", params: "set1 51 11 51"
   - Command: "/fixedpos", params: "set2 59 14 59"
   - Command: "/set", params: "air"
6. Use `get-worldedit-status` to verify positions

## Example 2: Build a Castle Tower

User: "Create a castle tower at 100, 20, 100"

Expected LLM workflow:
1. Use `get-worldedit-help` with topic "castle"
2. Build the main tower:
   - Command: "/fixedpos", params: "set1 100 20 100"
   - Command: "/cylinder", params: "y 20 8 stone_block"
3. Add battlements:
   - Command: "/fixedpos", params: "set1 100 40 100"
   - Command: "/cylinder", params: "y 3 9 stone_block"
4. Create entrance:
   - Command: "/fixedpos", params: "set1 108 20 100"
   - Command: "/fixedpos", params: "set2 108 23 102"
   - Command: "/set", params: "air"

## Example 3: Build a Bridge

User: "Make a stone bridge from 0,10,0 to 30,10,0"

Expected LLM workflow:
1. Use `get-worldedit-help` with topic "bridge"
2. Create bridge deck:
   - Command: "/fixedpos", params: "set1 0 10 -2"
   - Command: "/fixedpos", params: "set2 30 10 2"
   - Command: "/set", params: "stone"
3. Add railings:
   - Command: "/fixedpos", params: "set1 0 11 -2"
   - Command: "/fixedpos", params: "set2 30 12 -2"
   - Command: "/set", params: "fence_wood"
   - Repeat for other side

## Testing the Integration

1. Start Minetest with both `mcp_chat` and `worldedit` mods enabled
2. Start the MCP server
3. Connect via Claude Desktop/Code
4. Try the example prompts above
5. Verify that:
   - WorldEdit help is accessible
   - Commands execute successfully
   - Position feedback is provided
   - Status checking works

## Troubleshooting

- If WorldEdit commands fail, check that:
  - WorldEdit mod is installed and enabled
  - The executor has worldedit privileges
  - Positions are set before region operations
  
- If position feedback is missing:
  - Check that the mod's WorldEdit detection is working
  - Verify that worldedit global table exists

## Advanced Examples

### Spiral Staircase
"Create a spiral staircase from 10,10,10 going up 10 blocks"

### Castle Wall with Towers
"Build a castle wall 50 blocks long with towers every 15 blocks at 0,10,0"

### Pyramid
"Make a sandstone pyramid 20 blocks high at 200,10,200"