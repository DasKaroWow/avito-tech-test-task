from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DOTENV_PATH = BASE_DIR / ".env"

LOG_PATH = BASE_DIR / "logs" / "bot.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
