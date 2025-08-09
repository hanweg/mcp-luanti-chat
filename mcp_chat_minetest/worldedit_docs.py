"""WorldEdit documentation and examples for MCP integration"""

WORLDEDIT_HELP = """
# WorldEdit Commands for Building

WorldEdit is a powerful in-game world editing tool. Here are the key commands:

## Basic Workflow
1. Set position 1: //pos1 or //1
2. Set position 2: //pos2 or //2  
3. Execute operation on the selected region

## Region Selection
- //pos1 - Set position 1 at your location
- //pos2 - Set position 2 at your location
- //fixedpos set1 X Y Z - Set position 1 to specific coordinates
- //fixedpos set2 X Y Z - Set position 2 to specific coordinates
- //reset - Clear the selection

## Basic Operations
- //set <node> - Fill region with a node (e.g., //set stone)
- //replace <search> <replace> - Replace nodes (e.g., //replace air stone)
- //replaceinverse <search> <replace> - Replace everything except search node
- //mix <node1> <node2> ... - Fill with random mix of nodes

## Shapes (Position-based)
- //sphere <radius> <node> - Solid sphere at pos1
- //hollowsphere <radius> <node> - Hollow sphere at pos1
- //cylinder x/y/z <length> <radius> <node> - Cylinder along axis
- //pyramid x/y/z <height> <node> - Pyramid along axis
- //cube <width> <height> <length> <node> - Cube at pos1

## Transformations
- //copy x/y/z <amount> - Copy region along axis
- //move x/y/z <amount> - Move region along axis
- //stack x/y/z <count> - Stack region multiple times
- //rotate x/y/z <angle> - Rotate by 90° increments
- //flip x/y/z - Mirror along axis

## Building Examples

### Castle Wall (10x8x3 at coordinates 100,10,100)
```
//fixedpos set1 100 10 100
//fixedpos set2 110 18 103
//set stone_block
```

### Castle Tower (radius 5, height 15 at 120,10,100)
```
//fixedpos set1 120 10 100
//cylinder y 15 5 stone_block
//fixedpos set1 120 25 100
//cylinder y 3 6 stone_block
```

### Castle Gate (archway)
```
//fixedpos set1 105 10 97
//fixedpos set2 107 15 103
//set stone_block
//fixedpos set1 106 10 97
//fixedpos set2 106 13 103
//set air
```

## Common Building Materials
- stone, stone_block, stone_brick
- cobble, mossycobble
- wood, tree
- glass, obsidian_glass
- dirt, dirt_with_grass
- sand, sandstone, sandstone_block
- brick, clay

## Tips
- Use //mark to show visual markers at positions
- Use //unmark to hide markers
- Always check your selection with //volume before big operations
- For building at specific coordinates, use //fixedpos commands
"""

WORLDEDIT_EXAMPLES = {
    "castle": """
To build a castle at coordinates X,Y,Z:

1. Foundation (40x40x2):
   //fixedpos set1 X Y Z
   //fixedpos set2 {X+40} {Y+2} {Z+40}
   //set stone_block

2. Walls (40x40x10, 3 blocks thick):
   # North wall
   //fixedpos set1 X {Y+2} Z
   //fixedpos set2 {X+40} {Y+12} {Z+3}
   //set stone_brick
   
   # Repeat for other walls...

3. Corner towers (radius 5, height 15):
   //fixedpos set1 X {Y+2} Z
   //cylinder y 15 5 stone_block
   
   # Repeat at other corners...

4. Gate entrance:
   //fixedpos set1 {X+18} {Y+2} Z
   //fixedpos set2 {X+22} {Y+8} {Z+3}
   //set air
""",
    
    "house": """
To build a simple house:

1. Floor (10x10x1):
   //fixedpos set1 X Y Z
   //fixedpos set2 {X+10} Y {Z+10}
   //set wood

2. Walls (10x10x5):
   # Create outer walls
   //fixedpos set1 X {Y+1} Z
   //fixedpos set2 {X+10} {Y+5} {Z+10}
   //set cobble
   
   # Hollow out inside
   //fixedpos set1 {X+1} {Y+1} {Z+1}
   //fixedpos set2 {X+9} {Y+4} {Z+9}
   //set air

3. Roof:
   //fixedpos set1 {X-1} {Y+5} {Z-1}
   //pyramid y 6 wood
""",

    "bridge": """
To build a bridge:

1. Main span (length 20, width 5):
   //fixedpos set1 X Y Z
   //fixedpos set2 {X+20} Y {Z+5}
   //set stone

2. Support pillars:
   //fixedpos set1 X {Y-10} Z
   //cylinder y 10 2 stone_block
   
   //fixedpos set1 {X+20} {Y-10} Z
   //cylinder y 10 2 stone_block

3. Railings:
   //fixedpos set1 X {Y+1} Z
   //fixedpos set2 {X+20} {Y+2} Z
   //set fence_wood
"""
}

def get_worldedit_help():
    """Get the main WorldEdit help documentation"""
    return WORLDEDIT_HELP

def get_building_example(structure_type: str) -> str:
    """Get a specific building example"""
    return WORLDEDIT_EXAMPLES.get(structure_type.lower(), 
        f"No example found for '{structure_type}'. Available examples: " + 
        ", ".join(WORLDEDIT_EXAMPLES.keys()))

def get_all_examples() -> str:
    """Get all building examples"""
    result = "# WorldEdit Building Examples\n\n"
    for name, example in WORLDEDIT_EXAMPLES.items():
        result += f"## {name.title()}\n{example}\n\n"
    return result