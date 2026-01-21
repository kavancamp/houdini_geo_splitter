import hou

# Get selected node
selected_nodes = hou.selectedNodes()
if not selected_nodes:
    hou.ui.displayMessage("No node is selected.")
    return

selected_node = selected_nodes[0]
parent_node = selected_node.parent()

# Make sure geometry exists
try:
    geo = selected_node.geometry()
except hou.GeometryPermissionError:
    hou.ui.displayMessage("Selected node has no geometry.")
    return

# Ask for attribute name
button, attribute_name = hou.ui.readInput(
    "Provide the primitive attribute name to split the geometry:",
    buttons=("OK", "Cancel"),
    title="Split Geometry by Attribute"
)

# Cancel → clean exit
if button == 1:
    return

attribute_name = attribute_name.strip()
if not attribute_name:
    hou.ui.displayMessage("No attribute name provided.")
    return

# Validate attribute
attrib = geo.findPrimAttrib(attribute_name)
if not attrib:
    hou.ui.displayMessage(
        f"The attribute '{attribute_name}' does not exist on the geometry."
    )
    return


# Collect unique attribute values
unique_values = set()
for prim in geo.prims():
    unique_values.add(prim.attribValue(attribute_name))

if not unique_values:
    hou.ui.displayMessage("No valid attribute values found.")
    return


# Create nodes
merge_node = parent_node.createNode("merge", "MergeAll")
nodes_to_layout = [selected_node]

for index, value in enumerate(sorted(unique_values, key=str)):
    # Blast node
    blast_node = parent_node.createNode(
        "blast",
        f"{attribute_name}_{value}"
    )
    blast_node.setInput(0, selected_node)
    blast_node.parm("group").set(f"@{attribute_name}={value}")
    blast_node.parm("negate").set(True)

    # Null node
    null_node = parent_node.createNode(
        "null",
        f"{value}_OUT"
    )
    null_node.setInput(0, blast_node)

    # Merge
    merge_node.setInput(index, null_node)
    nodes_to_layout.extend([blast_node, null_node])


# Layout + flags
nodes_to_layout.append(merge_node)
parent_node.layoutChildren(items=nodes_to_layout)

merge_node.setDisplayFlag(True)
merge_node.setRenderFlag(True)