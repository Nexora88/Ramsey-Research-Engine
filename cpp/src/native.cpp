#include "rre_clique.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <bit>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

namespace py = pybind11;

static bool search(const std::vector<std::uint64_t>& rows, int k,
                   std::vector<int>& chosen, std::uint64_t candidates,
                   std::vector<int>& answer) {
    if (static_cast<int>(chosen.size()) == k) {
        answer = chosen;
        return true;
    }
    if (std::popcount(candidates) < k - static_cast<int>(chosen.size()))
        return false;
    while (candidates) {
        const auto bit = candidates & (~candidates + 1);
        candidates ^= bit;
        const int v = static_cast<int>(std::countr_zero(bit));
        chosen.push_back(v);
        if (search(rows, k, chosen, candidates & rows[static_cast<std::size_t>(v)], answer))
            return true;
        chosen.pop_back();
    }
    return false;
}

std::optional<std::vector<int>> find_k_clique(
    const std::vector<std::uint64_t>& adjacency, int k) {
    if (adjacency.size() > 64 || k < 1)
        throw std::invalid_argument("unsupported graph size or clique size");
    std::vector<int> chosen, answer;
    const std::uint64_t candidates = adjacency.size() == 64
        ? ~std::uint64_t{0}
        : ((std::uint64_t{1} << adjacency.size()) - 1);
    if (search(adjacency, k, chosen, candidates, answer)) return answer;
    return std::nullopt;
}

PYBIND11_MODULE(_native, m) {
    m.doc() = "RRE C++20 bitset clique verifier";
    m.def("find_k5", [](const std::vector<std::uint64_t>& rows) -> py::object {
        auto result = find_k_clique(rows, 5);
        if (!result) return py::none();
        return py::cast(*result);
    });
}
