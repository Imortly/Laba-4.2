#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <list>
#include <stdexcept>
#include <string>
#include <random>

namespace py = pybind11;

class CircularListSTL {
public:
    void insert(int pos, int value) {
        int sz = (int)data_.size();
        if (pos < 1)    pos = 1;
        if (pos > sz+1) pos = sz + 1;
        auto it = data_.begin();
        std::advance(it, pos - 1);
        data_.insert(it, value);
    }

    int get(int pos) const {
        check_bounds(pos);
        auto it = data_.begin();
        std::advance(it, pos - 1);
        return *it;
    }

    int delete_at(int pos) {
        check_bounds(pos);
        auto it = data_.begin();
        std::advance(it, pos - 1);
        int val = *it;
        data_.erase(it);
        return val;
    }

    void clear() { data_.clear(); }

    int size() const { return (int)data_.size(); }

    std::list<int> to_list() const { return data_; }

    void fill_random(int n, int lo, int hi) {
        if (lo > hi) throw std::invalid_argument("lo больше hi");
        std::mt19937 rng(std::random_device{}());
        std::uniform_int_distribution<int> dist(lo, hi);
        for (int i = 0; i < n; ++i) data_.push_back(dist(rng));
    }

private:
    std::list<int> data_;

    void check_bounds(int pos) const {
        int sz = (int)data_.size();
        if (sz == 0) throw std::out_of_range("Список пуст");
        if (pos < 1 || pos > sz)
            throw std::out_of_range("Позиция " + std::to_string(pos) +
                " вне диапазона [1, " + std::to_string(sz) + "]");
    }
};

PYBIND11_MODULE(circular_list_stl, m) {
    m.doc() = "Кольцевой список на STL через pybind11";
    py::class_<CircularListSTL>(m, "CircularListSTL")
        .def(py::init<>())
        .def("insert",      &CircularListSTL::insert)
        .def("get",         &CircularListSTL::get)
        .def("delete_at",   &CircularListSTL::delete_at)
        .def("clear",       &CircularListSTL::clear)
        .def("size",        &CircularListSTL::size)
        .def("to_list",     &CircularListSTL::to_list)
        .def("fill_random", &CircularListSTL::fill_random);
}