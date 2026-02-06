from fastapi import FastAPI, HTTPException, Query
from typing import List, Optional, Dict, Any
#from typing_extensions import TypeAliasType
from pydantic import BaseModel, Field
import json
from pathlib import Path
#from pyparsing import C
from rapidfuzz import process, fuzz
#from regex import F
from fastapi.middleware.cors import CORSMiddleware

# ------------------------ CONFIG ------------------------
DATA_FILE = Path("kazinduzi_fastapi_JSON_v1.json")  # fichier JSON qui sert de "base de données"

# ------------------------ SCHÉMAS Pydantic ------------------------
class Word(BaseModel):
    ijambo: str
    insiguro: str
    uturorero: List[str]
    ivyitiranwa: Optional[List[str]] = []
    ubwoko_bw_ijambo: str = Field(..., alias="ubwoko bw'ijambo", description="Uburyo ijambo rikoreshwa mu mvugo.")
    imvugo: Optional[List[str]] = []
    imvugo_zikoreshwa: List[str] = Field(..., alias="imvugo zikoreshwa", description="Imvugo zikoreshwa mu buryo butandukanye.")
    score: Optional[float] = None  # score pour recherche floue
    class Config:
        populate_by_name = True

        # allow_population_by_field_name = True
        # arbitrary_types_allowed = True
        
# ------------------------ UTILITAIRES ------------------------
def load_data() -> List[Dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
        except json.JSONDecodeError:
            return []

def save_data(data: List[Dict[str, Any]]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ------------------------ INITIALISATION DE L'APP ------------------------
app = FastAPI(
    title="Dictionnaire Kirundi Complet",
    description="API pour le dictionnaire Kirundi complet.",
    version="1.0.0",
)

# CORS permissif pour le développement (à restreindre en production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],        

)

# ------------------------ ENDPOINTS ------------------------
@app.get("/", summary="Bienvenue")
def root():
    return {"message": "Bienvenue sur l'API du dictionnaire Kirundi. Utilisez /words ou /search."}

# --- Liste tous les mots ---
@app.get("/words", response_model=List[Word], summary="Liste des mots")
def list_words(limit: int = Query(100, ge=1, le=1000)):
    data = load_data()
    return data[:limit]

# --- Recherche floue sur 'ijambo' avec score ---
@app.get("/words/{mot}", response_model=Word, summary="Recherche floue par mot")
def get_word_fuzzy(mot: str, threshold: float = Query(80.0, ge=0, le=100)):
    data = load_data()
    mots = [entry["ijambo"] for entry in data]

    # normaliser le mot saisi en minuscules avant la recherche
    mot_norm = mot.strip().lower()
    mots_lower = [m.lower() for m in mots]

    match = process.extractOne(mot_norm, mots_lower, scorer=fuzz.ratio)

    if match is None:
        raise HTTPException(status_code=404, detail=f"Nta nsiguro ibonetse kw' ijambo '{mot}'.")

    mot_trouve_lower, score, idx = match
    if score < threshold:
        #raise HTTPException(status_code=404, detail=f"Nta nsiguro ibonetse kw' ijambo '{mot}' (score < {threshold}).")
        raise HTTPException(status_code=404, detail=f"Nta nsiguro ibonetse kw' ijambo '{mot}'.")

    entry = data[idx].copy()
    entry["score"] = float(score)
    return entry

# --- Recherche par texte dans insiguro ou uturorero ---
@app.get("/search", response_model=List[Word], summary="Recherche par texte")
def search_text(query: str, limit: int = Query(10, ge=1, le=100)):
    qnorm = query.strip().lower()
    data = load_data()
    results = []
    for entry in data:
        insiguro = entry.get("insiguro", "").lower()
        uturorero = " ".join(entry.get("uturorero", [])).lower()
        if qnorm in insiguro or qnorm in uturorero:
            results.append(entry)
        if len(results) >= limit:
            break
    return results

# --- Ajouter un mot ---
@app.post("/add", response_model=Word, summary="Ajouter un mot")
def add_word(entry: Word):
    data = load_data()
    for e in data:
        if e["ijambo"].lower() == entry.ijambo.lower():
            raise HTTPException(status_code=400, detail=f"Ijambo '{entry.ijambo}' ryamaze kuboneka (doublon).")
    data.append(entry.model_dump())
    save_data(data)
    return entry