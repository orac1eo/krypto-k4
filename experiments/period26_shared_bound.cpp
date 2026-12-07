#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {
using Score = std::int64_t;
constexpr Score negative = std::numeric_limits<Score>::min() / 4;
using Clock = std::chrono::steady_clock;
struct Result { Score old_bound, shared_bound; std::uint64_t lookups; double old_seconds, shared_seconds; };
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        std::vector<int> weights(456976);
        for (auto& weight : weights) std::cin >> weight;
        int count;
        std::cin >> count;
        std::vector<int> starts(count);
        for (auto& start : starts) std::cin >> start;
        auto precompute_start = Clock::now();
        std::vector<Score> wildcard(27*27*27*27, negative);
        for (int word = 0; word < 456976; ++word) {
            std::array<int, 4> letters{};
            int residue = word;
            for (int i = 3; i >= 0; --i) { letters[i] = residue % 26; residue /= 26; }
            for (int mask = 0; mask < 16; ++mask) {
                int index = 0;
                for (int i = 0; i < 4; ++i) index = 27*index + ((mask & (1 << i)) ? 26 : letters[i]);
                wildcard[index] = std::max(wildcard[index], static_cast<Score>(weights[word]));
            }
        }
        double precompute_seconds = std::chrono::duration<double>(Clock::now()-precompute_start).count();
        std::cin >> count;
        std::vector<Result> results;
        for (int job = 0; job < count; ++job) {
            int length, changed;
            std::cin >> length;
            std::vector<int> base(length), variables(length, -1);
            std::vector<std::array<int, 26>> choices(length);
            for (auto& letter : base) std::cin >> letter;
            std::cin >> changed;
            for (int i = 0; i < changed; ++i) {
                int position, variable;
                std::cin >> position >> variable;
                if (variable < 0 || variable > 2) throw std::runtime_error("Expected three key variables");
                variables.at(position) = variable;
                for (auto& letter : choices.at(position)) std::cin >> letter;
            }
            auto old_start = Clock::now();
            Score old_bound = 0;
            for (int start : starts) {
                int index = 0;
                for (int p = start; p < start+4; ++p) index = 27*index + (variables.at(p) < 0 ? base[p] : 26);
                old_bound += wildcard[index];
            }
            double old_seconds = std::chrono::duration<double>(Clock::now()-old_start).count();
            auto shared_start = Clock::now();
            Score constant = 0;
            std::array<std::array<Score, 26>, 3> unary{};
            std::array<std::array<Score, 676>, 3> pair{};  // 01, 02, 12
            std::uint64_t lookups = 0;
            for (int start : starts) {
                std::array<bool, 3> present{};
                for (int p = start; p < start+4; ++p) if (variables[p] >= 0) present[variables[p]] = true;
                std::vector<int> retained;
                int variable_count = present[0]+present[1]+present[2];
                for (int v = 0; v < 3; ++v) if (present[v] && !(variable_count == 3 && v == 1)) retained.push_back(v);
                int size = retained.empty() ? 1 : retained.size() == 1 ? 26 : 676;
                for (int index = 0; index < size; ++index) {
                    std::array<int, 3> assignment{};
                    if (retained.size() == 1) assignment[retained[0]] = index;
                    else if (retained.size() == 2) {
                        assignment[retained[0]] = index/26; assignment[retained[1]] = index%26;
                    }
                    int slot = 0;
                    for (int p = start; p < start+4; ++p) {
                        int variable = variables[p];
                        int letter = variable < 0 ? base[p] :
                                     variable_count == 3 && variable == 1 ? 26 : choices[p][assignment[variable]];
                        slot = 27*slot + letter;
                    }
                    Score value = wildcard[slot];
                    ++lookups;
                    if (retained.empty()) constant += value;
                    else if (retained.size() == 1) unary[retained[0]][index] += value;
                    else {
                        int label = retained[0] == 0 ? retained[1]-1 : 2;
                        pair[label][index] += value;
                    }
                }
            }
            // Maximize the triangle of pair factors. Relaxed middle-variable
            // values inside triple windows need not agree with each other
            // or with the middle variable retained by the other factors.
            Score shared_bound = negative;
            for (int a = 0; a < 26; ++a) for (int c = 0; c < 26; ++c) {
                Score middle = negative;
                for (int b = 0; b < 26; ++b) {
                    middle = std::max(middle, unary[1][b]+pair[0][a*26+b]+pair[2][b*26+c]);
                }
                shared_bound = std::max(shared_bound, constant+unary[0][a]+unary[2][c]+pair[1][a*26+c]+middle);
            }
            if (shared_bound > old_bound) throw std::runtime_error("Shared bound exceeds independent bound");
            results.push_back({old_bound, shared_bound, lookups, old_seconds,
                               std::chrono::duration<double>(Clock::now()-shared_start).count()});
        }
        if (!std::cin) throw std::runtime_error("Incomplete input");
        std::cout.precision(12);
        std::cout << "{\"precompute_seconds\":" << precompute_seconds << ",\"rows\":[";
        bool comma = false;
        for (const auto& result : results) {
            if (comma) std::cout << ',';
            comma = true;
            std::cout << "{\"old_bound\":" << result.old_bound << ",\"shared_bound\":" << result.shared_bound
                      << ",\"factor_lookups\":" << result.lookups << ",\"old_seconds\":" << result.old_seconds
                      << ",\"shared_seconds\":" << result.shared_seconds << '}';
        }
        std::cout << "]}\n";
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
