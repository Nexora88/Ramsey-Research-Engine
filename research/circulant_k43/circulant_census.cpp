#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>

namespace {
constexpr int N = 43;
// Fix distance 21 to blue: every colour-complement pair has exactly one such representative.
constexpr std::uint32_t MASK_COUNT = 1u << 20;
constexpr std::uint64_t FULL = (1ULL << N) - 1ULL;

struct K4Witness {
    bool found = false;
    std::array<int, 4> vertices{};
};

std::array<std::uint64_t, N> greater_masks() {
    std::array<std::uint64_t, N> out{};
    for (int v = 0; v < N; ++v) {
        out[v] = FULL & ~((1ULL << (v + 1)) - 1ULL);
    }
    return out;
}

K4Witness find_k4(const std::array<std::uint64_t, N>& adj,
                  std::uint64_t neighbourhood,
                  const std::array<std::uint64_t, N>& greater) {
    std::uint64_t as = neighbourhood;
    while (as) {
        const int a = std::countr_zero(as);
        as &= as - 1;
        std::uint64_t bs = neighbourhood & adj[a] & greater[a];
        while (bs) {
            const int b = std::countr_zero(bs);
            bs &= bs - 1;
            std::uint64_t cs = bs & adj[b] & greater[b];
            while (cs) {
                const int c = std::countr_zero(cs);
                cs &= cs - 1;
                const std::uint64_t ds = cs & adj[c] & greater[c];
                if (ds) {
                    const int d = std::countr_zero(ds);
                    return {true, {a, b, c, d}};
                }
            }
        }
    }
    return {};
}

void build_adjacency(std::uint32_t mask,
                     std::array<std::uint64_t, N>& red,
                     std::array<std::uint64_t, N>& blue) {
    red.fill(0);
    blue.fill(0);
    for (int u = 0; u < N; ++u) {
        for (int v = u + 1; v < N; ++v) {
            const int raw = v - u;
            const int distance = raw <= 21 ? raw : N - raw;
            const bool is_red = distance <= 20 && ((mask >> (distance - 1)) & 1u);
            const auto bu = 1ULL << u;
            const auto bv = 1ULL << v;
            if (is_red) {
                red[u] |= bv;
                red[v] |= bu;
            } else {
                blue[u] |= bv;
                blue[v] |= bu;
            }
        }
    }
}
}  // namespace

int main(int argc, char** argv) {
    const std::string output = argc > 1 ? argv[1] : "circulant-witnesses.csv";
    const std::string summary = argc > 2 ? argv[2] : "circulant-summary.json";
    const auto start = std::chrono::steady_clock::now();
    const auto greater = greater_masks();

    std::ofstream out(output);
    if (!out) {
        std::cerr << "cannot open witness output\n";
        return 2;
    }
    out << "mask,color,a,b,c,d\n";

    std::uint64_t degree_excluded = 0;
    std::uint64_t degree_feasible = 0;
    std::uint64_t red_witnesses = 0;
    std::uint64_t blue_witnesses = 0;
    std::uint64_t uncovered = 0;
    std::array<std::uint64_t, N> red{};
    std::array<std::uint64_t, N> blue{};

    for (std::uint32_t mask = 0; mask < MASK_COUNT; ++mask) {
        const int k = std::popcount(mask);
        // R(4,5)=25 and colour symmetry force both colour degrees into [18,24].
        if (k < 9 || k > 12) {
            ++degree_excluded;
            continue;
        }
        ++degree_feasible;
        build_adjacency(mask, red, blue);

        // A monochromatic K4 in N_colour(0), together with vertex 0, is a K5.
        const auto red_k4 = find_k4(red, red[0], greater);
        if (red_k4.found) {
            ++red_witnesses;
            out << mask << ",R," << red_k4.vertices[0] << ','
                << red_k4.vertices[1] << ',' << red_k4.vertices[2] << ','
                << red_k4.vertices[3] << '\n';
            continue;
        }

        const auto blue_k4 = find_k4(blue, blue[0], greater);
        if (blue_k4.found) {
            ++blue_witnesses;
            out << mask << ",B," << blue_k4.vertices[0] << ','
                << blue_k4.vertices[1] << ',' << blue_k4.vertices[2] << ','
                << blue_k4.vertices[3] << '\n';
        } else {
            ++uncovered;
            std::cerr << "UNEXCLUDED CIRCULANT MASK " << mask << '\n';
        }
    }
    out.close();

    const auto end = std::chrono::steady_clock::now();
    const double elapsed = std::chrono::duration<double>(end - start).count();
    std::ofstream js(summary);
    if (!js) {
        std::cerr << "cannot open summary output\n";
        return 2;
    }
    js << "{\n"
       << "  \"schema\": \"rre.circulant-k43-exhaustive-census/v1\",\n"
       << "  \"vertices\": 43,\n"
       << "  \"distance_bits\": 20,\n"
       << "  \"colour_complement_representatives\": " << MASK_COUNT << ",\n"
       << "  \"degree_excluded_representatives\": " << degree_excluded << ",\n"
       << "  \"degree_feasible_representatives\": " << degree_feasible << ",\n"
       << "  \"red_k5_witnesses\": " << red_witnesses << ",\n"
       << "  \"blue_k5_witnesses\": " << blue_witnesses << ",\n"
       << "  \"unexcluded_circulants\": " << uncovered << ",\n"
       << "  \"elapsed_seconds\": " << elapsed << ",\n"
       << "  \"degree_bound\": \"18 <= red_degree <= 24; follows from R(4,5)=25 and colour symmetry\",\n"
       << "  \"witness_rule\": \"a monochromatic K4 in the colour-neighbourhood of vertex 0 gives a monochromatic K5 including vertex 0\",\n"
       << "  \"interpretation\": \"A witness is stored for every degree-feasible circulant colour-complement class. This excludes the circulant family only, not all K43 graphs.\"\n"
       << "}\n";
    js.close();

    std::cout << "canonical_masks=" << MASK_COUNT
              << " degree_excluded=" << degree_excluded
              << " degree_feasible=" << degree_feasible
              << " red_witnesses=" << red_witnesses
              << " blue_witnesses=" << blue_witnesses
              << " unexcluded=" << uncovered
              << " seconds=" << elapsed << '\n';
    return uncovered == 0 ? 0 : 1;
}
