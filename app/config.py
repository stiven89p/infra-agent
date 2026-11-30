"""Configuración central, leída de variables de entorno (.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODEL_FINAL = os.getenv("MODEL_FINAL", "infra-ft")
MODEL_BASE = os.getenv("MODEL_BASE", "qwen2.5:3b-instruct")
MODEL_EMBED = os.getenv("MODEL_EMBED", "bge-m3")

RAG_K = int(os.getenv("RAG_K", "4"))
RAG_MIN_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.45"))
CHROMA_DIR = os.getenv("CHROMA_DIR", str(ROOT / "chroma"))
CORPUS_DIR = Path(os.getenv("CORPUS_DIR", str(ROOT / "corpus")))

FEWSHOT_MODE = os.getenv("FEWSHOT_MODE", "off")  # off | tipo
FEWSHOT_N = int(os.getenv("FEWSHOT_N", "3"))
FEWSHOT_BANK = Path(os.getenv("FEWSHOT_BANK", str(ROOT / "data" / "train.jsonl")))

TRACE_FILE = Path(os.getenv("TRACE_FILE", str(ROOT / "logs" / "traces.jsonl")))
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
