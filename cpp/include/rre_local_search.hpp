#pragma once
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

struct RreLocalSearchResult {
    std::string status;
    std::uint64_t initial_energy;
    std::uint64_t best_energy;
    std::uint64_t iterations_run;
    std::vector<std::pair<int, int>> best_red_edges;
};

std::uint64_t count_monochromatic_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges);
std::int64_t edge_flip_delta_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges,
    int u, int v);
RreLocalSearchResult simulated_annealing_k5(
    int vertices, const std::vector<std::pair<int, int>>& red_edges,
    std::uint64_t iterations, std::uint64_t seed,
    double initial_temperature, double cooling_rate);
