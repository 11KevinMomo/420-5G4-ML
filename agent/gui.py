"""Interface graphique minimaliste (customtkinter) de la bibliothèque.

Remplace la CLI de `main.cpp` en s'appuyant sur le module pybind11
`bibliotheque_native`. Style uniquement noir et blanc.

Lancement :
    python agent/gui.py --data-dir agent/data
"""

from __future__ import annotations

import argparse
import sys
import tkinter as tk
from pathlib import Path

import customtkinter as ctk

AGENT_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = AGENT_DIR / "data"

INK = "#000000"
PAPER = "#FFFFFF"
HOVER = "#333333"
SOFT = "#EEEEEE"


def _find_native_dir() -> Path:
    """Cherche le module compile dans build/python et build/python/Release."""
    candidates = [
        AGENT_DIR / "build" / "python",
        AGENT_DIR / "build" / "python" / "Release",
        AGENT_DIR.parent / "build" / "python",
        AGENT_DIR.parent / "build" / "python" / "Release",
    ]
    for candidate in candidates:
        if candidate.is_dir() and any(candidate.glob("bibliotheque_native*")):
            return candidate
    raise ImportError(
        "Module 'bibliotheque_native' introuvable.\n"
        "Compilez d'abord :\n"
        "  cmake -S agent/cpp -B agent/build "
        '-Dpybind11_DIR="$(python -m pybind11 --cmakedir)"\n'
        "  cmake --build agent/build --config Release"
    )


sys.path.insert(0, str(_find_native_dir()))
import bibliotheque_native as native  # noqa: E402


