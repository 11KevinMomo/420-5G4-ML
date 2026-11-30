"""Petit script de validation du module pybind11.

Charge agent/data/books.txt et agent/data/users.txt (en lecture seule)
et affiche le nombre de livres et d'utilisateurs.
"""

import sys
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent
REPO_ROOT = AGENT_DIR.parent


def find_build_python():
    candidates = [
        REPO_ROOT / "build" / "python",
        AGENT_DIR / "build" / "python",
    ]
    for candidate in candidates:
        if list(candidate.glob("bibliotheque_native*")):
            return candidate
    return candidates[0]


sys.path.insert(0, str(find_build_python()))

import bibliotheque_native as native  # noqa: E402


def main():
    data_dir = AGENT_DIR / "data"
    books_file = data_dir / "books.txt"
    users_file = data_dir / "users.txt"

    library = native.Library()
    file_manager = native.FileManager(str(books_file), str(users_file))
    file_manager.load_library_data(library)

    print(f"Livres charges     : {library.get_total_books()}")
    print(f"Utilisateurs charges: {library.get_total_users()}")


if __name__ == "__main__":
    main()
