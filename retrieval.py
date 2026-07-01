import json

def load_catalog():
    with open('catalog.json', 'r') as f:
        data = json.load(f)
    
    catalog = []
    for item in data:
        # We try to keep it compact
        keys = item.get('keys', [])
        # 'keys' usually dictates test_type or category
        # Looking at traces, test_type is things like "K", "P", "S", "B", "C", "A"
        # We can try to derive test_type from keys, but the LLM can also do it.
        # Actually, let's just pass the keys and let the LLM map them to single letters if needed.
        catalog.append({
            "name": item.get("name", ""),
            "url": item.get("link", ""),
            "description": item.get("description", ""),
            "keys": keys,
            "duration": item.get("duration", ""),
            "languages": item.get("languages", [])
        })
    return catalog

def get_catalog_string():
    catalog = load_catalog()
    return json.dumps(catalog, separators=(',', ':'))
