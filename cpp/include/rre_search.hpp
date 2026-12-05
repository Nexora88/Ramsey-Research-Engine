#pragma once
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

struct RreSearchResult {
    std::string status;
    std::vector<std::pair<int, int>> red_edges;
    std::uint64_t decision_nodes;
    std::uint64_t pruned_branches;
    bool symmetry_breaking;
};

RreSearchResult search_r55_candidate(
    int vertices, std::uint64_t node_limit, bool symmetry_breaking);
