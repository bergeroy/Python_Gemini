from google import genai
import os
from dotenv import load_dotenv
from model_validation import get_available_models, validate_model

# Chargement de la clé API depuis votre fichier .env
load_dotenv()

# Initialisation du client (plus besoin de configuration globale)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Liste tous les modèles accessibles avec votre clé
print("Modèles disponibles :")
available_models = get_available_models(client)
for name in available_models:
    print(f" - {name}")

# Utilisation d'un modèle présent dans votre liste
model_id = 'models/gemini-flash-latest'
validate_model(client, model_id)

try:
    response = client.models.generate_content(
        model=model_id,
        contents="Bonjour ! En tant que développeur .NET, quel est le concept Python le plus important à apprendre pour manipuler des agents ?"
    )
    print(f"Réponse de {model_id} :\n")
    print(response.text)
except Exception as e:
    print(f"Erreur lors de l'appel : {e}")