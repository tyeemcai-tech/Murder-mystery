"""Settings. Change these here or with environment variables."""
import os

OLLAMA = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("MODEL", "llama3.2")  # free, runs on your own machine
