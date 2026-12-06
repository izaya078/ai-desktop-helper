import ast
from datetime import datetime, timedelta
import os
import subprocess
import tempfile
import zipfile
import webbrowser
from pathlib import Path, PurePosixPath
from config.constants import APP_SHORTCUTS, WEB_SHORTCUTS
from config.paths import BACKUP_DIR, PROJECT_ROOT

def try_open_app_or_site(question: str) -> str:
    ql = question.lower().strip()
    is_open = any(w in ql for w in ("відкрий", "открой", "запусти", "увімкни", "включи"))
    if not is_open:
        return ""
    for keywords, url, reply in WEB_SHORTCUTS:
        if any(k in ql for k in keywords):
            webbrowser.open(url)
            return reply
    for keywords, cmd, reply in APP_SHORTCUTS:
        if any(k in ql for k in keywords):
            subprocess.Popen(cmd, shell=False)
            return reply
    return ""

def create_project_code_backup() -> str:
    """Archive every project Python source file using project-relative names."""
    return _write_source_archive("pet_code_backup")


def restore_last_project_code_backup() -> str:
    """Restore a validated source archive and preserve a pre-restore snapshot."""
    if not os.path.isdir(BACKUP_DIR):
        raise FileNotFoundError("Папку резервних копій ще не створено.")
    backups = [
        os.path.join(BACKUP_DIR, name)
        for name in os.listdir(BACKUP_DIR)
        if name.startswith("pet_code_backup_") and name.endswith(".zip")
    ]
    if not backups:
        raise FileNotFoundError("Немає резервної копії коду для відновлення.")
    latest = max(backups, key=os.path.getmtime)

    restored_files = []
    with zipfile.ZipFile(latest, "r") as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if not infos or len(names) != len(set(names)):
            raise ValueError("Архів резервної копії порожній або містить дублікати.")

        project_root = PROJECT_ROOT.resolve()
        for info in infos:
            relative_path = PurePosixPath(info.filename)
            if (
                info.is_dir()
                or relative_path.is_absolute()
                or not relative_path.parts
                or any(part in ("", ".", "..") for part in relative_path.parts)
                or "\\" in info.filename
                or ":" in info.filename
                or relative_path.suffix != ".py"
                or "__pycache__" in relative_path.parts
            ):
                raise ValueError("Архів резервної копії має неочікуваний шлях.")
            if info.file_size > 5 * 1024 * 1024:
                raise ValueError("Розмір файлу у резервній копії перевищує безпечний ліміт.")
            destination = PROJECT_ROOT.joinpath(*relative_path.parts)
            if not destination.resolve().is_relative_to(project_root):
                raise ValueError("Шлях файлу виходить за межі каталогу проєкту.")
            source = archive.read(info)
            ast.parse(source, filename=info.filename)
            restored_files.append((destination, source))

    _write_source_archive("pre_restore")
    for destination, content in restored_files:
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_path = tempfile.mkstemp(
            prefix=".helper_restore_", dir=str(destination.parent)
        )
        try:
            with os.fdopen(fd, "wb") as restored_file:
                restored_file.write(content)
            os.replace(temp_path, destination)
        except Exception:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise
    return latest


def _project_python_files() -> list[Path]:
    """Return source files while excluding generated and environment directories."""
    excluded_dirs = {".venv", "venv", "build", "dist", "backups", "__pycache__"}
    source_files = []
    for root, directories, filenames in os.walk(PROJECT_ROOT):
        directories[:] = sorted(name for name in directories if name not in excluded_dirs)
        for filename in filenames:
            path = Path(root, filename)
            if path.suffix == ".py" and not path.is_symlink():
                source_files.append(path)
    return sorted(source_files)


def _write_source_archive(prefix: str) -> str:
    source_files = _project_python_files()
    if not source_files:
        raise FileNotFoundError("Не знайдено файли коду для резервного копіювання.")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    archive_path = os.path.join(
        BACKUP_DIR, f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.zip"
    )
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in source_files:
            archive.write(path, arcname=path.relative_to(PROJECT_ROOT).as_posix())
    return archive_path
