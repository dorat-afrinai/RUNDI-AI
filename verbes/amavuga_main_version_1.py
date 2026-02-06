from fastapi import FastAPI
from services import VerbService
from typing_extensions import TypeAliasType

app = FastAPI(
     title="Amavuga API - Verbes en kirundi version 1.0.0",
    description="Bienvenue sur Amavuga, l'API des verbes en kirundi.",
    version="1.0.0"

)

service = VerbService()


# 1. Home route
@app.get("/")
def home():
    return {"message": "Bienvenue sur l'API des verbes en kirundi", "status": "online", "all verbs" : len(service.verbes)}

# ✔️ 2. Get all verbs
@app.get("/verbs")
def get_all_verbs_unconjugated():
    return service.all_verbs()

# ✔️ 3. Get verb by infinitive
@app.get("/verbe/{infinitif}")
def get_verb_conjugated(infinitif: str):
    return service.get_verb(infinitif.lower())

# ✔️ 4. get one tense of a verb
@app.get("/verbe/{infinitif}/conjugaison/{temps}/{personne}")
def get_personne(infinitif: str, temps: str, personne: str):
    verb = service.get_verb(infinitif.lower())
    try:
        conjugaison_temps = verb["conjugaison"][temps.lower()]
    except KeyError:
        return {"error": f"Le temps '{temps}' n'existe pas pour le verbe '{infinitif}'."}
    
    try:
        forme = conjugaison_temps[personne.lower()]
    except KeyError:
        return {"error": f"La personne '{personne}' n'existe pas pour le temps '{temps}' du verbe '{infinitif}'."}
    
    return { "infinitif": infinitif, "temps": temps, "personne": personne, "forme": forme }


# ✔️ 5. Search verbs by query
@app.get("/search/")
def search_verbs(query: str):
    results = service.search(query.lower())
    return {"query": query, "results": results}

# ✔️ 6. Recharge le JSON sans redémarrer le serveur
@app.post("/reload/")
def reload_json_file():
    service.reload()
    return {"message": "Données rechargées avec succès.", "status":"reloaded", "verbes_totaux": len(service.verbes)}

# ✔️ 7. Get available tenses
@app.get("/tenses/")
def get_available_tenses():
    tense = service.get_tenses()
    return {"available tenses" : tense}