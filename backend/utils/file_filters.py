from pathlib import Path

IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".cache",
    "__pycache__",
    ".venv",
    "venv",
    ".idea",
    ".vscode"
}
EXCLUDED_FILES = {
    "package-lock.json",
    "yarn.lock",
    ".env",
    ".env.local"
}

SUPPORTED_EXTENSIONS = {

".py",".js",".ts",".tsx",".jsx",
".cpp",".c",".java",".go",".rs",
".html",".css",".json",
".md",
".yml",
".yaml"

}
BINARY_EXTENSIONS = {
".png",".jpg",".jpeg",".gif",".ico",".svg",".pdf"
}


MAX_FILE_SIZE = 1024 * 1024


def is_supported_extension(file_path: Path) -> bool:
    return file_path.suffix.lower() in SUPPORTED_EXTENSIONS



def is_ignored_directory(path: Path) -> bool:
    for part in path.parts:
        if part in IGNORED_DIRECTORIES:
            return True
    return False


def is_file_size_valid(file_path: Path) -> bool:
    try:
        return file_path.stat().st_size <= MAX_FILE_SIZE
    except Exception:
        return False


def is_valid_code_file(file_path: Path) -> bool:

    if not file_path.exists():
        return False
    
    if file_path.name in EXCLUDED_FILES:
        return False

    if not file_path.is_file():
        return False

    if is_ignored_directory(file_path):
        return False

    if not is_supported_extension(file_path):
        return False

    if not is_file_size_valid(file_path):
        return False
    if file_path.suffix.lower() in BINARY_EXTENSIONS:
        return False

    return True