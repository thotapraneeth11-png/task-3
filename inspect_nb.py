import json
nb_path = r"C:/Users/BHANU SANJAY/.gemini/antigravity/brain/78032ea7-2c74-44eb-a363-6bd826d45754/.user_uploaded/media_1797313642921_cc87ab03.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

print("Total cells:", len(nb["cells"]))
for i, c in enumerate(nb["cells"]):
    ctype = c["cell_type"]
    src = "".join(c["source"])
    # Print concise summary of each cell
    first_lines = "\n".join(src.splitlines()[:8])
    print(f"\n=== CELL {i} ({ctype}, {len(src)} chars) ===")
    print(first_lines)
