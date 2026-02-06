from outils import load_json
from fastapi import HTTPException


class VerbService:
    def __init__(self, path= "amavuga.json"):
        self.path = path
        self.verbes = load_json(path)
        
    def reload(self):
        self.verbes = load_json(self.path)
        
    def all_verbs(self):
        return list(self.verbes.keys())
    
    def get_verb(self, infinitif: str):
        if infinitif not in self.verbes:
            raise HTTPException(404, f" Désolé, le verbe '{infinitif}' n'est pas dans le liste des verbes que nous avons.")
        return self.verbes[infinitif]
    
    def search(self, query: str):
        result = []
        for verb, data in self.verbes.items():
            if query in verb or query in data["racine"]:
                result.append(verb)
        return result
    
    def get_tenses(self):
        tenses = set()
        for verb_data in self.verbes.values():
            for tense in verb_data.get ("conjugaison", {}).keys():
                tenses.add(tense)
        return list(tenses)