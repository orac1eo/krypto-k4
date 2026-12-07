#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Score = std::int64_t;
constexpr Score negative = std::numeric_limits<Score>::min() / 4;
struct Alphabet { std::array<int, 26> letters{}, ranks{}; };
struct Group { std::vector<int> plain, cipher; };
struct Completion { Score score = negative; int assignment = 0; };
struct Job {
    std::array<int, 26> key{};
    std::array<int, 97> fixed{};
    std::array<std::array<int, 26>, 97> choices{};
};
int variable(int position) {
    int phase = position % 26;
    return phase >= 8 && phase <= 10 ? phase - 8 : -1;
}
int power26(int n) { int result = 1; while (n--) result *= 26; return result; }
Completion complete(const Job& job, const std::vector<int>& starts,
                    const std::vector<int>& weights, std::uint64_t& lookups) {
    std::array<std::array<std::vector<Score>, 4>, 3> factors;
    Score constant = 0;
    for (int start : starts) {
        int first = 3, last = -1;
        for (int p = start; p < start + 4; ++p) {
            int v = variable(p);
            if (v >= 0) { first = std::min(first, v); last = std::max(last, v); }
        }
        if (last < 0) {
            int word = 0;
            for (int p = start; p < start + 4; ++p) word = 26 * word + job.fixed[p];
            constant += weights[word];
            ++lookups;
            continue;
        }
        int width = last - first + 1;
        auto& table = factors[first][width];
        if (table.empty()) table.assign(power26(width), 0);
        for (int index = 0; index < static_cast<int>(table.size()); ++index) {
            std::array<int, 3> values{};
            int residual = index;
            for (int v = last; v >= first; --v) { values[v] = residual % 26; residual /= 26; }
            int word = 0;
            for (int p = start; p < start + 4; ++p) {
                int v = variable(p);
                word = 26 * word + (v < 0 ? job.fixed[p] : job.choices[p][values[v]]);
            }
            table[index] += weights[word];
            ++lookups;
        }
    }
    Completion best;
    for (int index = 0; index < 17576; ++index) {
        Score score = constant;
        for (int first = 0; first < 3; ++first) {
            for (int width = 1; width <= 3 - first; ++width) {
                const auto& table = factors[first][width];
                if (!table.empty()) score += table[(index / power26(3-first-width)) % power26(width)];
            }
        }
        if (score > best.score) best = {score, index};
    }
    return best;
}
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        std::uint64_t limit;
        std::cin >> limit;
        std::vector<int> weights(456976);
        for (int& weight : weights) std::cin >> weight;
        int count;
        std::cin >> count;
        std::vector<int> starts(count);
        for (int& start : starts) std::cin >> start;
        std::string ciphertext;
        std::cin >> ciphertext >> count;
        std::vector<std::pair<int, int>> cribs;
        for (int i = 0; i < count; ++i) {
            int position; char letter;
            std::cin >> position >> letter;
            cribs.emplace_back(position, letter - 'A');
        }
        std::cin >> count;
        std::vector<Alphabet> alphabets(count);
        for (auto& alphabet : alphabets) {
            std::string text;
            std::cin >> text;
            for (int i = 0; i < 26; ++i) {
                alphabet.letters[i] = text.at(i) - 'A';
                alphabet.ranks[alphabet.letters[i]] = i;
            }
        }
        std::cin >> count;
        std::vector<Group> groups(count);
        for (auto& group : groups) {
            int left, right;
            std::cin >> left >> right;
            group.plain.resize(left); group.cipher.resize(right);
            for (int& id : group.plain) std::cin >> id;
            for (int& id : group.cipher) std::cin >> id;
        }
        if (!std::cin || ciphertext.size() != 97 || limit == 0) throw std::runtime_error("Invalid input");
        auto began = std::chrono::steady_clock::now();
        // Digit 26 denotes a wildcard. Each table cell is a literal maximum
        // over all assignments to its wildcard positions.
        std::vector<Score> bounds(27*27*27*27, negative);
        for (int index = 0; index < 456976; ++index) {
            int residual = index;
            std::array<int, 4> letters{};
            for (int j = 3; j >= 0; --j) { letters[j] = residual % 26; residual /= 26; }
            for (int mask = 0; mask < 16; ++mask) {
                int slot = 0;
                for (int j = 0; j < 4; ++j) slot = 27 * slot + ((mask & (1 << j)) ? 26 : letters[j]);
                bounds[slot] = std::max(bounds[slot], static_cast<Score>(weights[index]));
            }
        }
        auto prepared = std::chrono::steady_clock::now();
        std::uint64_t visited = 0, pruned = 0, completed = 0, lookups = 0;
        Score incumbent = negative, largest_bound = negative;
        int best_plain = -1, best_cipher = -1, best_assignment = -1;
        std::uint64_t best_pair = 0;
        double bound_seconds = 0, exact_seconds = 0;
        std::cout << "{\"improvements\":[";
        bool comma = false;
        for (const auto& group : groups) for (int plain_id : group.plain) for (int cipher_id : group.cipher) {
            if (visited == limit) goto finished;
            auto bound_start = std::chrono::steady_clock::now();
            const auto& plain = alphabets[plain_id]; const auto& cipher = alphabets[cipher_id];
            Job job;
            job.key.fill(-1);
            for (auto [position, letter] : cribs) {
                int value = (cipher.ranks[ciphertext[position]-'A'] - plain.ranks[letter] + 26) % 26;
                int& slot = job.key[position % 26];
                if (slot >= 0 && slot != value) throw std::runtime_error("Incompatible pair");
                slot = value;
            }
            for (int p = 0; p < 97; ++p) {
                int rank = cipher.ranks[ciphertext[p]-'A'];
                if (variable(p) < 0) {
                    if (job.key[p % 26] < 0) throw std::runtime_error("Unexpected free phase");
                    job.fixed[p] = plain.letters[(rank - job.key[p % 26] + 26) % 26];
                }
            }
            Score bound = 0;
            for (int start : starts) {
                int slot = 0;
                for (int p = start; p < start + 4; ++p) slot = 27 * slot + (variable(p) < 0 ? job.fixed[p] : 26);
                bound += bounds[slot];
            }
            bound_seconds += std::chrono::duration<double>(std::chrono::steady_clock::now()-bound_start).count();
            largest_bound = std::max(largest_bound, bound);
            if (bound <= incumbent) ++pruned;
            else {
                auto exact_start = std::chrono::steady_clock::now();
                for (int p = 0; p < 97; ++p) if (variable(p) >= 0) {
                    int rank = cipher.ranks[ciphertext[p]-'A'];
                    for (int k = 0; k < 26; ++k) job.choices[p][k] = plain.letters[(rank-k+26)%26];
                }
                auto result = complete(job, starts, weights, lookups);
                ++completed;
                if (result.score > bound) throw std::runtime_error("Unsound upper bound");
                if (result.score > incumbent) {
                    incumbent = result.score; best_plain = plain_id; best_cipher = cipher_id;
                    best_assignment = result.assignment; best_pair = visited;
                    if (comma) std::cout << ',';
                    comma = true;
                    std::cout << "{\"pair\":" << visited << ",\"plaintext_id\":" << plain_id
                              << ",\"ciphertext_id\":" << cipher_id << ",\"score\":" << incumbent
                              << ",\"assignment_index\":" << best_assignment << ",\"upper_bound\":" << bound << '}';
                }
                exact_seconds += std::chrono::duration<double>(std::chrono::steady_clock::now()-exact_start).count();
            }
            ++visited;
        }
finished:
        auto ended = std::chrono::steady_clock::now();
        std::cout.precision(12);
        std::cout << "],\"visited\":" << visited << ",\"pruned\":" << pruned << ",\"completed\":" << completed
                  << ",\"factor_lookups\":" << lookups << ",\"bound_windows\":" << visited*starts.size()
                  << ",\"largest_bound\":" << largest_bound << ",\"best_pair\":" << best_pair
                  << ",\"plaintext_id\":" << best_plain << ",\"ciphertext_id\":" << best_cipher
                  << ",\"assignment_index\":" << best_assignment << ",\"score\":" << incumbent
                  << ",\"bound_seconds\":" << bound_seconds << ",\"exact_seconds\":" << exact_seconds
                  << ",\"precompute_seconds\":" << std::chrono::duration<double>(prepared-began).count()
                  << ",\"native_seconds\":" << std::chrono::duration<double>(ended-began).count() << "}\n";
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
