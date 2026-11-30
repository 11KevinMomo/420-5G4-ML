cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

# Specifie qu'on veut la version C++17 du langage
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

# Bibliotheque partagee entre le CLI et le module Python
add_library(bibliotheque_core STATIC
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
)

target_include_directories(bibliotheque_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})

set_target_properties(bibliotheque_core PROPERTIES
    POSITION_INDEPENDENT_CODE ON
)

# flag pour tous les warnings possible
if(MSVC)
    target_compile_options(bibliotheque_core PRIVATE /W4)
else()
    target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)
endif()

# CLI existant (temporaire, retire a l'etape 3)
add_executable(${PROJECT_NAME} main.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE bibliotheque_core)

if(MSVC)
    target_compile_options(${PROJECT_NAME} PRIVATE /W4)
else()
    target_compile_options(${PROJECT_NAME} PRIVATE -Wall -Wextra -Wpedantic)
endif()

# Module Python (pybind11)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(bibliotheque_native bindings.cpp)
target_link_libraries(bibliotheque_native PRIVATE bibliotheque_core)

# Sortie dans build/python pour que les tests/scripts y ajoutent simplement sys.path
set_target_properties(bibliotheque_native PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/python
)
