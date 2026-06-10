
import ctypes
import os
import sys

# Ищем .so/.dll рядом с этим файлом
_HERE = os.path.dirname(os.path.abspath(__file__))
if sys.platform.startswith("win"):
    _LIB_NAME = "circular_list_dyn.dll"
else:
    _LIB_NAME = "circular_list_dyn.so"

_LIB_PATH = os.path.join(_HERE, "circular_list_cpp", _LIB_NAME)


def _load_lib():
    lib = ctypes.CDLL(_LIB_PATH)

    # clist_create() -> void*
    lib.clist_create.restype  = ctypes.c_void_p
    lib.clist_create.argtypes = []

    # clist_destroy(void*)
    lib.clist_destroy.restype  = None
    lib.clist_destroy.argtypes = [ctypes.c_void_p]

    # clist_size(void*) -> int
    lib.clist_size.restype  = ctypes.c_int
    lib.clist_size.argtypes = [ctypes.c_void_p]

    # clist_insert(void*, int pos, int value) -> int
    lib.clist_insert.restype  = ctypes.c_int
    lib.clist_insert.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]

    # clist_get(void*, int pos) -> int
    lib.clist_get.restype  = ctypes.c_int
    lib.clist_get.argtypes = [ctypes.c_void_p, ctypes.c_int]

    # clist_delete(void*, int pos) -> int
    lib.clist_delete.restype  = ctypes.c_int
    lib.clist_delete.argtypes = [ctypes.c_void_p, ctypes.c_int]

    # clist_clear(void*)
    lib.clist_clear.restype  = None
    lib.clist_clear.argtypes = [ctypes.c_void_p]

    # clist_to_array(void*, int* buf, int buf_size) -> int
    lib.clist_to_array.restype  = ctypes.c_int
    lib.clist_to_array.argtypes = [ctypes.c_void_p,
                                    ctypes.POINTER(ctypes.c_int),
                                    ctypes.c_int]
    return lib


_INT_MIN = -2147483648   # признак ошибки из C++


class CppDynList:
    """Кольцевой список на C++ (динамические структуры), обёртка ctypes."""

    def __init__(self):
        self._lib = _load_lib()
        self._ptr = self._lib.clist_create()
        if not self._ptr:
            raise RuntimeError("Не удалось создать C++ список")

    def __del__(self):
        if hasattr(self, "_lib") and hasattr(self, "_ptr") and self._ptr:
            self._lib.clist_destroy(self._ptr)
            self._ptr = None

    # ------------------------------------------------------------------ #

    def clear(self) -> None:
        self._lib.clist_clear(self._ptr)

    def insert(self, pos: int, value: int) -> None:
        rc = self._lib.clist_insert(self._ptr, pos, value)
        if rc != 0:
            raise RuntimeError("Ошибка вставки (C++)")

    def get(self, pos: int) -> int:
        val = self._lib.clist_get(self._ptr, pos)
        if val == _INT_MIN:
            size = self._lib.clist_size(self._ptr)
            if size == 0:
                raise IndexError("Список пуст")
            raise IndexError(f"Позиция {pos} вне диапазона [1, {size}]")
        return val

    def delete(self, pos: int) -> int:
        val = self._lib.clist_delete(self._ptr, pos)
        if val == _INT_MIN:
            size = self._lib.clist_size(self._ptr)
            if size == 0:
                raise IndexError("Список пуст")
            raise IndexError(f"Позиция {pos} вне диапазона [1, {size}]")
        return val

    def to_list(self) -> list[int]:
        sz = self._lib.clist_size(self._ptr)
        if sz == 0:
            return []
        buf = (ctypes.c_int * sz)()
        n   = self._lib.clist_to_array(self._ptr, buf, sz)
        return list(buf[:n])

    def fill_random(self, n: int, lo: int, hi: int) -> None:
        import random
        sz = self._lib.clist_size(self._ptr)
        for _ in range(n):
            sz += 1
            self.insert(sz, random.randint(lo, hi))
