import os
from dotenv import load_dotenv

load_dotenv()


def get_available_models(client):
    """Retourne la liste des modèles disponibles pour une clé API."""
    return [model.name.strip() for model in client.models.list()]


def validate_model(client, model_id):
    """Valide qu'un modèle appartient à la liste des modèles disponibles."""
    model_id = model_id.strip()
    available_models = get_available_models(client)

    if model_id not in available_models:
        available_list = "\n".join(f" - {name}" for name in available_models)
        raise ValueError(
            f"Modèle sélectionné non disponible : {model_id}\n"
            f"Modèles disponibles :\n{available_list}"
        )

    return model_id
