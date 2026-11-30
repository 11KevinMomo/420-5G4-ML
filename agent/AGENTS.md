# AGENTS.md

C++/Python ML workshop (420-5G4-ML). Three independent parts. No package manifest, CI, lint, typecheck, or committed test suite.

## Layout and current state
- `agent/cpp/`: current C++17 CLI (`bibliotheque`); `CMakeLists.txt` lives here, not in `agent/`.
- `agent/data/`: tracked sample `books.txt` / `users.txt`.
- `apprentissage/`: Pokemon pandas/scikit-learn notebooks, CSVs, committed joblib model.
- `analyse_image/`: Fashion-MNIST TensorFlow/Keras notebooks, committed JSON/weights model.
- Working tree is mid-restructure: the old root `agent/*.cpp`, `agent/CMakeLists.txt`, `agent/.devcontainer/`, and `agent/README.md` show as deleted; the sources now live in `agent/cpp/`. Do not run `git checkout -- agent`; it restores obsolete duplicate sources.
- Root `README.md` and `.vscode/settings.json` still point at `agent/`. For VS Code CMake Tools, `cmake.sourceDirectory` must be `agent/cpp`.

## Build and run C++
- This Windows host currently has no `cmake` or C++ compiler. Build in a dev container or install a toolchain.
- From the repo root:
  ```
  cmake -S agent/cpp -B build
  cmake --build build
  ./build/bibliotheque --data-dir agent/data
  ```
  On Windows the binary is `build\bibliotheque.exe`.
- Without `--data-dir|-d`, the CLI runs in memory only and `FileManager` refuses to save (empty paths).
- CMake globs `*.cpp` into one executable; C++17, warnings `-Wall -Wextra -Wpedantic` (not guarded for MSVC).
- `.pytest_cache` references `agent/tests/test_bindings.py` and `agent/tests/test_controller.py`, but no tests exist in HEAD or the working tree; do not assume a test suite.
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
