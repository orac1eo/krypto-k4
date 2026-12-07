#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int alphabet_size = 26;
constexpr int context_size = 3;
constexpr std::int64_t impossible = std::numeric_limits<std::int64_t>::min() / 4;

struct Factor {
    int start;
    int width;
    std::vector<std::int64_t> values;
};

struct Result {
    std::int64_t score;
    std::uint64_t assignment;
    std::uint64_t transitions;
    std::uint64_t factor_entries;
    std::uint64_t factor_evaluations;
    std::uint64_t stage_entries;
};

std::uint64_t power(int base, int exponent) {
    std::uint64_t value = 1;
    for (int i = 0; i < exponent; ++i) {
        value *= base;
    }
    return value;
}

Result maximize(const std::vector<Factor>& factors, int domain, int variables) {
    if (domain < 2 || variables < 1 || variables > 8) {
        throw std::runtime_error("Unsupported domain or variable count");
    }
    std::vector<std::vector<std::int64_t>> ending(variables);
    std::uint64_t stage_entries = 0;
    for (int variable = 0; variable < variables; ++variable) {
        auto size = power(domain, std::min(variable + 1, context_size + 1));
        ending[variable].assign(size, 0);
        stage_entries += size;
    }
    std::int64_t constant = 0;
    std::uint64_t factor_entries = 0;
    for (const auto& factor : factors) {
        factor_entries += factor.values.size();
        if (factor.width == 0) {
            constant += factor.values.at(0);
            continue;
        }
        if (factor.width > 4 || factor.start < 0 || factor.start + factor.width > variables
            || factor.values.size() != power(domain, factor.width)) {
            throw std::runtime_error("Invalid interval factor");
        }
        auto& target = ending[factor.start + factor.width - 1];
        for (std::size_t index = 0; index < target.size(); ++index) {
            target[index] += factor.values[index % factor.values.size()];
        }
    }

    std::vector<std::int64_t> scores{constant};
    std::vector<std::uint64_t> prefixes{0};
    std::uint64_t transitions = 0;
    for (int variable = 0; variable < variables; ++variable) {
        auto state_count = power(domain, std::min(variable + 1, context_size));
        std::vector<std::int64_t> next_scores(state_count, impossible);
        std::vector<std::uint64_t> next_prefixes(state_count, 0);
        for (std::size_t state = 0; state < scores.size(); ++state) {
            for (int value = 0; value < domain; ++value) {
                ++transitions;
                auto extension = state * domain + value;
                auto next_state = extension % state_count;
                auto candidate_score = scores[state] + ending[variable][extension];
                auto candidate_prefix = prefixes[state] * domain + value;
                if (candidate_score > next_scores[next_state]
                    || (candidate_score == next_scores[next_state]
                        && candidate_prefix < next_prefixes[next_state])) {
                    next_scores[next_state] = candidate_score;
                    next_prefixes[next_state] = candidate_prefix;
                }
            }
        }
        scores.swap(next_scores);
        prefixes.swap(next_prefixes);
    }
    Result result{impossible, 0, transitions, factor_entries, 0, stage_entries};
    for (std::size_t state = 0; state < scores.size(); ++state) {
        if (scores[state] > result.score
            || (scores[state] == result.score && prefixes[state] < result.assignment)) {
            result.score = scores[state];
            result.assignment = prefixes[state];
        }
    }
    return result;
}

void print_result(const Result& result) {
    std::cout << result.score << ' ' << result.assignment << ' ' << result.transitions
              << ' ' << result.factor_entries << ' ' << result.factor_evaluations
              << ' ' << result.stage_entries << '\n';
}

void factor_mode() {
    int jobs;
    std::cin >> jobs;
    for (int job = 0; job < jobs; ++job) {
        int domain, variables, count;
        std::cin >> domain >> variables >> count;
        std::vector<Factor> factors;
        for (int i = 0; i < count; ++i) {
            int start, width;
            std::cin >> start >> width;
            Factor factor{start, width, std::vector<std::int64_t>(power(domain, width))};
            for (auto& value : factor.values) {
                std::cin >> value;
            }
            factors.push_back(std::move(factor));
        }
        print_result(maximize(factors, domain, variables));
    }
}

void text_mode() {
    int weight_count;
    std::cin >> weight_count;
    std::vector<int> weights(weight_count);
    for (auto& value : weights) {
        std::cin >> value;
    }
    int start_count;
    std::cin >> start_count;
    std::vector<int> starts(start_count);
    for (auto& start : starts) {
        std::cin >> start;
    }
    int jobs;
    std::cin >> jobs;
    for (int job = 0; job < jobs; ++job) {
        int length, variable_count;
        std::cin >> length >> variable_count;
        std::vector<std::array<int, alphabet_size>> letters(length);
        std::vector<int> variables(length, -1);
        for (auto& row : letters) {
            int value;
            std::cin >> value;
            row.fill(value);
        }
        int changed;
        std::cin >> changed;
        for (int i = 0; i < changed; ++i) {
            int position, variable;
            std::cin >> position >> variable;
            variables.at(position) = variable;
            for (auto& value : letters.at(position)) {
                std::cin >> value;
            }
        }
        std::map<std::pair<int, int>, std::vector<std::int64_t>> tables;
        std::uint64_t evaluations = 0;
        for (int start : starts) {
            int first = variable_count;
            int last = -1;
            std::array<bool, 8> present{};
            for (int i = start; i < start + 4; ++i) {
                if (variables.at(i) >= 0) {
                    int variable = variables[i];
                    if (variable >= variable_count || variable_count > 8) {
                        throw std::runtime_error("Invalid variable identifier");
                    }
                    first = std::min(first, variable);
                    last = std::max(last, variable);
                    present[variable] = true;
                }
            }
            int width = last < 0 ? 0 : last - first + 1;
            if (width > 4) {
                throw std::runtime_error("A window exceeds the four-variable factor bound");
            }
            for (int variable = first; variable <= last; ++variable) {
                if (!present[variable]) {
                    throw std::runtime_error("A window has nonconsecutive free variables");
                }
            }
            if (!width) {
                first = 0;
            }
            auto label = std::make_pair(first, width);
            auto& table = tables[label];
            if (table.empty()) {
                table.assign(power(alphabet_size, width), 0);
            }
            evaluations += table.size();
            for (std::size_t index = 0; index < table.size(); ++index) {
                std::array<int, 8> assignment{};
                auto remaining = index;
                for (int variable = first + width - 1; variable >= first; --variable) {
                    assignment[variable] = remaining % alphabet_size;
                    remaining /= alphabet_size;
                }
                int word = 0;
                for (int position = start; position < start + 4; ++position) {
                    int value = variables[position] < 0 ? 0 : assignment[variables[position]];
                    word = alphabet_size * word + letters[position][value];
                }
                table[index] += weights.at(word);
            }
        }
        std::vector<Factor> factors;
        for (auto& entry : tables) {
            factors.push_back({entry.first.first, entry.first.second, std::move(entry.second)});
        }
        auto result = maximize(factors, alphabet_size, variable_count);
        result.factor_evaluations = evaluations;
        print_result(result);
    }
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        std::string mode;
        if (!(std::cin >> mode)) {
            return 1;
        }
        if (mode == "FACTORS") {
            factor_mode();
        } else if (mode == "TEXT") {
            text_mode();
        } else {
            throw std::runtime_error("Unknown input mode");
        }
        if (!std::cin) {
            throw std::runtime_error("Incomplete input");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
