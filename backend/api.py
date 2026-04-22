import xml.etree.ElementTree as ET
import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

try:
    from google import genai
except ImportError:
    genai = None

load_dotenv()
app = FastAPI(title="Recipe AI Backend")

# Allow requests from the React frontend (running on Vite's default ports)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RecommendationRequest(BaseModel):
    ingredients: List[str]

def load_xml_database(file_path='recipes.xml'):
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        tree = ET.parse(os.path.join(current_dir, file_path))
        root = tree.getroot()
    except Exception as e:
        print(f"Erreur lors du chargement XML : {e}")
        return []
        
    recipes = []
    for recette_elem in root.findall('recette'):
        recipe_id = recette_elem.get('id')
        category = recette_elem.get('categorie')
        
        name_elem = recette_elem.find('nom')
        name = name_elem.text if name_elem is not None else ''
        
        difficulty_elem = recette_elem.find('difficulte')
        difficulty = difficulty_elem.text if difficulty_elem is not None else ''
        
        time_elem = recette_elem.find('temps_preparation')
        prep_time = f"{time_elem.text} {time_elem.get('unite', '')}" if time_elem is not None else ''
        
        ingredients = []
        ingredients_elem = recette_elem.find('ingredients')
        if ingredients_elem is not None:
            for item in ingredients_elem.findall('ingredient'):
                ingredients.append({
                    'name': item.text.strip() if item.text else '',
                    'quantity': item.get('quantite', '')
                })
                
        inst_elem = recette_elem.find('instructions')
        instructions = inst_elem.text.strip() if inst_elem is not None else ''
        
        recipes.append({
            'id': recipe_id,
            'category': category,
            'name': name,
            'difficulty': difficulty,
            'prep_time': prep_time,
            'ingredients': ingredients,
            'instructions': instructions
        })
    return recipes

def get_potential_matches(user_ingredients, recipes_data):
    matches = []
    user_ings_set = set(ingredient.lower().strip() for ingredient in user_ingredients)
    
    for recipe in recipes_data:
        recipe_ings_set = set(item['name'].lower() for item in recipe['ingredients'])
        if user_ings_set.intersection(recipe_ings_set):
            matches.append(recipe)
            
    return matches

@app.post("/api/recommend")
async def recommend_recipe(request: RecommendationRequest):
    try:
        if genai is None:
            raise HTTPException(status_code=500, detail="Module 'google-genai' non installé. Run: pip install google-genai")

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="Variable GEMINI_API_KEY manquante. Utilisez: set GEMINI_API_KEY=votre_cle")

        all_recipes = load_xml_database('recipes.xml')
        if not all_recipes:
            raise HTTPException(status_code=500, detail="Impossible de charger recipes.xml dans le dossier backend.")
        
        matched_recipes = get_potential_matches(request.ingredients, all_recipes)
        
        if not matched_recipes:
            return {
                "bestMatch": "Aucune recette trouvée",
                "missingLink": "N/A",
                "chefsTip": "Veuillez essayer avec d'autres ingrédients !"
            }

        client = genai.Client(api_key=api_key)
        recipes_json = json.dumps(matched_recipes, indent=2, ensure_ascii=False)
        
        prompt = f"""
        Tu es un Chef Cuisinier Web IA. Voici la liste des ingrédients dont dispose l'utilisateur 
        et une liste JSON des recettes potentielles strictement tirées du catalogue.
        
        Ingrédients utilisateur : {', '.join(request.ingredients)}
        
        Recettes (JSON) :
        {recipes_json}
        
        Réponds UNIQUEMENT avec un JSON valide. N'inclus aucun markdown comme ```json. Le JSON doit avoir exactement ces 3 clés:
        "bestMatch": le nom de la recette du catalogue qui utilise le plus d'ingrédients de l'utilisateur.
        "missingLink": 1 ou 2 ingrédients manquants pour que le plat soit parfait.
        "chefsTip": une astuce culinaire créative liée à la recette.
        """
        
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=prompt,
            config=genai.types.GenerateContentConfig(response_mime_type="application/json")
        )
        
        result = json.loads(response.text.strip())
        return result

    except HTTPException as e:
        raise e
    except Exception as e:
        # Return the actual internal error for debugging
        raise HTTPException(status_code=500, detail=f"Erreur Interne: {str(e)}")