class BibliothequeGUI:
    def __init__(self, root: ctk.CTk, data_dir: Path) -> None:
        self.root = root
        self.data_dir = Path(data_dir)

        self.library = native.Library()
        self.file_manager = native.FileManager(
            str(self.data_dir / "books.txt"),
            str(self.data_dir / "users.txt"),
        )

        self.filter_mode = "all"
        self._visible_isbns: list[str] = []
        self._tab_frames: dict[str, ctk.CTkFrame] = {}
        self._tab_buttons: dict[str, ctk.CTkButton] = {}
        self._filter_buttons: dict[str, ctk.CTkButton] = {}

        self.file_manager.load_library_data(self.library)

        self._create_fonts()
        self._build_layout()
        self.refresh_all()
        self._set_status(
            f"Chargé depuis {self.data_dir} : "
            f"{self.library.get_total_books()} livre(s), "
            f"{self.library.get_total_users()} utilisateur(s)."
        )

    # ------------------------------------------------------------------ style
    def _create_fonts(self) -> None:
        self.font = ctk.CTkFont(family="Segoe UI", size=11)
        self.font_small = ctk.CTkFont(family="Segoe UI", size=10)
        self.font_bold = ctk.CTkFont(family="Segoe UI", size=12, weight="bold")
        self.font_title = ctk.CTkFont(family="Segoe UI", size=18, weight="bold")
        self.font_stat = ctk.CTkFont(family="Segoe UI", size=20, weight="bold")

    def _button(
        self,
        parent,
        text: str,
        command,
        filled: bool = True,
        small: bool = False,
    ) -> ctk.CTkButton:
        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            font=self.font_small if small else self.font,
            height=26 if small else 30,
            corner_radius=0,
            fg_color=INK if filled else PAPER,
            hover_color=HOVER if filled else SOFT,
            text_color=PAPER if filled else INK,
            border_width=0 if filled else 1,
            border_color=INK,
            cursor="hand2",
        )

    def _style_toggle(self, button: ctk.CTkButton, active: bool) -> None:
        if active:
            button.configure(
                fg_color=INK,
                text_color=PAPER,
                hover_color=HOVER,
                border_width=0,
            )
        else:
            button.configure(
                fg_color=PAPER,
                text_color=INK,
                hover_color=SOFT,
                border_width=1,
                border_color=INK,
            )

    def _section_title(self, parent, text: str) -> None:
        ctk.CTkLabel(
            parent,
            text=text,
            text_color=INK,
            font=self.font_bold,
            anchor="w",
        ).pack(fill="x", pady=(0, 4))

    def _separator(self, parent) -> None:
        ctk.CTkFrame(
            parent, height=1, fg_color=INK, corner_radius=0
        ).pack(fill="x", pady=10)

    def _labeled_entry(self, parent, label: str, variable: tk.StringVar) -> ctk.CTkEntry:
        ctk.CTkLabel(
            parent, text=label, text_color=INK, font=self.font_small, anchor="w"
        ).pack(fill="x", pady=(6, 2))
        entry = ctk.CTkEntry(
            parent,
            textvariable=variable,
            fg_color=PAPER,
            text_color=INK,
            border_color=INK,
            border_width=1,
            corner_radius=0,
            font=self.font,
            height=30,
        )
        entry.pack(fill="x")
        return entry

    def _listbox(self, parent) -> tk.Listbox:
        return tk.Listbox(
            parent,
            bg=PAPER,
            fg=INK,
            selectbackground=INK,
            selectforeground=PAPER,
            highlightthickness=1,
            highlightbackground=INK,
            highlightcolor=INK,
            borderwidth=0,
            relief="flat",
            activestyle="none",
            exportselection=False,
            font=("Segoe UI", 10),
        )

    def _scroll(self, parent, listbox: tk.Listbox) -> ctk.CTkScrollbar:
        scrollbar = ctk.CTkScrollbar(
            parent,
            orientation="vertical",
            command=listbox.yview,
            fg_color=PAPER,
            button_color=INK,
            button_hover_color=HOVER,
            corner_radius=0,
            width=12,
        )
        listbox.configure(yscrollcommand=scrollbar.set)
        return scrollbar

    # ----------------------------------------------------------------- layout
    def _build_layout(self) -> None:
        self.root.configure(fg_color=PAPER)
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self._build_header()

        ctk.CTkFrame(
            self.root, height=1, fg_color=INK, corner_radius=0
        ).grid(row=1, column=0, sticky="ew", padx=20)

        body = ctk.CTkFrame(self.root, fg_color=PAPER, corner_radius=0)
        body.grid(row=2, column=0, sticky="nsew", padx=20, pady=14)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=3, uniform="col")
        body.grid_columnconfigure(1, weight=2, uniform="col")

        self._build_books_panel(body)
        self._build_actions_panel(body)
        self._build_status_bar()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self.root, fg_color=PAPER, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="Bibliothèque", text_color=INK, font=self.font_title
        ).grid(row=0, column=0, sticky="w")

        actions = ctk.CTkFrame(header, fg_color=PAPER, corner_radius=0)
        actions.grid(row=0, column=1, sticky="e")
        self._button(actions, "Sauvegarder", self.save_data, filled=True).pack(
            side="left", padx=(0, 8)
        )
        self._button(actions, "Créer un backup", self.create_backup, filled=False).pack(
            side="left"
        )

        stats = ctk.CTkFrame(header, fg_color=PAPER, corner_radius=0)
        stats.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        for column in range(4):
            stats.grid_columnconfigure(column, weight=1, uniform="stats")

        self.stat_total = self._stat_card(stats, 0, "Livres")
        self.stat_available = self._stat_card(stats, 1, "Disponibles")
        self.stat_borrowed = self._stat_card(stats, 2, "Empruntés")
        self.stat_users = self._stat_card(stats, 3, "Utilisateurs")

    def _stat_card(self, parent, column: int, caption: str) -> ctk.CTkLabel:
        card = ctk.CTkFrame(
            parent,
            fg_color=PAPER,
            border_width=1,
            border_color=INK,
            corner_radius=0,
        )
        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=(0 if column == 0 else 8, 0),
        )
        value = ctk.CTkLabel(card, text="0", text_color=INK, font=self.font_stat)
        value.pack(pady=(8, 0))
        ctk.CTkLabel(
            card, text=caption, text_color=INK, font=self.font_small
        ).pack(pady=(0, 8))
        return value

    def _build_books_panel(self, parent) -> None:
        panel = ctk.CTkFrame(
            parent,
            fg_color=PAPER,
            border_width=1,
            border_color=INK,
            corner_radius=0,
        )
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        head = ctk.CTkFrame(panel, fg_color=PAPER, corner_radius=0)
        head.pack(fill="x", padx=12, pady=(12, 4))
        ctk.CTkLabel(
            head, text="Livres", text_color=INK, font=self.font_bold, anchor="w"
        ).pack(side="left")
        self.books_count = ctk.CTkLabel(
            head, text="", text_color=INK, font=self.font_small, anchor="e"
        )
        self.books_count.pack(side="right")

        ctk.CTkLabel(
            panel,
            text="Rechercher par titre ou auteur",
            text_color=INK,
            font=self.font_small,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(4, 2))
        self.search_var = tk.StringVar()
        search = ctk.CTkEntry(
            panel,
            textvariable=self.search_var,
            fg_color=PAPER,
            text_color=INK,
            border_color=INK,
            border_width=1,
            corner_radius=0,
            font=self.font,
            height=30,
        )
        search.pack(fill="x", padx=12)

        filter_row = ctk.CTkFrame(panel, fg_color=PAPER, corner_radius=0)
        filter_row.pack(fill="x", padx=12, pady=(10, 8))
        filter_row.grid_columnconfigure((0, 1), weight=1, uniform="filter")
        for index, (mode, label) in enumerate((("all", "Tous"), ("available", "Disponibles"))):
            button = self._button(
                filter_row,
                label,
                lambda m=mode: self._set_filter(m),
                filled=True,
                small=True,
            )
            button.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=(0 if index == 0 else 6, 0),
            )
            self._filter_buttons[mode] = button
        self._style_toggle(self._filter_buttons["all"], True)
        self._style_toggle(self._filter_buttons["available"], False)

        list_frame = tk.Frame(panel, bg=PAPER)
        list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.books_list = self._listbox(list_frame)
        scrollbar = self._scroll(list_frame, self.books_list)
        self.books_list.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.books_list.bind("<<ListboxSelect>>", self._on_book_selected)

        self.search_var.trace_add("write", lambda *_: self.refresh_books())

    def _build_actions_panel(self, parent) -> None:
        panel = ctk.CTkFrame(
            parent,
            fg_color=PAPER,
            border_width=1,
            border_color=INK,
            corner_radius=0,
        )
        panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tab_bar = ctk.CTkFrame(panel, fg_color=PAPER, corner_radius=0)
        tab_bar.pack(fill="x", padx=12, pady=(12, 0))
        tab_bar.grid_columnconfigure((0, 1, 2), weight=1, uniform="tabs")
        for index, (name, label) in enumerate(
            (("books", "Livres"), ("users", "Utilisateurs"), ("loans", "Prêts"))
        ):
            button = self._button(
                tab_bar,
                label,
                lambda n=name: self._select_tab(n),
                filled=True,
                small=True,
            )
            button.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=(0 if index == 0 else 6, 0),
            )
            self._tab_buttons[name] = button

        content = ctk.CTkFrame(panel, fg_color=PAPER, corner_radius=0)
        content.pack(fill="both", expand=True, padx=12, pady=12)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        for name in ("books", "users", "loans"):
            frame = ctk.CTkFrame(content, fg_color=PAPER, corner_radius=0)
            frame.grid(row=0, column=0, sticky="nsew")
            self._tab_frames[name] = frame

        self._build_books_tab(self._tab_frames["books"])
        self._build_users_tab(self._tab_frames["users"])
        self._build_loans_tab(self._tab_frames["loans"])
        self._select_tab("books")

    def _build_books_tab(self, frame) -> None:
        self._section_title(frame, "Ajouter un livre")
        self.add_title_var = tk.StringVar()
        self.add_author_var = tk.StringVar()
        self.add_isbn_var = tk.StringVar()
        self._labeled_entry(frame, "Titre", self.add_title_var)
        self._labeled_entry(frame, "Auteur", self.add_author_var)
        self._labeled_entry(frame, "ISBN", self.add_isbn_var)
        self._button(frame, "Ajouter le livre", self.add_book, filled=True).pack(
            fill="x", pady=(10, 0)
        )

        self._separator(frame)

        self._section_title(frame, "Supprimer un livre")
        self.delete_isbn_var = tk.StringVar()
        self._labeled_entry(frame, "ISBN du livre", self.delete_isbn_var)
        self._button(frame, "Supprimer", self.delete_book, filled=False).pack(
            fill="x", pady=(10, 0)
        )

    def _build_users_tab(self, frame) -> None:
        self._section_title(frame, "Ajouter un utilisateur")
        self.add_user_name_var = tk.StringVar()
        self.add_user_id_var = tk.StringVar()
        self._labeled_entry(frame, "Nom", self.add_user_name_var)
        self._labeled_entry(frame, "ID", self.add_user_id_var)
        self._button(
            frame, "Ajouter l'utilisateur", self.add_user, filled=True
        ).pack(fill="x", pady=(10, 0))

        self._separator(frame)

        self._section_title(frame, "Utilisateurs")
        list_frame = tk.Frame(frame, bg=PAPER)
        list_frame.pack(fill="both", expand=True, pady=(6, 0))
        self.users_list = self._listbox(list_frame)
        scrollbar = self._scroll(list_frame, self.users_list)
        self.users_list.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_loans_tab(self, frame) -> None:
        self._section_title(frame, "Emprunter un livre")
        self.borrow_isbn_var = tk.StringVar()
        self.borrow_user_var = tk.StringVar()
        self._labeled_entry(frame, "ISBN du livre", self.borrow_isbn_var)
        self._labeled_entry(frame, "ID utilisateur", self.borrow_user_var)
        self._button(frame, "Emprunter", self.borrow_book, filled=True).pack(
            fill="x", pady=(10, 0)
        )

        self._separator(frame)

        self._section_title(frame, "Retourner un livre")
        self.return_isbn_var = tk.StringVar()
        self._labeled_entry(frame, "ISBN du livre", self.return_isbn_var)
        self._button(frame, "Retourner", self.return_book, filled=False).pack(
            fill="x", pady=(10, 0)
        )

    def _build_status_bar(self) -> None:
        ctk.CTkFrame(
            self.root, height=1, fg_color=INK, corner_radius=0
        ).grid(row=3, column=0, sticky="ew", padx=20)

        self.status_var = tk.StringVar(value="Prêt.")
        ctk.CTkLabel(
            self.root,
            textvariable=self.status_var,
            text_color=INK,
            font=self.font_small,
            anchor="w",
            fg_color=PAPER,
        ).grid(row=4, column=0, sticky="ew", padx=20, pady=(8, 12))

    # ------------------------------------------------------------------ tabs
    def _select_tab(self, name: str) -> None:
        self._tab_frames[name].tkraise()
        for key, button in self._tab_buttons.items():
            self._style_toggle(button, key == name)

    def _set_filter(self, mode: str) -> None:
        self.filter_mode = mode
        for key, button in self._filter_buttons.items():
            self._style_toggle(button, key == mode)
        self.refresh_books()

    # --------------------------------------------------------------- refresh
    def refresh_all(self) -> None:
        self.refresh_stats()
        self.refresh_books()
        self.refresh_users()

    def refresh_stats(self) -> None:
        self.stat_total.configure(text=str(self.library.get_total_books()))
        self.stat_available.configure(text=str(self.library.get_available_book_count()))
        self.stat_borrowed.configure(text=str(self.library.get_checked_out_book_count()))
        self.stat_users.configure(text=str(self.library.get_total_users()))

    def refresh_books(self) -> None:
        query = self.search_var.get().strip().lower()
        books = self.library.get_all_books()

        if query:
            books = [
                book
                for book in books
                if query in book.get_title().lower()
                or query in book.get_author().lower()
            ]
        if self.filter_mode == "available":
            books = [book for book in books if book.get_availability()]

        books.sort(key=lambda book: (book.get_title().lower(), book.get_author().lower()))

        self.books_list.delete(0, "end")
        self._visible_isbns = []
        for book in books:
            status = (
                "Disponible"
                if book.get_availability()
                else f"Emprunté ({book.get_borrower_id() or 'inconnu'})"
            )
            self.books_list.insert(
                "end",
                f"{book.get_title()}  -  {book.get_author()}  -  "
                f"{book.get_isbn()}  -  {status}",
            )
            self._visible_isbns.append(book.get_isbn())

        self.books_count.configure(
            text=f"{len(books)} / {self.library.get_total_books()}"
        )

    def refresh_users(self) -> None:
        users = self.library.get_all_users()
        users.sort(key=lambda user: user.get_name().lower())

        self.users_list.delete(0, "end")
        for user in users:
            borrowed = user.get_borrowed_books()
            line = (
                f"{user.get_name()}  -  {user.get_user_id()}  -  "
                f"{len(borrowed)} emprunt(s)"
            )
            if borrowed:
                line += f"  [{', '.join(borrowed)}]"
            self.users_list.insert("end", line)

    def _on_book_selected(self, _event=None) -> None:
        selection = self.books_list.curselection()
        if not selection:
            return
        isbn = self._visible_isbns[selection[0]]
        self.delete_isbn_var.set(isbn)
        self.borrow_isbn_var.set(isbn)
        self.return_isbn_var.set(isbn)

    # --------------------------------------------------------------- actions
    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    @staticmethod
    def _validate(*values: str) -> str | None:
        for value in values:
            if not value:
                return "Erreur : tous les champs sont obligatoires."
            if "|" in value or "\n" in value or "\r" in value:
                return "Erreur : les champs ne peuvent pas contenir '|' ni de saut de ligne."
        return None

    def add_book(self) -> None:
        title = self.add_title_var.get().strip()
        author = self.add_author_var.get().strip()
        isbn = self.add_isbn_var.get().strip()

        error = self._validate(title, author, isbn)
        if error:
            self._set_status(error)
            return
        if self.library.find_book_by_isbn(isbn) is not None:
            self._set_status(f"Erreur : l'ISBN {isbn} existe déjà.")
            return

        self.library.add_book(native.Book(title, author, isbn))
        self.add_title_var.set("")
        self.add_author_var.set("")
        self.add_isbn_var.set("")
        self.refresh_all()
        self._set_status(f"Livre ajouté : {title} ({isbn}).")

    def delete_book(self) -> None:
        isbn = self.delete_isbn_var.get().strip()
        error = self._validate(isbn)
        if error:
            self._set_status(error)
            return
        if self.library.remove_book(isbn):
            self.delete_isbn_var.set("")
            self.refresh_all()
            self._set_status(f"Livre supprimé : {isbn}.")
        else:
            self._set_status(f"Erreur : aucun livre avec l'ISBN {isbn}.")

    def add_user(self) -> None:
        name = self.add_user_name_var.get().strip()
        user_id = self.add_user_id_var.get().strip()

        error = self._validate(name, user_id)
        if error:
            self._set_status(error)
            return
        if self.library.find_user_by_id(user_id) is not None:
            self._set_status(f"Erreur : l'utilisateur {user_id} existe déjà.")
            return

        self.library.add_user(native.User(name, user_id))
        self.add_user_name_var.set("")
        self.add_user_id_var.set("")
        self.refresh_all()
        self._set_status(f"Utilisateur ajouté : {name} ({user_id}).")

    def borrow_book(self) -> None:
        isbn = self.borrow_isbn_var.get().strip()
        user_id = self.borrow_user_var.get().strip()

        error = self._validate(isbn, user_id)
        if error:
            self._set_status(error)
            return

        book = self.library.find_book_by_isbn(isbn)
        if book is None:
            self._set_status(f"Erreur : aucun livre avec l'ISBN {isbn}.")
            return
        if self.library.find_user_by_id(user_id) is None:
            self._set_status(f"Erreur : aucun utilisateur avec l'ID {user_id}.")
            return
        if not book.get_availability():
            self._set_status(f"Erreur : le livre {isbn} est déjà emprunté.")
            return

        if self.library.check_out_book(isbn, user_id):
            self.borrow_isbn_var.set("")
            self.borrow_user_var.set("")
            self.refresh_all()
            self._set_status(f"Livre emprunté : {isbn} par {user_id}.")
        else:
            self._set_status("Erreur : emprunt impossible.")

    def return_book(self) -> None:
        isbn = self.return_isbn_var.get().strip()
        error = self._validate(isbn)
        if error:
            self._set_status(error)
            return

        book = self.library.find_book_by_isbn(isbn)
        if book is None:
            self._set_status(f"Erreur : aucun livre avec l'ISBN {isbn}.")
            return
        if book.get_availability():
            self._set_status(f"Erreur : le livre {isbn} n'est pas emprunté.")
            return

        if self.library.return_book(isbn):
            self.return_isbn_var.set("")
            self.refresh_all()
            self._set_status(f"Livre retourné : {isbn}.")
        else:
            self._set_status("Erreur : retour impossible.")

    def save_data(self) -> None:
        if self.file_manager.save_library_data(self.library):
            self._set_status(f"Données sauvegardées dans {self.data_dir}.")
        else:
            self._set_status("Erreur : sauvegarde impossible.")

    def create_backup(self) -> None:
        if self.file_manager.create_backup():
            self._set_status(f"Backup créé dans {self.data_dir}.")
        else:
            self._set_status("Erreur : création du backup impossible.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Interface graphique de la bibliothèque (customtkinter)."
    )
    parser.add_argument(
        "--data-dir",
        "-d",
        default=str(DEFAULT_DATA_DIR),
        help="Répertoire contenant books.txt et users.txt (défaut : agent/data).",
    )
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    if not data_dir.is_dir():
        print(f"Erreur : le répertoire {data_dir} n'existe pas.", file=sys.stderr)
        return 1

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("Bibliothèque")
    root.geometry("1180x740")
    root.minsize(980, 620)

    BibliothequeGUI(root, data_dir)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
