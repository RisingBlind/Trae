#!/usr/bin/env python3
import json
import os
import shutil

def select_models():
    """
    Selects Ollama models from the available list and creates a .env file.
    """
    models_json_path = 'ollama_models.json'
    env_template_path = 'config/.env.template'
    env_path = '.env'

    if not os.path.exists(models_json_path):
        print(f"Error: '{models_json_path}' not found. Run 'tools/refresh_models.sh' first.")
        return

    if not os.path.exists(env_template_path):
        print(f"Error: '{env_template_path}' not found.")
        return

    with open(models_json_path, 'r') as f:
        try:
            available_models = json.load(f)['models']
        except (json.JSONDecodeError, KeyError):
            print(f"Error: Could not parse '{models_json_path}'. Is the file valid?")
            return

    if not available_models:
        print("No Ollama models found. Populating .env with placeholders.")
        shutil.copy(env_template_path, env_path)
        return

    # Sort models by size, largest first
    available_models.sort(key=lambda x: x.get('size', 0), reverse=True)

    # Simple heuristic: bigger models for complex tasks, smaller for simple tasks
    largest_model = available_models[0]['name']
    smallest_model = available_models[-1]['name']

    # Try to find a mid-size model if possible
    mid_model_index = len(available_models) // 2
    mid_model = available_models[mid_model_index]['name']

    # Look for a common embedding model
    embedding_model = 'nomic-embed-text'
    found_embedding_model = any(model['name'].startswith(embedding_model) for model in available_models)
    if not found_embedding_model:
        embedding_model = '' # Or some other default

    model_assignments = {
        'PLANNER_MODEL': largest_model,
        'CARTOGRAPHER_MODEL': largest_model,
        'ECOLOGIST_MODEL': mid_model,
        'HISTORIAN_MODEL': mid_model,
        'URBANIST_MODEL': largest_model,
        'WEATHER_MODEL': mid_model,
        'NPC_DIRECTOR_MODEL': mid_model,
        'WEB_SCOUT_MODEL': smallest_model,
        'VERIFIER_MODEL': largest_model,
        'REDTEAM_MODEL': largest_model,
        'INGESTOR_MODEL': smallest_model,
        'EMBEDDING_MODEL': embedding_model,
        'VECTOR_DIM': '768' if embedding_model else '' # Nomic is 768
    }

    with open(env_template_path, 'r') as f:
        env_content = f.read()

    for key, value in model_assignments.items():
        env_content = env_content.replace(f'{key}=', f'{key}={value}')

    with open(env_path, 'w') as f:
        f.write(env_content)

    print(f"Successfully created '{env_path}' with selected models.")

if __name__ == "__main__":
    select_models()
