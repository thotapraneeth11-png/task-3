import json
nb_path = r"C:/Users/BHANU SANJAY/.gemini/antigravity/brain/78032ea7-2c74-44eb-a363-6bd826d45754/.user_uploaded/media_1797313642921_cc87ab03.ipynb"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

print("=== CELL 6 OUTPUT (COLUMNS) ===")
for out in nb["cells"][6].get("outputs", []):
    if "text" in out:
        print("".join(out["text"]))

print("\n=== NOTEBOOK QUERY OUTPUTS SUMMARY ===")
for idx in range(8, len(nb["cells"])):
    c = nb["cells"][idx]
    src_first = "".join(c["source"]).splitlines()[0] if c["source"] else ""
    outs = c.get("outputs", [])
    print(f"\n--- CELL {idx}: {src_first} (outputs: {len(outs)}) ---")
    for o in outs:
        if "text" in o:
            print("TEXT:", "".join(o["text"])[:400])
        elif "data" in o and "text/plain" in o["data"]:
            print("DATA:", "".join(o["data"]["text/plain"])[:500])
