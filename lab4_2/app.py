

import tkinter as tk
from tkinter import ttk, messagebox
import math

# Загрузка бэкендов

BACKENDS: dict[str, object] = {}

# Python-реализация — всегда доступна
from circular_list import CircularLinkedList
BACKENDS["Python"] = CircularLinkedList

# C++ (динамические структуры)
try:
    from cpp_dyn_wrapper import CppDynList
    BACKENDS["C++ (динамические структуры)"] = CppDynList
except Exception as e:
    print(f"[warn] C++ dyn недоступен: {e}")

# C++ (STL)
try:
    from cpp_stl_wrapper import CppSTLList
    BACKENDS["C++ (STL)"] = CppSTLList
except Exception as e:
    print(f"[warn] C++ STL недоступен: {e}")

# Цветовая схема
BG        = "#1e1e2e"
SURFACE   = "#313244"
ACCENT    = "#89b4fa"   # синий
GREEN     = "#a6e3a1"
RED       = "#f38ba8"
TEXT      = "#cdd6f4"
SUBTEXT   = "#6c7086"
NODE_FILL = "#89dceb"
NODE_LINE = "#74c7ec"
NODE_TEXT = "#1e1e2e"
ARROW_CLR = "#fab387"



class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Кольцевой односвязный список — Лаб. 4.2")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.minsize(820, 560)

        # Текущий бэкенд
        self._backend_name = tk.StringVar(value=list(BACKENDS)[0])
        self._list = list(BACKENDS.values())[0]()

        self._build_ui()
        self._refresh()

    #  Построение интерфейса

    def _build_ui(self):
        # Верхняя панель — выбор бэкенда
        top = tk.Frame(self, bg=BG, pady=6)
        top.pack(fill="x", padx=16)

        tk.Label(top, text="Бэкенд:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10)).pack(side="left")
        for name in BACKENDS:
            tk.Radiobutton(
                top, text=name, variable=self._backend_name, value=name,
                command=self._switch_backend,
                bg=BG, fg=TEXT, selectcolor=SURFACE,
                activebackground=BG, activeforeground=ACCENT,
                font=("Consolas", 10)
            ).pack(side="left", padx=8)

        # Канвас для визуализации + горизонтальный скроллбар
        canvas_frame = tk.Frame(self, bg=BG)
        canvas_frame.pack(fill="x", padx=16, pady=(4, 0))

        self._canvas = tk.Canvas(canvas_frame, bg=BG, highlightthickness=0,
                                 height=180, scrollregion=(0, 0, 0, 180))
        self._scrollbar = tk.Scrollbar(canvas_frame, orient="horizontal",
                                       command=self._canvas.xview,
                                       bg=SURFACE, troughcolor=BG)
        self._canvas.configure(xscrollcommand=self._scrollbar.set)

        self._scrollbar.pack(side="bottom", fill="x")
        self._canvas.pack(side="top", fill="x")

        # Статус
        self._status_var = tk.StringVar(value="Список пуст.")
        tk.Label(self, textvariable=self._status_var,
                 bg=BG, fg=GREEN, font=("Consolas", 10), anchor="w",
                 wraplength=760).pack(fill="x", padx=20)

        # Сепаратор
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=16, pady=6)

        # Панель операций
        ops = tk.Frame(self, bg=BG)
        ops.pack(fill="both", expand=True, padx=16, pady=4)

        self._build_ops(ops)

    def _build_ops(self, parent):
        # Сетка 3×2 операций
        ops = [
            ("Вставить элемент",        self._op_insert),
            ("Получить по позиции",     self._op_get),
            ("Удалить по позиции",      self._op_delete),
            ("Заполнить случайно",       self._op_fill),
            ("Очистить список",          self._op_clear),
        ]

        self._entries: dict[str, tk.Entry] = {}

        # Вставка
        row0 = tk.Frame(parent, bg=BG)
        row0.grid(row=0, column=0, sticky="w", pady=3)
        tk.Label(row0, text="Позиция:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10), width=10, anchor="e").pack(side="left")
        e_ins_pos = self._entry(row0, "ins_pos", width=5)
        tk.Label(row0, text="Значение:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10)).pack(side="left", padx=(10,0))
        e_ins_val = self._entry(row0, "ins_val", width=7)
        self._btn(row0, "Вставить", self._op_insert)

        #Получить
        row1 = tk.Frame(parent, bg=BG)
        row1.grid(row=1, column=0, sticky="w", pady=3)
        tk.Label(row1, text="Позиция:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10), width=10, anchor="e").pack(side="left")
        self._entry(row1, "get_pos", width=5)
        self._btn(row1, "Получить", self._op_get)

        #  Удалить
        row2 = tk.Frame(parent, bg=BG)
        row2.grid(row=2, column=0, sticky="w", pady=3)
        tk.Label(row2, text="Позиция:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10), width=10, anchor="e").pack(side="left")
        self._entry(row2, "del_pos", width=5)
        self._btn(row2, "Удалить", self._op_delete)

        #  Заполнить
        row3 = tk.Frame(parent, bg=BG)
        row3.grid(row=3, column=0, sticky="w", pady=3)
        tk.Label(row3, text="Кол-во:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10), width=10, anchor="e").pack(side="left")
        self._entry(row3, "fill_n", width=4)
        tk.Label(row3, text="Мин:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10)).pack(side="left", padx=(10,0))
        self._entry(row3, "fill_lo", width=5)
        tk.Label(row3, text="Макс:", bg=BG, fg=SUBTEXT,
                 font=("Consolas", 10)).pack(side="left", padx=(6,0))
        self._entry(row3, "fill_hi", width=5)
        self._btn(row3, "Заполнить", self._op_fill)

        #  Очистить
        row4 = tk.Frame(parent, bg=BG)
        row4.grid(row=4, column=0, sticky="w", pady=3)
        tk.Label(row4, text="", bg=BG, width=10).pack(side="left")
        self._btn(row4, "Очистить список", self._op_clear, color=RED)

        parent.columnconfigure(0, weight=1)

    #  Вспомогательные виджеты

    def _entry(self, parent, key, width=7) -> tk.Entry:
        e = tk.Entry(parent, width=width, bg=SURFACE, fg=TEXT,
                     insertbackground=TEXT, relief="flat",
                     font=("Consolas", 11))
        e.pack(side="left", padx=3)
        self._entries[key] = e
        return e

    def _btn(self, parent, text, cmd, color=ACCENT):
        tk.Button(
            parent, text=text, command=cmd,
            bg=SURFACE, fg=color, activebackground=SURFACE,
            activeforeground=color, relief="flat",
            font=("Consolas", 10), padx=10, pady=3,
            cursor="hand2"
        ).pack(side="left", padx=(8, 0))

    #  Переключение бэкенда

    def _switch_backend(self):
        items = self._list.to_list()
        name  = self._backend_name.get()
        cls   = BACKENDS[name]
        self._list = cls()
        # Восстанавливаем данные
        for i, v in enumerate(items, start=1):
            self._list.insert(i, v)
        self._set_status(f"Бэкенд переключён на «{name}». Данные сохранены.", GREEN)
        self._refresh()

    # Операции

    def _get_int(self, key, label) -> int | None:
        raw = self._entries[key].get().strip()
        if not raw:
            self._set_status(f"Введите «{label}».", RED)
            return None
        try:
            return int(raw)
        except ValueError:
            self._set_status(f"«{label}» должно быть целым числом.", RED)
            return None

    def _op_insert(self):
        pos = self._get_int("ins_pos", "Позиция")
        val = self._get_int("ins_val", "Значение")
        if pos is None or val is None:
            return
        try:
            self._list.insert(pos, val)
            self._set_status(f"✓ Вставлено {val} на позицию {pos}.", GREEN)
            self._refresh()
        except Exception as e:
            self._set_status(f"Ошибка: {e}", RED)

    def _op_get(self):
        pos = self._get_int("get_pos", "Позиция")
        if pos is None:
            return
        try:
            val = self._list.get(pos)
            self._set_status(f"✓ Элемент на позиции {pos}: {val}.", GREEN)
        except Exception as e:
            self._set_status(f"Ошибка: {e}", RED)

    def _op_delete(self):
        pos = self._get_int("del_pos", "Позиция")
        if pos is None:
            return
        try:
            val = self._list.delete(pos)
            self._set_status(f"✓ Удалён элемент {val} с позиции {pos}.", GREEN)
            self._refresh()
        except Exception as e:
            self._set_status(f"Ошибка: {e}", RED)

    def _op_fill(self):
        n  = self._get_int("fill_n",  "Кол-во")
        lo = self._get_int("fill_lo", "Мин")
        hi = self._get_int("fill_hi", "Макс")
        if None in (n, lo, hi):
            return
        if n <= 0:
            self._set_status("Кол-во должно быть > 0.", RED)
            return
        if lo > hi:
            self._set_status("Мин не может быть больше Макс.", RED)
            return
        try:
            self._list.fill_random(n, lo, hi)
            self._set_status(f"✓ Добавлено {n} случайных элементов [{lo}, {hi}].", GREEN)
            self._refresh()
        except Exception as e:
            self._set_status(f"Ошибка: {e}", RED)

    def _op_clear(self):
        self._list.clear()
        self._set_status("Список очищен.", SUBTEXT)
        self._refresh()

    #  Статус

    def _set_status(self, msg, color=GREEN):
        self._status_var.set(msg)
        for w in self.winfo_children():
            if isinstance(w, tk.Label) and w.cget("textvariable") == str(self._status_var):
                w.configure(fg=color)
                break
        # Ищем через все дочерние
        self._color_status_label(self, color)

    def _color_status_label(self, parent, color):
        for w in parent.winfo_children():
            if isinstance(w, tk.Label):
                try:
                    if str(w.cget("textvariable")) and \
                       self._status_var.get() in w.cget("textvariable"):
                        w.configure(fg=color)
                except Exception:
                    pass
            self._color_status_label(w, color)

    #  Визуализация

    def _refresh(self):
        self._draw_list(self._list.to_list())

    def _draw_list(self, items: list[int]):
        c = self._canvas
        c.delete("all")
        n_items = len(items)
        node_w, arrow_w = 54, 28
        total_content_w = max(800, n_items * (node_w + arrow_w) + 100)
        c.configure(scrollregion=(0, 0, total_content_w, 180))
        w = total_content_w
        h = 180
        c.configure(height=h)

        if not items:
            c.create_text(w // 2, h // 2, text="[ список пуст ]",
                          fill=SUBTEXT, font=("Consolas", 13))
            return

        n = len(items)
        MAX_VISIBLE = 100
        items_display = items[:MAX_VISIBLE]
        truncated     = n > MAX_VISIBLE

        nd = len(items_display)
        node_w, node_h = 54, 34
        arrow_w        = 28
        cell_w         = node_w + arrow_w
        total_w        = nd * cell_w + (arrow_w if not truncated else 40)
        x0             = max(12, (w - total_w) // 2)
        cy             = h // 2

        centers = []
        for i, val in enumerate(items_display):
            nx = x0 + i * cell_w
            ny = cy - node_h // 2
            # Тень
            c.create_rectangle(nx+3, ny+3, nx+node_w+3, ny+node_h+3,
                                fill="#11111b", outline="")
            # Прямоугольник узла
            c.create_rectangle(nx, ny, nx+node_w, ny+node_h,
                                fill=NODE_FILL, outline=NODE_LINE, width=2)
            # Позиция (маленькая)
            c.create_text(nx + node_w // 2, ny - 10,
                          text=f"[{i+1}]", fill=SUBTEXT, font=("Consolas", 8))
            # Значение
            c.create_text(nx + node_w // 2, cy,
                          text=str(val), fill=NODE_TEXT, font=("Consolas", 11, "bold"))
            centers.append((nx, ny, nx+node_w, ny+node_h, nx+node_w//2, cy))

        # Стрелки вперёд
        for i in range(nd - 1):
            ax = centers[i][2]   # правый край
            bx = centers[i+1][0] # левый край следующего
            mx = (ax + bx) // 2
            c.create_line(ax, cy, bx, cy, fill=ARROW_CLR, width=2, arrow="last",
                          arrowshape=(8, 10, 4))

        # Обратная стрелка (кольцо): последний → первый
        if not truncated and nd > 1:
            lx2 = centers[-1][2]  # правый край последнего
            fx  = centers[0][0]   # левый край первого
            arc_y = cy + 42
            c.create_line(lx2, cy, lx2+14, cy, fill=ARROW_CLR, width=2)
            c.create_line(lx2+14, cy, lx2+14, arc_y,
                          fill=ARROW_CLR, width=2)
            c.create_line(lx2+14, arc_y, fx-14, arc_y,
                          fill=ARROW_CLR, width=2)
            c.create_line(fx-14, arc_y, fx-14, cy,
                          fill=ARROW_CLR, width=2)
            c.create_line(fx-14, cy, fx, cy, fill=ARROW_CLR, width=2,
                          arrow="last", arrowshape=(8, 10, 4))
            c.create_text((lx2 + fx) // 2, arc_y + 12,
                          text="↩ кольцо", fill=ARROW_CLR, font=("Consolas", 8))
        elif nd == 1:
            # Самозацикленный узел
            nx, ny = centers[0][0], centers[0][1]
            c.create_arc(nx + node_w//2 - 18, ny + node_h, nx + node_w//2 + 18, ny + node_h + 36,
                         start=0, extent=270, style="arc",
                         outline=ARROW_CLR, width=2)

        # Метка "...+N" если обрезано
        if truncated:
            tx = centers[-1][2] + 14
            c.create_text(tx, cy, text=f"…+{n - MAX_VISIBLE}",
                          fill=SUBTEXT, font=("Consolas", 10), anchor="w")

        # Счётчик
        c.create_text(w - 8, 10,
                      text=f"n = {n}", fill=SUBTEXT,
                      font=("Consolas", 9), anchor="ne")



if __name__ == "__main__":
    app = App()
    app.mainloop()
