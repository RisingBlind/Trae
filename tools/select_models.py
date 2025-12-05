#!/usr/bin/env python3
import json
import os
import shutil
import subprocess

def get_ollama_models():
    """Attempts to get models from ollama CLI."""
    try:
        # Since we are in a sandbox where ollama might not be in PATH or running,
        # we try to run it. If it fails, we return an empty list.
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:] # Skip header
            models = []
            for line in lines:
                parts = line.split()
                if parts:
                    models.append({'name': parts[0]})
            return models
    except FileNotFoundError:
        pass
    return []

def select_models():
    """
    Selects Ollama models from the available list and creates a .env file.
    """
    env_template_path = 'config/.env.template'
    env_path = '.env'

    if not os.path.exists(env_template_path):
        print(f"Error: '{env_template_path}' not found.")
        return

    available_models = get_ollama_models()

    # If no models found (e.g. ollama not installed), use placeholders or a default if we want
    # For now we will just copy the template if no models are found,
    # effectively leaving them blank for the user to fill or the system to fallback.

    model_assignments = {}

    if available_models:
        # Simple heuristic: use the first available model for everything if exists
        # In a real scenario, we'd pick based on size/capabilities
        default_model = available_models[0]['name']

        # Try to find specific models if they exist
        llama3 = next((m['name'] for m in available_models if 'llama3' in m['name']), default_model)
        mistral = next((m['name'] for m in available_models if 'mistral' in m['name']), default_model)

        model_assignments = {
            'ORCHESTRATOR_MODEL': llama3,
            'PROMPT_ENGINEER_MODEL': llama3,
            'RESEARCHER_MODEL': mistral, # Mistral is often good for RAG/Research
            'QA_MODEL': llama3,
            'BUILDER_MODEL': llama3,
            'FINANCE_ANALYST_MODEL': llama3,
            'DEFAULT_MODEL': default_model,
            'PLANNER_MODEL': llama3,
            'CARTOGRAPHER_MODEL': llama3,
            'ECOLOGIST_MODEL': mistral,
            'HISTORIAN_MODEL': mistral,
            'URBANIST_MODEL': llama3,
            'WEATHER_MODEL': mistral,
            'NPC_DIRECTOR_MODEL': mistral,
            'WEB_SCOUT_MODEL': mistral,
            'VERIFIER_MODEL': llama3,
            'REDTEAM_MODEL': llama3,
            'INGESTOR_MODEL': mistral,
            'EMBEDDING_MODEL': 'nomic-embed-text', # Assumption
            'VECTOR_DIM': '768'
        }
    else:
        print("No Ollama models detected. Creating .env with empty model fields.")

    with open(env_template_path, 'r') as f:
        env_content = f.read()

    for key, value in model_assignments.items():
        # Replace empty assignment with value
        env_content = env_content.replace(f'{key}=', f'{key}={value}')

    with open(env_path, 'w') as f:
        f.write(env_content)

    print(f"Successfully created '{env_path}'.")

if __name__ == "__main__":
    select_models()
