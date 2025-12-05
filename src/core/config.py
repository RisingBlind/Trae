import os
from dotenv import load_dotenv

# Load .env if it exists
if os.path.exists(".env"):
    load_dotenv(".env")
elif os.path.exists("config/.env.template"):
    # Fallback for dev environment without .env
    load_dotenv("config/.env.template")

class Config:
    # Models
    ORCHESTRATOR_MODEL = os.getenv("ORCHESTRATOR_MODEL")
    PROMPT_ENGINEER_MODEL = os.getenv("PROMPT_ENGINEER_MODEL")
    RESEARCHER_MODEL = os.getenv("RESEARCHER_MODEL")
    QA_MODEL = os.getenv("QA_MODEL")
    BUILDER_MODEL = os.getenv("BUILDER_MODEL")
    FINANCE_ANALYST_MODEL = os.getenv("FINANCE_ANALYST_MODEL")
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL") or "llama3"

    # Providers
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    LM_STUDIO_HOST = os.getenv("LM_STUDIO_HOST", "http://localhost:7000")
    TEXT_GEN_WEBUI_HOST = os.getenv("TEXT_GEN_WEBUI_HOST", "http://localhost:5000")

    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GROK_API_KEY = os.getenv("GROK_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY")

    # DB
    POSTGRES_URL = os.getenv("POSTGRES_URL")

    @classmethod
    def get_model_for_role(cls, role):
        role_map = {
            "orchestrator": cls.ORCHESTRATOR_MODEL,
            "prompt_engineer": cls.PROMPT_ENGINEER_MODEL,
            "researcher": cls.RESEARCHER_MODEL,
            "qa": cls.QA_MODEL,
            "builder": cls.BUILDER_MODEL,
            "finance_analyst": cls.FINANCE_ANALYST_MODEL
        }
        return role_map.get(role, cls.DEFAULT_MODEL) or cls.DEFAULT_MODEL
