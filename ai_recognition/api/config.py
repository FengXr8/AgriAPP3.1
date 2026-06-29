"""
配置中心：全链路绝对路径 + .env 环境变量读取
- 所有路径基于 __file__ 绝对化，彻底消除 cwd 错位问题
- 先读系统环境变量，未设置则回退到 .env
"""
import os
from pathlib import Path

from dotenv import load_dotenv

API_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = API_DIR.parent
MODELS_DIR = PROJECT_ROOT / "models"
DATASET_DIR = PROJECT_ROOT / "dataset"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True, parents=True)

ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(ENV_PATH, override=False)


def _bool_env(key: str, default: bool = False) -> bool:
    val = os.getenv(key)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "y", "on")


def _int_env(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except (TypeError, ValueError):
        return default


def _float_env(key: str, default: float) -> float:
    try:
        return float(os.getenv(key, str(default)))
    except (TypeError, ValueError):
        return default


class Settings:
    RECOGNITION_MODE: str = os.getenv("RECOGNITION_MODE", "mock").strip().lower()
    MODEL_PATH: str = os.getenv("AI_MODEL_PATH", str(MODELS_DIR / "disease_model.onnx"))
    CLASS_MAPPING_PATH: str = os.getenv(
        "AI_CLASS_MAPPING_PATH", str(MODELS_DIR / "class_mapping.json")
    )
    USE_GPU: bool = _bool_env("AI_USE_GPU", False)
    SUGGESTION_SOURCE: str = os.getenv("SUGGESTION_SOURCE", "local").strip().lower()
    JAVA_BACKEND_URL: str = os.getenv("JAVA_BACKEND_URL", "http://127.0.0.1:8080").rstrip("/")
    MAX_CONCURRENCY: int = _int_env("AI_MAX_CONCURRENCY", 4)
    LOW_CONF_THRESHOLD: float = _float_env("AI_LOW_CONF_THRESHOLD", 0.60)
    MAX_IMAGE_MB: int = _int_env("AI_MAX_IMAGE_MB", 5)
    COMPRESS_LONG_EDGE: int = _int_env("AI_COMPRESS_LONG_EDGE", 640)
    HOST: str = os.getenv("AI_RECOGNITION_HOST", "0.0.0.0")
    PORT: int = _int_env("AI_RECOGNITION_PORT", 8000)
    MODEL_VERSION: str = os.getenv("AI_MODEL_VERSION", "v1.0")
    LOG_LEVEL: str = os.getenv("AI_LOG_LEVEL", "INFO").upper()


settings = Settings()
