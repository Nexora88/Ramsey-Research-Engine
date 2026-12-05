#include "rre_search.hpp"

#include <array>
#include <bit>
#include <functional>
#include <stdexcept>
#include <utility>

namespace {
using Mask = std::uint64_t;

bool has_triangle(Mask candidates, const std::vector<Mask>& rows) {
    Mask remaining = candidates;
    while (remaining) {
        const Mask bit = remaining & (~remaining + 1);
        remaining ^= bit;
        const int vertex = static_cast<int>(std::countr_zero(bit));
        const Mask neighbors = rows[static_cast<std::size_t>(vertex)] & candidates;
        Mask scan = neighbors;
        while (scan) {
            const Mask neighbor_bit = scan & (~scan + 1);
            scan ^= neighbor_bit;
            const int neighbor = static_cast<int>(std::countr_zero(neighbor_bit));
            if (rows[static_cast<std::size_t>(neighbor)] & neighbors) return true;
        }
    }
    return false;
}

bool completes_monochromatic_k5(
    const std::vector<Mask>& rows, int u, int v) {
    if (u < 3) return false;
    const Mask common = rows[static_cast<std::size_t>(u)]
        & rows[static_cast<std::size_t>(v)]
        & ((Mask{1} << u) - 1);
    return has_triangle(common, rows);
}
}  // namespace

RreSearchResult search_r55_candidate(
    int vertices, std::uint64_t node_limit, bool symmetry_breaking) {
    if (vertices < 0 || vertices > 64)
        throw std::invalid_argument("native DFS supports 0..64 vertices");
    if (node_limit < 1)
        throw std::invalid_argument("node_limit must be positive");

    std::vector<std::pair<int, int>> pairs;
    pairs.reserve(static_cast<std::size_t>(vertices * (vertices - 1) / 2));
    for (int u = 0; u < vertices; ++u)
        for (int v = u + 1; v < vertices; ++v)
            pairs.emplace_back(u, v);

    std::vector<Mask> red_rows(static_cast<std::size_t>(vertices), 0);
    std::vector<Mask> blue_rows(static_cast<std::size_t>(vertices), 0);
    std::vector<std::pair<int, int>> red_edges;
    std::vector<std::pair<int, int>> solution;
    const std::size_t root_length = vertices > 0
        ? static_cast<std::size_t>(vertices - 1) : 0;
    const std::size_t required_red = (root_length + 1) / 2;
    std::uint64_t decisions = 0;
    std::uint64_t pruned = 0;
    bool budget_hit = false;

    std::function<bool(std::size_t)> visit = [&](std::size_t index) -> bool {
        if (index == pairs.size()) {
            solution = red_edges;
            return true;
        }
        const auto [u, v] = pairs[index];
        std::array<int, 2> colors{0, 1};
        std::size_t color_count = 2;
        if (symmetry_breaking && index < root_length) {
            const std::size_t red_count = std::popcount(red_rows[0]);
            const std::size_t blue_count = std::popcount(blue_rows[0]);
            const std::size_t remaining_after = root_length - index - 1;
            if (index == 0) {
                colors = {0, 0};
                color_count = 1;
            } else if (blue_count > 0) {
                colors = {1, 1};
                color_count = 1;
            } else if (red_count + remaining_after < required_red) {
                colors = {0, 0};
                color_count = 1;
            } else if (red_count >= required_red) {
                colors = {0, 1};
                color_count = 2;
            } else {
                colors = {0, 0};
                color_count = 1;
            }
        }

        for (std::size_t choice = 0; choice < color_count; ++choice) {
            if (decisions >= node_limit) {
                budget_hit = true;
                return false;
            }
            ++decisions;
            const int color = colors[choice];
            auto& rows = color == 0 ? red_rows : blue_rows;
            const Mask bit_u = Mask{1} << v;
            const Mask bit_v = Mask{1} << u;
            rows[static_cast<std::size_t>(u)] |= bit_u;
            rows[static_cast<std::size_t>(v)] |= bit_v;
            if (color == 0) red_edges.emplace_back(u, v);

            const bool conflict = completes_monochromatic_k5(rows, u, v);
            const bool found = conflict ? false : visit(index + 1);
            if (conflict) ++pruned;

            if (color == 0) red_edges.pop_back();
            rows[static_cast<std::size_t>(u)] &= ~bit_u;
            rows[static_cast<std::size_t>(v)] &= ~bit_v;

            if (found) return true;
            if (budget_hit) return false;
        }
        return false;
    };

    const bool found = visit(0);
    return {
        found ? "found" : (budget_hit ? "budget_exhausted" : "exhausted"),
        found ? solution : std::vector<std::pair<int, int>>{},
        decisions, pruned, symmetry_breaking,
    };
}
