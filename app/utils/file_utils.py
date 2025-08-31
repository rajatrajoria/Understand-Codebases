import os

def list_code_files(base_path):
    """
    Recursively list all code files in the project, ignoring common junk folders.
    """
    ignore_dirs = {".git", "node_modules", "__pycache__","node_modules", "dist", "build"}
    code_extensions = {".py", ".js", ".ts", ".java", ".cpp", ".c"}

    for root, dirs, files in os.walk(base_path):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files:
            if any(file.endswith(ext) for ext in code_extensions):
                yield os.path.join(root, file)
