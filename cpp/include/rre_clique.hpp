#pragma once
#include <cstdint>
#include <optional>
#include <vector>

std::optional<std::vector<int>> find_k_clique(
    const std::vector<std::uint64_t>& adjacency, int k);
