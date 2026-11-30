#include <optional>
#include <string>
#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

namespace {

// Convertit des poignees non proprietaires en copies sures pour Python.
std::vector<Book> copyBooks(const std::vector<Book*>& books) {
    std::vector<Book> result;
    result.reserve(books.size());
    for (const Book* book : books) {
        result.push_back(*book);
    }
    return result;
}

std::vector<User> copyUsers(const std::vector<User*>& users) {
    std::vector<User> result;
    result.reserve(users.size());
    for (const User* user : users) {
        result.push_back(*user);
    }
    return result;
}

std::optional<Book> copyBook(const Book* book) {
    if (book == nullptr) {
        return std::nullopt;
    }
    return *book;
}

std::optional<User> copyUser(const User* user) {
    if (user == nullptr) {
        return std::nullopt;
    }
    return *user;
}

} // namespace

PYBIND11_MODULE(bibliotheque_native, m) {
    m.doc() = "Bindings Python pour le systeme de gestion de bibliotheque";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def("get_title", &Book::getTitle)
        .def("get_author", &Book::getAuthor)
        .def("get_isbn", &Book::getISBN)
        .def("get_availability", &Book::getAvailability)
        .def("get_borrower_id", &Book::getBorrowerId)
        .def("set_title", &Book::setTitle, py::arg("title"))
        .def("set_author", &Book::setAuthor, py::arg("author"))
        .def("set_isbn", &Book::setISBN, py::arg("isbn"))
        .def("set_availability", &Book::setAvailability, py::arg("available"))
        .def("set_borrower_id", &Book::setBorrowerId, py::arg("borrower_id"))
        .def("check_out", &Book::checkOut, py::arg("borrower_id"))
        .def("return_book", &Book::returnBook)
        .def("to_string", &Book::toString)
        .def("to_file_format", &Book::toFileFormat)
        .def("from_file_format", &Book::fromFileFormat, py::arg("line"))
        .def("__repr__", [](const Book& book) { return book.toString(); });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("name"), py::arg("user_id"))
        .def("get_name", &User::getName)
        .def("get_user_id", &User::getUserId)
        .def("get_borrowed_books", &User::getBorrowedBooks)
        .def("set_name", &User::setName, py::arg("name"))
        .def("set_user_id", &User::setUserId, py::arg("user_id"))
        .def("borrow_book", &User::borrowBook, py::arg("isbn"))
        .def("return_book", &User::returnBook, py::arg("isbn"))
        .def("has_borrowed_book", &User::hasBorrowedBook, py::arg("isbn"))
        .def("get_number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString)
        .def("to_file_format", &User::toFileFormat)
        .def("from_file_format", &User::fromFileFormat, py::arg("line"))
        .def("__repr__", [](const User& user) { return user.toString(); });

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        // Livres
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("find_book_by_isbn",
             [](Library& library, const std::string& isbn) {
                 return copyBook(library.findBookByISBN(isbn));
             },
             py::arg("isbn"))
        .def("search_books_by_title",
             [](Library& library, const std::string& title) {
                 return copyBooks(library.searchBooksByTitle(title));
             },
             py::arg("title"))
        .def("search_books_by_author",
             [](Library& library, const std::string& author) {
                 return copyBooks(library.searchBooksByAuthor(author));
             },
             py::arg("author"))
        .def("get_available_books",
             [](Library& library) {
                 return copyBooks(library.getAvailableBooks());
             })
        .def("get_all_books",
             [](Library& library) {
                 return copyBooks(library.getAllBooks());
             })
        // Utilisateurs
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("find_user_by_id",
             [](Library& library, const std::string& user_id) {
                 return copyUser(library.findUserById(user_id));
             },
             py::arg("user_id"))
        .def("get_all_users",
             [](Library& library) {
                 return copyUsers(library.getAllUsers());
             })
        // Operations
        .def("check_out_book", &Library::checkOutBook,
             py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        // Statistiques
        .def("get_total_books", &Library::getTotalBooks)
        .def("get_available_book_count", &Library::getAvailableBookCount)
        .def("get_checked_out_book_count", &Library::getCheckedOutBookCount)
        .def("get_total_users",
             [](Library& library) {
                 return static_cast<int>(library.getAllUsers().size());
             })
        // Reinitialisation
        .def("clear", &Library::clear);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("save_library_data", &FileManager::saveLibraryData, py::arg("library"))
        .def("load_library_data", &FileManager::loadLibraryData, py::arg("library"))
        .def("save_books_to_file", &FileManager::saveBooksToFile, py::arg("library"))
        .def("save_users_to_file", &FileManager::saveUsersToFile, py::arg("library"))
        .def("load_books_from_file", &FileManager::loadBooksFromFile, py::arg("library"))
        .def("load_users_from_file", &FileManager::loadUsersFromFile, py::arg("library"))
        .def("file_exists", &FileManager::fileExists, py::arg("filename"))
        .def("create_backup", &FileManager::createBackup);
}
