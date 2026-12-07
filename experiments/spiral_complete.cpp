#include <algorithm>
#include <array>
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int alphabet_size = 26;
constexpr int variable_count = 3;
constexpr int retained_candidates = 100;

// Negated indices make larger tuples preferable, including deterministic ties.
using Candidate = std::tuple<int, int, int>;
using LetterTable = std::array<int, alphabet_size>;
using ScoreFactors = std::array<std::vector<int>, 1 << variable_count>;

ScoreFactors build_factors(const std::vector<int>& weights,
                           const std::vector<int>& starts,
                           const std::vector<LetterTable>& letters,
                           const std::vector<int>& variables) {
    ScoreFactors factors;
    for (int mask = 0; mask < (1 << variable_count); ++mask) {
        int size = 1;
        for (int variable = 0; variable < variable_count; ++variable) {
            if (mask & (1 << variable)) {
                size *= alphabet_size;
            }
        }
        factors[mask].assign(size, 0);
    }

    for (int start : starts) {
        int mask = 0;
        for (int position = start; position < start + 4; ++position) {
            if (variables[position] >= 0) {
                mask |= 1 << variables[position];
            }
        }
        for (int index = 0; index < static_cast<int>(factors[mask].size()); ++index) {
            std::array<int, variable_count> values{};
            int remaining = index;
            for (int variable = variable_count - 1; variable >= 0; --variable) {
                if (mask & (1 << variable)) {
                    values[variable] = remaining % alphabet_size;
                    remaining /= alphabet_size;
                }
            }
            int word = 0;
            for (int position = start; position < start + 4; ++position) {
                int value = variables[position] < 0 ? 0 : values[variables[position]];
                word = word * alphabet_size + letters[position][value];
            }
            factors[mask][index] += weights[word];
        }
    }
    return factors;
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int weight_count;
    if (!(std::cin >> weight_count)) {
        return 1;
    }
    std::vector<int> weights(weight_count);
    for (int& weight : weights) {
        std::cin >> weight;
    }
    int start_count;
    std::cin >> start_count;
    std::vector<int> starts(start_count);
    for (int& start : starts) {
        std::cin >> start;
    }
    int job_count;
    std::cin >> job_count;

    std::priority_queue<Candidate, std::vector<Candidate>, std::greater<Candidate>> top;
    std::vector<std::pair<int, int>> best_per_parent;
    for (int job = 0; job < job_count; ++job) {
        int length;
        std::cin >> length;
        std::vector<LetterTable> letters(length);
        std::vector<int> variables(length, -1);
        for (auto& row : letters) {
            int letter;
            std::cin >> letter;
            row.fill(letter);
        }
        int changed_positions;
        std::cin >> changed_positions;
        for (int changed = 0; changed < changed_positions; ++changed) {
            int position, variable;
            std::cin >> position >> variable;
            variables[position] = variable;
            for (int& letter : letters[position]) {
                std::cin >> letter;
            }
        }

        auto factors = build_factors(weights, starts, letters, variables);
        int best_score = -1000000000;
        int best_index = 0;
        for (int a = 0; a < alphabet_size; ++a) {
            for (int b = 0; b < alphabet_size; ++b) {
                for (int c = 0; c < alphabet_size; ++c) {
                    int index = (a * alphabet_size + b) * alphabet_size + c;
                    int score = factors[0][0] + factors[1][a] + factors[2][b]
                              + factors[4][c] + factors[3][a * alphabet_size + b]
                              + factors[5][a * alphabet_size + c]
                              + factors[6][b * alphabet_size + c] + factors[7][index];
                    if (score > best_score) {
                        best_score = score;
                        best_index = index;
                    }
                    Candidate candidate{score, -job, -index};
                    if (top.size() < retained_candidates) {
                        top.push(candidate);
                    } else if (candidate > top.top()) {
                        top.pop();
                        top.push(candidate);
                    }
                }
            }
        }
        best_per_parent.emplace_back(best_score, best_index);
    }

    std::cout << best_per_parent.size() << '\n';
    for (auto [score, index] : best_per_parent) {
        std::cout << score << ' ' << index << '\n';
    }
    std::vector<Candidate> ranked;
    while (!top.empty()) {
        ranked.push_back(top.top());
        top.pop();
    }
    std::sort(ranked.rbegin(), ranked.rend());
    std::cout << ranked.size() << '\n';
    for (auto [score, job, index] : ranked) {
        std::cout << score << ' ' << -job << ' ' << -index << '\n';
    }
}
