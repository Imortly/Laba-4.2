import sys
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_CPP_DIR = os.path.join(_HERE, "circular_list_cpp")
if _CPP_DIR not in sys.path:
    sys.path.insert(0, _CPP_DIR)

import circular_list_stl as _mod


class CppSTLList:
    def __init__(self):
        self._lst = _mod.CircularListSTL()

    def clear(self):
        self._lst.clear()

    def insert(self, pos, value):
        self._lst.insert(pos, value)

    def get(self, pos):
        try:
            return self._lst.get(pos)
        except Exception as e:
            raise IndexError(str(e))

    def delete(self, pos):
        try:
            return self._lst.delete_at(pos)
        except Exception as e:
            raise IndexError(str(e))

    def to_list(self):
        return list(self._lst.to_list())

    def fill_random(self, n, lo, hi):
        self._lst.fill_random(n, lo, hi)