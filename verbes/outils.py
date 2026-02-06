import json 

def load_json(path="amavuga.json"):
    with open(path, "r", encoding="utf-8") as f:
              return json.load(f)