// Join all cycle-consistent phase schedules with packed plaintext rank differences.
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>

struct Pattern {
    int group;
    std::array<int, 12> differences{};
};

int main() {
    std::ios::sync_with_stdio(false);
    int count, groups, width, alphabets;
    if (!(std::cin >> count >> groups >> width >> alphabets) || width > 12) return 1;
    std::array<int, 12> linear{};
    for (int k = 0; k < width; ++k) std::cin >> linear[k];
    std::vector<Pattern> patterns(count);
    for (auto &pattern : patterns) {
        std::cin >> pattern.group;
        for (int k = 0; k < width; ++k) std::cin >> pattern.differences[k];
    }
    std::unordered_map<std::uint64_t, std::vector<int>> catalogue;
    for (int i = 0; i < alphabets; ++i) {
        std::uint64_t signature;
        std::cin >> signature;
        catalogue[signature].push_back(i);
    }
    using Coefficients = std::array<int, 3>;
    std::vector<std::vector<Coefficients>> solutions(groups * groups);
    for (auto &values : solutions) {
        int size;
        std::cin >> size;
        values.resize(size);
        for (auto &value : values) std::cin >> value[0] >> value[1] >> value[2];
    }
    if (!std::cin) return 2;
    std::uint64_t examined = 0, matches = 0;
    std::vector<std::array<int, 6>> hits;
    for (int i = 0; i < count; ++i) {
        for (int j = i; j < count; ++j) {
            const auto &first = patterns[i];
            const auto &second = patterns[j];
            const auto &values = solutions[first.group * groups + second.group];
            examined += values.size();
            for (const auto &v : values) {
                std::uint64_t signature = 0;
                for (int k = 0; k < width; ++k) {
                    int rank = (v[0] * linear[k] + v[1] * first.differences[k] + v[2] * second.differences[k]) % 26;
                    signature |= std::uint64_t(rank) << (5 * k);
                }
                auto found = catalogue.find(signature);
                if (found != catalogue.end()) {
                    matches += found->second.size();
                    for (int alphabet : found->second) hits.push_back({i, j, v[0], v[1], v[2], alphabet});
                }
            }
        }
    }
    std::cout << "{\"cycle_consistent_schedules\":" << examined
              << ",\"plaintext_alphabet_matches\":" << matches << "}\n";
    for (const auto &hit : hits) {
        for (int value : hit) std::cout << value << ' ';
        std::cout << '\n';
    }
}
