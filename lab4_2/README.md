# Лабораторная работа 4.2 — Кольцевой список с GUI (tkinter)

## Структура проекта

```
lab4_2/
├── app.py                        # Главный файл, запускать его
├── circular_list.py              # Модуль: Python-реализация списка
├── cpp_dyn_wrapper.py            # Обёртка C++ (динамические структуры)
├── cpp_stl_wrapper.py            # Обёртка C++ (STL std::list)
└── circular_list_cpp/
    ├── circular_list_dyn.cpp     # C++ исходник (динамические структуры)
    ├── circular_list_stl.cpp     # C++ исходник (STL)
    ├── circular_list_dyn.so      # Скомпилированная библиотека (Linux)
    └── circular_list_stl.so      # Скомпилированная библиотека (Linux)
```

## Компиляция C++ модулей

### Linux / macOS
```bash
cd circular_list_cpp

# Модуль на динамических структурах
g++ -std=c++17 -O2 -shared -fPIC -o circular_list_dyn.so circular_list_dyn.cpp

# Модуль на STL
g++ -std=c++17 -O2 -shared -fPIC -o circular_list_stl.so circular_list_stl.cpp
```

### Windows (MinGW)
```bash
g++ -std=c++17 -O2 -shared -o circular_list_dyn.dll circular_list_dyn.cpp
g++ -std=c++17 -O2 -shared -o circular_list_stl.dll circular_list_stl.cpp
```

## Запуск приложения

```bash
python app.py
```

Требования: **Python 3.10+**, стандартная библиотека tkinter (обычно входит в поставку Python).

## Описание бэкендов

| Бэкенд | Файл | Язык |
|--------|------|------|
| Python | `circular_list.py` | Python (чистая реализация) |
| C++ (динамические структуры) | `circular_list_dyn.cpp` | C++, `struct Node` + `new`/`delete` |
| C++ (STL) | `circular_list_stl.cpp` | C++, `std::list<int>` |

Бэкенд выбирается радио-кнопкой в шапке. При переключении данные сохраняются.

## Операции

| Операция | Описание |
|----------|----------|
| Вставить | Вставить значение на указанную позицию (1-based) |
| Получить | Прочитать элемент по позиции (без удаления) |
| Удалить  | Удалить элемент по позиции |
| Заполнить случайно | Добавить N случайных чисел в диапазоне [Мин, Макс] |
| Очистить | Удалить все элементы |

Все ошибочные операции (пустой список, неверная позиция и т.д.) выводят сообщение в строке статуса — программа не падает.
