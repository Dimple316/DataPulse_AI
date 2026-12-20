
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_FOLDER = BASE_DIR / "uploads"
REPORT_FOLDER = BASE_DIR / "reports"
MODEL_FOLDER = BASE_DIR / "models"
DATABASE_FOLDER = BASE_DIR / "database"

# Create required folders automatically
for folder in [
    UPLOAD_FOLDER,
    REPORT_FOLDER,
    MODEL_FOLDER,
    DATABASE_FOLDER
]:
    folder.mkdir(parents=True, exist_ok=True)


class Config:
    SECRET_KEY = "datapulse-development-key"
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024

    UPLOAD_FOLDER = str(UPLOAD_FOLDER)
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}
