from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict


class ConjuagaisonTemps(BaseModel):
    jewe: str
    wewe: str
    we: str
    twebwe: str
    mwebwe: str
    bobo: str
    
    
class conjugaison(BaseModel):
    _root_: Dict[str, ConjuagaisonTemps]
    
    
class Verbe(BaseModel):
    infinitif: str
    racine: str
    categorie: str
    conjugaison: Dict[str, ConjuagaisonTemps]


