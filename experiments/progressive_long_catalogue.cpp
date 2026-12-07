#include <chrono>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using Groups = std::map<std::string, std::vector<int>>;

void print_members(const Groups& groups) {
    std::cout << '[';
    bool comma = false;
    for (const auto& entry : groups) {
        if (comma) std::cout << ',';
        comma = true;
        std::cout << '[';
        for (std::size_t i = 0; i < entry.second.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << entry.second[i];
        }
        std::cout << ']';
    }
    std::cout << ']';
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        int alphabet_count, observation_count;
        std::cin >> alphabet_count >> observation_count;
        std::vector<int> positions(observation_count);
        for (auto& position : positions) std::cin >> position;
        std::vector<std::vector<int>> plain(alphabet_count, std::vector<int>(observation_count));
        auto cipher = plain;
        for (auto* side : {&plain, &cipher}) {
            for (auto& row : *side) for (auto& value : row) std::cin >> value;
        }
        if (!std::cin) throw std::runtime_error("Incomplete rank input");
        int period;
        while (std::cin >> period) {
            if (period < 19 || period > 26) throw std::runtime_error("Period outside frozen scope");
            auto began = std::chrono::steady_clock::now();
            std::map<int, int> representatives;
            std::vector<std::pair<int, int>> comparisons;
            std::vector<int> deltas, free;
            for (int j = 0; j < observation_count; ++j) {
                int phase = positions[j] % period;
                auto found = representatives.find(phase);
                if (found == representatives.end()) representatives[phase] = j;
                else {
                    int i = found->second;
                    comparisons.emplace_back(i, j);
                    deltas.push_back(((positions[j]/period - positions[i]/period)%26 + 26)%26);
                }
            }
            for (int phase = 0; phase < period; ++phase) {
                if (!representatives.count(phase)) free.push_back(phase);
            }
            Groups left, right;
            for (int a = 0; a < alphabet_count; ++a) {
                std::string p, c;
                for (auto [i, j] : comparisons) {
                    p.push_back((plain[a][j] - plain[a][i] + 26)%26);
                    c.push_back((cipher[a][j] - cipher[a][i] + 26)%26);
                }
                left[p].push_back(a);
                right[c].push_back(a);
            }
            std::unordered_map<std::string, int> right_ids;
            int identity = 0;
            for (const auto& entry : right) right_ids.emplace(entry.first, identity++);
            std::cout << "{\"period\":" << period << ",\"free_slots\":[";
            for (std::size_t i = 0; i < free.size(); ++i) {
                if (i) std::cout << ',';
                std::cout << free[i];
            }
            std::cout << "],\"cycle_differences\":[";
            for (std::size_t i = 0; i < deltas.size(); ++i) {
                if (i) std::cout << ',';
                std::cout << deltas[i];
            }
            std::cout << "],\"plain_groups\":";
            print_members(left);
            std::cout << ",\"cipher_groups\":";
            print_members(right);
            std::cout << ",\"drifts\":[";
            for (int drift = 0; drift < 26; ++drift) {
                if (drift) std::cout << ',';
                std::cout << "{\"drift\":" << drift << ",\"matches\":[";
                bool comma = false;
                int left_id = 0;
                for (const auto& entry : left) {
                    std::string target = entry.first;
                    for (std::size_t i = 0; i < target.size(); ++i) {
                        target[i] = (static_cast<unsigned char>(target[i]) + drift*deltas[i])%26;
                    }
                    auto found = right_ids.find(target);
                    if (found != right_ids.end()) {
                        if (comma) std::cout << ',';
                        comma = true;
                        std::cout << '[' << left_id << ',' << found->second << ']';
                    }
                    ++left_id;
                }
                std::cout << "]}";
            }
            std::cout << "],\"native_seconds\":"
                      << std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()
                      << "}\n" << std::flush;
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
