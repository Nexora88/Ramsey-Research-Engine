#include "rre_local_search.hpp"

#include <bit>
#include <cmath>
#include <random>
#include <stdexcept>
#include <string>

namespace {
using Mask = std::uint64_t;

Mask vertex_mask(int vertices) {
    if (vertices < 0 || vertices > 64)
        throw std::invalid_argument("local search supports 0..64 vertices");
    return vertices == 64 ? ~Mask{0} : ((Mask{1} << vertices) - 1);
}

std::vector<Mask> make_red_rows(
    int vertices, const std::vector<std::pair<int, int>>& red_edges) {
    const Mask valid = vertex_mask(vertices);
    (void)valid;
    std::vector<Mask> rows(static_cast<std::size_t>(vertices), 0);
    for (const auto& [u, v] : red_edges) {
        if (u < 0 || v < 0 || u >= vertices || v >= vertices || u == v)
            throw std::invalid_argument("red edge endpoint is invalid");
        const Mask bit_u = Mask{1} << u;
        const Mask bit_v = Mask{1} << v;
        if (rows[static_cast<std::size_t>(u)] & bit_v)
            throw std::invalid_argument("duplicate red edge");
        rows[static_cast<std::size_t>(u)] |= bit_v;
        rows[static_cast<std::size_t>(v)] |= bit_u;
    }
    return rows;
}

std::vector<Mask> complement_rows(const std::vector<Mask>& red, int vertices) {
    const Mask valid = vertex_mask(vertices);
    std::vector<Mask> blue;
    blue.reserve(red.size());
    for (int u = 0; u < vertices; ++u)
        blue.push_back((~red[static_cast<std::size_t>(u)]) & valid & ~(Mask{1} << u));
    return blue;
}

Mask greater_than(int vertex, int vertices) {
    if (vertex >= vertices - 1) return 0;
    return vertex == 62 ? (Mask{1} << 63)
                        : (~Mask{0} << (vertex + 1)) & vertex_mask(vertices);
}

std::uint64_t count_k5(const std::vector<Mask>& rows, int vertices) {
    std::uint64_t total = 0;
    for (int a = 0; a < vertices - 4; ++a) {
        Mask bs = rows[static_cast<std::size_t>(a)] & greater_than(a, vertices);
        while (bs) {
            const Mask bit_b = bs & (~bs + 1);
            bs ^= bit_b;
            const int b = static_cast<int>(std::countr_zero(bit_b));
            Mask cs = rows[static_cast<std::size_t>(b)] & bs & greater_than(b, vertices);
            while (cs) {
                const Mask bit_c = cs & (~cs + 1);
                cs ^= bit_c;
                const int c = static_cast<int>(std::countr_zero(bit_c));
                Mask ds = rows[static_cast<std::size_t>(c)] & cs & greater_than(c, vertices);
                while (ds) {
                    const Mask bit_d = ds & (~ds + 1);
                    ds ^= bit_d;
                    const int d = static_cast<int>(std::countr_zero(bit_d));
                    const Mask es = rows[static_cast<std::size_t>(d)] & ds
                        & greater_than(d, vertices);
                    total += static_cast<std::uint64_t>(std::popcount(es));
                }
            }
        }
    }
    return total;
}

std::uint64_t count_induced_triangles(
    Mask candidates, const std::vector<Mask>& rows, int vertices) {
    std::uint64_t total = 0;
    Mask scan_a = candidates;
    while (scan_a) {
        const Mask bit_a = scan_a & (~scan_a + 1);
        scan_a ^= bit_a;
        const int a = static_cast<int>(std::countr_zero(bit_a));
        Mask scan_b = rows[static_cast<std::size_t>(a)] & candidates
            & greater_than(a, vertices);
        while (scan_b) {
            const Mask bit_b = scan_b & (~scan_b + 1);
            scan_b ^= bit_b;
            const int b = static_cast<int>(std::countr_zero(bit_b));
            const Mask later = rows[static_cast<std::size_t>(a)]
                & rows[static_cast<std::size_t>(b)]
                & candidates & greater_than(b, vertices);
            total += static_cast<std::uint64_t>(std::popcount(later));
        }
    }
    return total;
}

std::uint64_t k5_through_edge(
    const std::vector<Mask>& rows, int u, int v, int vertices) {
    const Mask common = rows[static_cast<std::size_t>(u)]
        & rows[static_cast<std::size_t>(v)];
    return count_induced_triangles(common, rows, vertices);
}

std::vector<std::pair<int, int>> extract_red_edges(
    const std::vector<Mask>& rows, int vertices) {
    std::vector<std::pair<int, int>> edges;
    for (int u = 0; u < vertices; ++u)
        for (int v = u + 1; v < vertices; ++v)
            if (rows[static_cast<std::size_t>(u)] & (Mask{1} << v))
                edges.emplace_back(u, v);
    return edges;
}

void flip_edge(std::vector<Mask>& red, std::vector<Mask>& blue, int u, int v) {
    const Mask bit_u = Mask{1} << u;
    const Mask bit_v = Mask{1} << v;
    red[static_cast<std::size_t>(u)] ^= bit_v;
    red[static_cast<std::size_t>(v)] ^= bit_u;
    blue[static_cast<std::size_t>(u)] ^= bit_v;
    blue[static_cast<std::size_t>(v)] ^= bit_u;
}
}  // namespace

