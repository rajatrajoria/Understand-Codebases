from app.utils.file_utils import list_code_files

def read_code_files(base_path):
    """
    Reads all code files and yields (file_path, content).
    """
    for file_path in list_code_files(base_path):
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                yield file_path, f.read()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
