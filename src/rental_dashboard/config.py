import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"

load_dotenv(PROJECT_ROOT / ".env")
load_dotenv(CONFIG_DIR / ".env", override=True)

RENTCAST_API_KEY = os.getenv("RENTCAST_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
FRED_API_KEY = os.getenv("FRED_API_KEY", "")
DB_PATH = os.getenv("DB_PATH", str(PROJECT_ROOT / "market_monitor.db"))
