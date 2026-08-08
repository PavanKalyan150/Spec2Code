import os
import shutil
from pathlib import Path
from app.config import settings

class FileStore:
    def __init__(self, data_root: str = settings.DATA_ROOT):
        self.data_root = Path(data_root).resolve()
        self.data_root.mkdir(parents=True, exist_ok=True)

    def get_project_dir(self, project_id: str) -> Path:
        p_dir = self.data_root / "projects" / project_id
        p_dir.mkdir(parents=True, exist_ok=True)
        return p_dir

    def get_upload_dir(self, project_id: str) -> Path:
        u_dir = self.get_project_dir(project_id) / "uploads"
        u_dir.mkdir(parents=True, exist_ok=True)
        return u_dir

    def get_code_dir(self, project_id: str, run_id: str) -> Path:
        c_dir = self.get_project_dir(project_id) / "runs" / run_id / "generated_code"
        c_dir.mkdir(parents=True, exist_ok=True)
        return c_dir

    def save_uploaded_file(self, project_id: str, filename: str, content: bytes) -> Path:
        upload_dir = self.get_upload_dir(project_id)
        file_path = upload_dir / filename
        with open(file_path, "wb") as f:
            f.write(content)
        return file_path

    def write_generated_file(self, project_id: str, run_id: str, relative_path: str, content: str) -> Path:
        code_dir = self.get_code_dir(project_id, run_id)
        target_path = (code_dir / relative_path).resolve()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(content)
        return target_path

    def read_generated_files(self, project_id: str, run_id: str):
        code_dir = self.get_code_dir(project_id, run_id)
        if not code_dir.exists():
            return []
        
        files = []
        for file_path in code_dir.rglob("*"):
            if file_path.is_file():
                rel_path = file_path.relative_to(code_dir).as_posix()
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    files.append({"path": rel_path, "content": content})
                except Exception:
                    pass
        return files

file_store = FileStore()
