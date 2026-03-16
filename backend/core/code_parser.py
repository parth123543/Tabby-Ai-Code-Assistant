from pathlib import Path
from typing import List, Dict

from backend.utils.file_filters import is_valid_code_file


class CodeParser:
    """
    Scans a repository and extracts valid source code files.
    """

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)

        if not self.repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")

    def scan_repository(self) -> List[Path]:
        """
        Walk through the repository and collect valid code files.
        """

        code_files = []

        for file_path in self.repo_path.rglob("*"):

            if is_valid_code_file(file_path):
                code_files.append(file_path)

        return code_files

    def read_file(self, file_path: Path) -> str:
        """
        Safely read the content of a file.
        """

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return ""

    def build_documents(self) -> List[Dict]:
        """
        Convert repository files into structured documents.
        """

        documents = []

        code_files = self.scan_repository()[:60]

        for file_path in code_files:

            content = self.read_file(file_path)

            if not content.strip():
                continue

            document = {
                "file_path": str(file_path),
                "language": file_path.suffix,
                "content": content
            }

            documents.append(document)

        return documents