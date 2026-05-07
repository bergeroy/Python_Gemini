import asyncio
from pydantic import BaseModel, Field
from google import genai
from model_validation import validate_model
from gemini_retry import call_gemini_with_retry
import os
from dotenv import load_dotenv

load_dotenv()

# 1. PYDANTIC : Définition de la structure de données attendue
# C'est comme définir une Classe/DTO en C# avec des contraintes.
class WeatherReport(BaseModel):
    city: str = Field(description="Nom de la ville")
    temperature: float = Field(description="Température en degrés Celsius")
    condition: str = Field(description="Description météo (soleil, pluie, etc.)")
    is_good_for_hiking: bool = Field(description="Indique si le temps est propice à la randonnée")

# 2. L'OUTIL (La fonction que l'agent peut appeler)
# Important : La docstring (le texte entre """) est utilisée par Gemini 
# pour comprendre QUAND et COMMENT utiliser cette fonction.
def get_mock_weather_api(city: str):
    """
    Récupère la météo en temps réel pour une ville donnée.
    """
    print(f"\n[ACTION] L'agent appelle l'API pour : {city}")
    # Simulation d'une base de données ou API
    db = {
        "Québec": {"temp": 15.0, "cond": "nuageux"},
        "Athènes": {"temp": 28.0, "cond": "soleil"},
        "Trois-Pistoles": {"temp": 12.0, "cond": "pluie"}
    }
    data = db.get(city, {"temp": 20.0, "cond": "inconnu"})
    return f"Il fait {data['temp']}°C à {city} avec un ciel {data['cond']}."

async def get_agent_response(city_name: str):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    prompt = f"Génère un rapport météo réaliste pour la ville de {city_name}."
    model_id = 'models/gemini-flash-latest'
    validate_model(client, model_id)

    # 2. ASYNCIO : Appel asynchrone au modèle (similaire à await Task)
    # On demande au modèle de répondre en suivant strictement le schéma Pydantic
    response = await call_gemini_with_retry(
        client,
        prompt,
        model_id,
        config={
            'response_mime_type': 'application/json',
            'response_schema': WeatherReport,
        }
    )

    # On parse le JSON reçu directement dans notre objet Pydantic
    report = WeatherReport.model_validate_json(response.text)
    return report

async def run_weather_agent(city_name: str):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    prompt = f"""Génère un rapport météo pour la ville de {city_name}.
    
Réponds UNIQUEMENT avec un JSON valide (sans texte additionnel) au format suivant:
{{"city": "{city_name}", "temperature": <nombre>, "condition": "<description>", "is_good_for_hiking": <true|false>}}"""
    
    model_id = 'models/gemini-2.5-flash-lite'
    validate_model(client, model_id)

    # On définit l'outil dans la configuration
    # Gemini 2.0+ gère l'appel d'outil automatique par défaut
    response = await call_gemini_with_retry(
        client,
        prompt,
        model_id,
        config={
            'tools': [get_mock_weather_api], # Déclaration de l'outil
        }
    )

    # Parse la réponse générée par le modèle
    try:
        return WeatherReport.model_validate_json(response.text)
    except Exception as e:
        print(f"Erreur lors du parsing JSON pour {city_name} : {e}\nRéponse brute : {response.text}")
        raise

async def main():
    # Simulation de plusieurs appels d'agents en parallèle
    cities = ["Québec", "Athènes", "Trois-Pistoles"]
    
    print(f"Lancement des requêtes agents...\n")
    
    # Exécution concurrente (Task.WhenAll en C#)
    #tasks = [get_agent_response(city) for city in cities] # sans outil
    tasks = [run_weather_agent(city) for city in cities] # avec outil intégré dans la config
    results = await asyncio.gather(*tasks)

    for r in results:
        status = "🥾 Prêt pour la rando !" if r.is_good_for_hiking else "🏠 Mieux vaut rester au chaud."
        print(f"[{r.city}] {r.temperature}°C, {r.condition}. {status}")

if __name__ == "__main__":
    asyncio.run(main())