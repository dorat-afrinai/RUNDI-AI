from fastapi import FastAPI, HTTPException, Query
import requests
import os
from dotenv import load_dotenv
from typing import Optional

# Chargement des variables d'environnement depuis le fichier .env
# C'est ici que nous stockons la clé API pour ne pas la mettre directement dans le code
load_dotenv()

app = FastAPI(
    title="Service NewsAPI Rundi AI",
    description="API Gateway pour accéder aux actualités via NewsAPI",
    version="1.0.0"
)

# Récupération de la clé API depuis les variables d'environnement
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# URL de base de NewsAPI
NEWS_API_BASE_URL = "https://newsapi.org/v2"

@app.get("/")
def read_root():
    """
    Route racine pour vérifier si l'API est en ligne.
    """
    return {"message": "Bienvenue sur l'API NewsAPI de Rundi AI. Allez sur /docs pour voir la documentation."}

@app.get("/top-headlines")
async def get_top_headlines(
    country: Optional[str] = Query(None, description="Le code pays (ex: 'us', 'fr'). Attention: tous les pays ne sont pas supportés (ex: 'bi' ne l'est pas)."),
    category: Optional[str] = Query(None, description="La catégorie (ex: 'business', 'technology')"),
    q: Optional[str] = Query(None, description="Mots-clés pour rechercher dans les titres")
):
    """
    Récupère les grands titres (top headlines). 
    Si aucun paramètre n'est fourni, 'us' est utilisé par défaut.
    """
    
    if not NEWS_API_KEY:
        raise HTTPException(status_code=500, detail="La clé API NewsAPI n'est pas configurée.")

    # On commence avec une base vide pour les paramètres (sauf la clé API)
    params = {"apiKey": NEWS_API_KEY}
    
    # On ajoute le pays seulement s'il est spécifié
    if country:
        params["country"] = country
    
    # On ajoute la catégorie si elle est spécifiée
    if category:
        params["category"] = category
        
    # On ajoute la recherche par mots-clés si elle est spécifiée
    if q:
        params["q"] = q

    # Si l'utilisateur n'a rien spécifié du tout, on met 'us' par défaut pour éviter une erreur
    if not country and not category and not q:
        params["country"] = "us"

    try:
        response = requests.get(f"{NEWS_API_BASE_URL}/top-headlines", params=params)
        data = response.json()

        # Si NewsAPI renvoie une erreur, on la renvoie aussi
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=data.get("message", "Erreur NewsAPI"))
            
        return data

    except requests.RequestException as e:
        # Gestion des erreurs de connexion
        raise HTTPException(status_code=500, detail=f"Erreur de connexion à NewsAPI: {str(e)}")

@app.get("/everything")
async def get_everything(
    q: Optional[str] = Query(None, description="Mots-clés ou phrases à rechercher"),
    language: str = Query("fr", description="Langue des articles (ex: 'fr', 'en')"),
    sort_by: str = Query("publishedAt", description="Ordre de tri: 'relevancy', 'popularity', 'publishedAt'")
):
    """
    Recherche dans tous les articles. 
    Si aucune recherche 'q' n'est fournie, une thématique aléatoire est choisie.
    default_topics = ["actualités", "monde", "technologie", "afrique", "culture", "sport", "économie"]
    """
    import random
    
    # Liste de thèmes par défaut pour animer le flux si l'utilisateur ne cherche rien
    default_topics = ["actualités", "monde", "technologie", "afrique", "culture", "sport", "économie","science","sante","politique","documentaire","conseil","construction"]
    
    if not NEWS_API_KEY:
        raise HTTPException(status_code=500, detail="La clé API NewsAPI n'est pas configurée.")

    # Si q n'est pas fourni, on prend un thème au hasard
    search_query = q if q else random.choice(default_topics)

    params = {
        "apiKey": NEWS_API_KEY,
        "q": search_query,
        "language": language,
        "sortBy": sort_by
    }

    try:
        response = requests.get(f"{NEWS_API_BASE_URL}/everything", params=params)
        data = response.json()

        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=data.get("message", "Erreur NewsAPI"))
            
        return data

    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Erreur de connexion à NewsAPI: {str(e)}")
