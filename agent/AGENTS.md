# AGENTS.md

C++/Python ML workshop (420-5G4-ML). Three independent parts. No package manifest, CI, lint, typecheck, or committed pytest suite; validation is done manually with `agent/test_bindings.py`.

## Layout and current state
- `agent/cpp/`: current C++17 CLI (`bibliotheque`); `CMakeLists.txt` lives here, not in `agent/`.
- `agent/data/`: tracked sample `books.txt` / `users.txt`.
- `apprentissage/`: Pokemon pandas/scikit-learn notebooks, CSVs, committed joblib model.
- `analyse_image/`: Fashion-MNIST TensorFlow/Keras notebooks, committed JSON/weights model.
- The move into `agent/cpp/` is committed; the old root `agent/*.cpp`, `agent/CMakeLists.txt`, `agent/.devcontainer/`, and `agent/README.md` no longer exist. Do not restore them from history.
- Root `README.md` and `.vscode/settings.json` still point at `agent/` (the README also mentions a removed devcontainer). For VS Code CMake Tools, `cmake.sourceDirectory` must be `agent/cpp`.

## Current state and implementation plan
- Step 1 (pybind11 bindings) is complete: `agent/cpp/bindings.cpp` builds the `bibliotheque_native` module, validated with `agent/test_bindings.py` against `agent/data` (42 books, 26 users loaded). Next step is the GUI (Step 2).
- CMake is already split: `bibliotheque_core` is a STATIC library (`POSITION_INDEPENDENT_CODE ON`), plus the temporary CLI target and `bibliotheque_native`.

### Step 1 — pybind11 bindings (done)
- Explicit sources; STATIC `bibliotheque_core`; `pybind11_add_module(bibliotheque_native bindings.cpp)` linked to the core library; `find_package(pybind11 CONFIG REQUIRED)`; output to `build/python`.
- Bind `Book` / `User` by value; bind `Library` through lambdas returning copies/optional values; bind `FileManager` save/load/backup. C++ fixes applied: `createBackup()` returns `bool` and overwrites, trailing `\r` stripped on load.
- Validation: `python agent/test_bindings.py` (read-only on `agent/data`); it loads 42 books and 26 users.
- Windows + Visual Studio note: the module is emitted to `build/python/Release/bibliotheque_native*.pyd` (VS multi-config adds the `Release` subfolder), not directly under `build/python`.

### Step 2 — GUI skeleton
- Add `agent/gui/`: `app.py`, `controller.py` (the only layer importing the native module), `style.py`, `views/{books,users,loans,stats}.py`; entrypoint `agent/run_gui.py --data-dir` defaulting to `agent/data`.
- `controller.py` validates input (trim, non-empty, reject `|` and newlines, duplicate ISBN/user ID, book availability, existing user) and returns simple `(ok, message, data)` results.
- Use customtkinter in monochrome: dark background, white text, gray separators, no accent color. Tabs: Livres / Utilisateurs / Prêts & statistiques; persistent bottom bar: Sauvegarder / Créer un backup / Actualiser / status.
- At this stage, load and display lists only; no mutations yet.

### Step 3 — Full features and cleanup
- Books: search by title/author, add, delete, refresh.
- Users: search by name/ID, add, show borrowed ISBNs.
- Loans: borrow/return with explicit error messages and list/stat refresh.
- Statistics: total books, available, checked out, total users.
- Save/backup with clear messages; prompt before closing with unsaved changes.
- Remove `main.cpp` and the CLI target after parity; update CMake, README, and this file; point `.vscode/settings.json` to `agent/cpp`; run build → pytest → manual GUI.

### Validation commands
```bash
cmake -S agent/cpp -B agent/build -Dpybind11_DIR="$(python -m pybind11 --cmakedir)"
cmake --build agent/build --config Release
python agent/test_bindings.py
python agent/run_gui.py --data-dir <copy-of-agent/data>
```
- Build before running scripts (the native module must exist). On Windows/VS the module is under `agent/build/python/Release/`; add that directory (or its parent) to `sys.path`. Run the GUI with the same Python/environment that compiled the module. Use a temp copy of `agent/data` for manual tests.

## Build and run C++
- Builds are done on Windows with Visual Studio (MSVC) via CMake; pybind11 is required for the Python module.
- From the repo root:
  ```
  cmake -S agent/cpp -B agent/build -Dpybind11_DIR="$(python -m pybind11 --cmakedir)"
  cmake --build agent/build --config Release
  ./agent/build/Release/bibliotheque.exe --data-dir agent/data
  ```
  With VS multi-config generators, the CLI is `agent\build\Release\bibliotheque.exe` and the Python module is `agent\build\python\Release\bibliotheque_native*.pyd`.
- Without `--data-dir|-d`, the CLI runs in memory only and `FileManager` refuses to save (empty paths).
- CMake uses explicit sources: `bibliotheque_core` (STATIC), the temporary CLI `bibliotheque`, and `bibliotheque_native` (pybind11). C++17, `/W4` on MSVC, `-Wall -Wextra -Wpedantic` elsewhere.
- Validation: `python agent/test_bindings.py` (loads `agent/data` read-only; prints 42 books / 26 users). No pytest suite is committed.
- Avoid saving test edits into `agent/data/` (tracked sample data). Copy it to a temp directory and pass that path instead.

## C++ model (`agent/cpp/`)
- `Book` / `User` are value objects using `toString`, `toFileFormat`, `fromFileFormat`.
- Disk formats: Book `title|author|isbn|0/1|borrowerId`; User `name|userId|isbn,isbn,...` with a trailing `|`. The `|` separator is not escaped; reject it in field values.
- `Library` owns `vector<unique_ptr<Book>>` / `vector<unique_ptr<User>>`, is non-copyable, and returns non-owning raw pointers (`Book*`, `User*`) invalidated by add/remove.
- `display*()` methods write directly to `cout`; do not reuse them from GUI code or tests.
- `FileManager::loadLibraryData` returns `booksLoaded || usersLoaded` (ambiguous). `createBackup` uses `filesystem::copy_file` without overwrite and fails if a `.backup` already exists.
- Keep French comments, identifiers, and user-facing strings; data files and notebooks are UTF-8.

## Notebooks
- Run Jupyter from the part directory, never the repo root: paths are relative (`datas/`, `modele/`, `images/`).
- Dependencies are unpinned. `apprentissage/`: numpy, pandas, matplotlib, seaborn, scikit-learn, joblib. `analyse_image/`: tensorflow, keras, pillow, numpy, pandas, matplotlib.
- `partie1_2.ipynb` writes `datas/dataset.csv` tab-separated with an unnamed index column. Training reads columns by position: `X = iloc[:,5:12]`, final `y = iloc[:,16]` (`NBR_VICTOIRES`). Cells redefine `X`/`y`, so execution order matters.
- `classification.ipynb` disables the GPU and runs up to 50 epochs on CPU. `test_model.ipynb` loads `modele/modele.json` + `modele/modele.weights.h5` and `images/chemise.jpg`.
- Fashion-MNIST CSVs (`analyse_image/datas/*.csv`, ~133 MB / ~22 MB) are gitignored but present locally; restore them manually if missing.
- Committed notebook outputs can be stale. Preserve notebook JSON/UTF-8 and edit cells surgically instead of rewriting whole notebooks.

## Conventions
- Historical commit style is `[REMISE] Partie N`; only commit when explicitly asked.
- No test, lint, or typecheck commands exist. If you add any, document the exact command here.