std::uint64_t count_monochromatic_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges) {
    auto red = make_red_rows(vertices, red_edges);
    auto blue = complement_rows(red, vertices);
    return count_k5(red, vertices) + count_k5(blue, vertices);
}

std::int64_t edge_flip_delta_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges,
    int u, int v) {
    if (u < 0 || v < 0 || u >= vertices || v >= vertices || u == v)
        throw std::invalid_argument("edge endpoints are invalid");
    auto red = make_red_rows(vertices, red_edges);
    auto blue = complement_rows(red, vertices);
    const bool currently_red =
        (red[static_cast<std::size_t>(u)] & (Mask{1} << v)) != 0;
    const auto old_count = currently_red
        ? k5_through_edge(red, u, v, vertices)
        : k5_through_edge(blue, u, v, vertices);
    const auto new_count = currently_red
        ? k5_through_edge(blue, u, v, vertices)
        : k5_through_edge(red, u, v, vertices);
    return static_cast<std::int64_t>(new_count)
        - static_cast<std::int64_t>(old_count);
}

RreLocalSearchResult simulated_annealing_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges,
    std::uint64_t iterations, std::uint64_t seed,
    double initial_temperature, double cooling_rate) {
    if (vertices < 0 || vertices > 64)
        throw std::invalid_argument("local search supports 0..64 vertices");
    if (initial_temperature <= 0.0 || !std::isfinite(initial_temperature))
        throw std::invalid_argument("initial_temperature must be finite and positive");
    if (cooling_rate <= 0.0 || cooling_rate > 1.0 || !std::isfinite(cooling_rate))
        throw std::invalid_argument("cooling_rate must be in (0, 1]");
    auto red = make_red_rows(vertices, red_edges);
    auto blue = complement_rows(red, vertices);
    const auto initial_energy = count_k5(red, vertices) + count_k5(blue, vertices);
    auto current_energy = initial_energy;
    auto best_energy = initial_energy;
    auto best_rows = red;

    std::vector<std::pair<int, int>> pairs;
    pairs.reserve(static_cast<std::size_t>(vertices * (vertices - 1) / 2));
    for (int u = 0; u < vertices; ++u)
        for (int v = u + 1; v < vertices; ++v)
            pairs.emplace_back(u, v);

    std::mt19937_64 rng(seed);
    if (pairs.empty() || initial_energy == 0 || iterations == 0) {
        return {initial_energy == 0 ? "witness_found" : "completed_without_witness",
                initial_energy, best_energy, 0, extract_red_edges(best_rows, vertices)};
    }
    std::uniform_int_distribution<std::size_t> choose_edge(0, pairs.size() - 1);
    std::uniform_real_distribution<double> unit(0.0, 1.0);
    std::uint64_t completed = 0;

    for (; completed < iterations; ++completed) {
        const auto [u, v] = pairs[choose_edge(rng)];
        const bool currently_red =
            (red[static_cast<std::size_t>(u)] & (Mask{1} << v)) != 0;
        const auto old_count = currently_red
            ? k5_through_edge(red, u, v, vertices)
            : k5_through_edge(blue, u, v, vertices);
        const auto new_count = currently_red
            ? k5_through_edge(blue, u, v, vertices)
            : k5_through_edge(red, u, v, vertices);
        const auto delta = static_cast<std::int64_t>(new_count)
            - static_cast<std::int64_t>(old_count);
        const double temperature = initial_temperature
            * std::pow(cooling_rate, static_cast<double>(completed));
        const bool accept = delta <= 0
            || unit(rng) < std::exp(-static_cast<double>(delta) / temperature);
        if (!accept) continue;

        flip_edge(red, blue, u, v);
        current_energy = static_cast<std::uint64_t>(
            static_cast<std::int64_t>(current_energy) + delta);
        if (current_energy < best_energy) {
            best_energy = current_energy;
            best_rows = red;
        }
        if (best_energy == 0) {
            ++completed;
            break;
        }
    }

    return {best_energy == 0 ? "witness_found" : "completed_without_witness",
            initial_energy, best_energy, completed,
            extract_red_edges(best_rows, vertices)};
}
