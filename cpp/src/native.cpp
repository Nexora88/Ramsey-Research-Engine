#include "rre_clique.hpp"
#include "rre_search.hpp"
#include "rre_local_search.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <bit>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <string>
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
    m.doc() = "RRE C++20 bitset verifier, DFS and local-search backend";
    m.def("search_r55_candidate", [](int vertices, std::uint64_t node_limit,
                                       bool symmetry_breaking) {
        const auto result = search_r55_candidate(vertices, node_limit, symmetry_breaking);
        py::dict payload;
        payload["status"] = result.status;
        payload["red_edges"] = result.red_edges;
        payload["decision_nodes"] = result.decision_nodes;
        payload["pruned_branches"] = result.pruned_branches;
        payload["symmetry_breaking"] = result.symmetry_breaking;
        return payload;
    });
    m.def("find_k5", [](const std::vector<std::uint64_t>& rows) -> py::object {
        auto result = find_k_clique(rows, 5);
        if (!result) return py::none();
        return py::cast(*result);
    });
    m.def("find_monochromatic_k5", [](const std::vector<std::uint64_t>& rows) -> py::object {
        const auto red = find_k_clique(rows, 5);
        if (red) return py::make_tuple("red", *red);
        if (rows.size() > 64) throw std::invalid_argument("graph size exceeds 64 vertices");
        const std::uint64_t mask = rows.size() == 64
            ? ~std::uint64_t{0}
            : ((std::uint64_t{1} << rows.size()) - 1);
        std::vector<std::uint64_t> complement;
        complement.reserve(rows.size());
        for (std::size_t i = 0; i < rows.size(); ++i)
            complement.push_back((~rows[i]) & mask & ~(std::uint64_t{1} << i));
        const auto blue = find_k_clique(complement, 5);
        if (blue) return py::make_tuple("blue", *blue);
        return py::none();
    });
    m.def("count_monochromatic_k5", &count_monochromatic_k5);
    m.def("edge_flip_delta_k5", &edge_flip_delta_k5);
    m.def("simulated_annealing_k5", [](
        int vertices, const std::vector<std::pair<int, int>>& red_edges,
        std::uint64_t iterations, std::uint64_t seed,
        double initial_temperature, double cooling_rate) {
        const auto result = simulated_annealing_k5(
            vertices, red_edges, iterations, seed, initial_temperature, cooling_rate);
        py::dict payload;
        payload["status"] = result.status;
        payload["initial_energy"] = result.initial_energy;
        payload["best_energy"] = result.best_energy;
        payload["iterations_run"] = result.iterations_run;
        payload["best_red_edges"] = result.best_red_edges;
        return payload;
    });
}
