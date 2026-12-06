"""Canonical locations for application configuration and persistent data."""
from pathlib import Path
import sys

PROJECT_ROOT = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parents[1]
)
BASE_DIR = str(PROJECT_ROOT)
CONFIG_PATH = str(PROJECT_ROOT / "user_settings.json")
MEMORY_PATH = str(PROJECT_ROOT / "pet_memory.json")
LOCAL_BRAIN_PATH = str(PROJECT_ROOT / "local_brain_memory.json")
BACKUP_DIR = str(PROJECT_ROOT / "backups")
REMINDERS_PATH = str(PROJECT_ROOT / "pet_reminders.json")
LOCAL_KNOWLEDGE_PATH = str(PROJECT_ROOT / "pet_knowledge.json")
PET_STATE_PATH = str(PROJECT_ROOT / "pet_state.json")
ROUTINES_PATH = str(PROJECT_ROOT / "pet_routines.json")
MACROS_PATH = str(PROJECT_ROOT / "pet_macros.json")


def resource_path(relative_path: str) -> Path:
    """Resolve bundled assets in PyInstaller builds and source assets in development."""
    bundle_root = getattr(sys, "_MEIPASS", PROJECT_ROOT)
    return Path(bundle_root) / relative_path
