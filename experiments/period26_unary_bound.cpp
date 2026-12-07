#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <fstream>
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

namespace {
Score shared_bound(const Job& job, const std::vector<int>& starts,
                   const std::vector<Score>& wildcard, std::uint64_t& lookups) {
    Score constant = 0;
    std::array<std::array<Score, 26>, 3> unary{};
    std::array<std::array<Score, 676>, 3> pair{};
    for (int start : starts) {
        std::array<bool, 3> present{};
        for (int p = start; p < start+4; ++p) if (variable(p) >= 0) present[variable(p)] = true;
        int count = present[0]+present[1]+present[2];
        std::array<int, 2> retained{};
        int width = 0;
        for (int v = 0; v < 3; ++v) if (present[v] && !(count == 3 && v == 1)) retained[width++] = v;
        int size = width == 0 ? 1 : width == 1 ? 26 : 676;
        for (int index = 0; index < size; ++index) {
            std::array<int, 3> assignment{};
            if (width == 1) assignment[retained[0]] = index;
            if (width == 2) { assignment[retained[0]] = index/26; assignment[retained[1]] = index%26; }
            int slot = 0;
            for (int p = start; p < start+4; ++p) {
                int v = variable(p);
                int letter = v < 0 ? job.fixed[p] : count == 3 && v == 1 ? 26 : job.choices[p][assignment[v]];
                slot = 27*slot + letter;
            }
            ++lookups;
            if (width == 0) constant += wildcard[slot];
            else if (width == 1) unary[retained[0]][index] += wildcard[slot];
            else pair[retained[0] == 0 ? retained[1]-1 : 2][index] += wildcard[slot];
        }
    }
    Score best = negative;
    for (int a = 0; a < 26; ++a) for (int c = 0; c < 26; ++c) {
        Score middle = negative;
        for (int b = 0; b < 26; ++b) middle = std::max(middle, unary[1][b]+pair[0][a*26+b]+pair[2][b*26+c]);
        best = std::max(best, constant+unary[0][a]+unary[2][c]+pair[1][a*26+c]+middle);
    }
    return best;
}
bool prune(Score bound, std::uint64_t ordinal, Score score, std::uint64_t best_pair) {
    return bound < score || (bound == score && ordinal > best_pair);
}
}


namespace {
Score unary_bound(const Job& job, const std::vector<int>& starts,
                  const std::vector<Score>& wildcard, std::uint64_t& lookups) {
    Score best_bound = -negative;
    for (int preference = 0; preference < 3; ++preference) {
        Score constant = 0;
        std::array<std::array<Score, 26>, 3> factors{};
        for (int start : starts) {
            std::array<bool, 3> present{};
            for (int p = start; p < start+4; ++p) if (variable(p) >= 0) present[variable(p)] = true;
            int retained = -1;
            for (int j = 0; j < 3; ++j) if (present[(preference+j)%3]) { retained = (preference+j)%3; break; }
            for (int value = 0; value < (retained < 0 ? 1 : 26); ++value) {
                int slot = 0;
                for (int p = start; p < start+4; ++p) {
                    int v = variable(p);
                    slot = 27*slot + (v < 0 ? job.fixed[p] : v == retained ? job.choices[p][value] : 26);
                }
                ++lookups;
                if (retained < 0) constant += wildcard[slot];
                else factors[retained][value] += wildcard[slot];
            }
        }
        for (const auto& factor : factors) constant += *std::max_element(factor.begin(), factor.end());
        best_bound = std::min(best_bound, constant);
    }
    return best_bound;
}
}
int main(int argc, char** argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        if (argc != 9) throw std::runtime_error("Expected input, cases, score, pair, plain ID, cipher ID, assignment, mode");
        std::ifstream input(argv[1]);
        if (!input) throw std::runtime_error("Cannot open input");
        std::ifstream cases_input(argv[2]);
        std::size_t case_count; cases_input >> case_count;
        std::vector<std::uint64_t> cases(case_count);
        for (auto& ordinal : cases) cases_input >> ordinal;
        if (!cases_input || cases.empty()) throw std::runtime_error("Invalid case list");
        Score incumbent = std::stoll(argv[3]);
        std::uint64_t best_pair = std::stoull(argv[4]);
        int best_plain = std::stoi(argv[5]), best_cipher = std::stoi(argv[6]), best_assignment = std::stoi(argv[7]);
        std::string mode(argv[8]);
        bool use_unary = mode == "unary" || mode == "inspect";
        if (!use_unary && mode != "baseline") throw std::runtime_error("Invalid mode");
        auto began = std::chrono::steady_clock::now();
        std::vector<int> weights(456976);
        for (auto& weight : weights) input >> weight;
        int count;
        input >> count;
        std::vector<int> starts(count);
        for (auto& start : starts) input >> start;
        std::string ciphertext;
        input >> ciphertext >> count;
        std::vector<std::pair<int, int>> cribs;
        for (int i = 0; i < count; ++i) {
            int position; char letter;
            input >> position >> letter;
            cribs.emplace_back(position, letter-'A');
        }
        input >> count;
        std::vector<Alphabet> alphabets(count);
        for (auto& alphabet : alphabets) {
            std::string text; input >> text;
            for (int i = 0; i < 26; ++i) {
                alphabet.letters[i] = text.at(i)-'A'; alphabet.ranks[alphabet.letters[i]] = i;
            }
        }
        input >> count;
        std::vector<Group> groups(count);
        std::vector<std::uint64_t> ends{0};
        for (auto& group : groups) {
            int left, right; input >> left >> right;
            group.plain.resize(left); group.cipher.resize(right);
            for (auto& id : group.plain) input >> id;
            for (auto& id : group.cipher) input >> id;
            ends.push_back(ends.back()+static_cast<std::uint64_t>(left)*right);
        }
        if (!input || ciphertext.size() != 97 || *std::max_element(cases.begin(), cases.end()) >= ends.back()) throw std::runtime_error("Invalid range or input");
        std::vector<Score> wildcard(27*27*27*27, negative);
        for (int word = 0; word < 456976; ++word) {
            int residual = word; std::array<int, 4> letters{};
            for (int i = 3; i >= 0; --i) { letters[i] = residual%26; residual/=26; }
            for (int mask = 0; mask < 16; ++mask) {
                int slot = 0;
                for (int i = 0; i < 4; ++i) slot = 27*slot + ((mask & (1 << i)) ? 26 : letters[i]);
                wildcard[slot] = std::max(wildcard[slot], static_cast<Score>(weights[word]));
            }
        }
        auto prepared = std::chrono::steady_clock::now();
        std::uint64_t old_pruned = 0, unary_pruned = 0, shared_pruned = 0, completed = 0, shared_lookups = 0, exact_lookups = 0, unary_lookups = 0;
        std::cout << "{\"inspections\":[";
        bool first_inspection = true;
        for (std::uint64_t ordinal : cases) {
            auto g = std::upper_bound(ends.begin(), ends.end(), ordinal)-ends.begin()-1;
            const auto& group = groups[g];
            auto local = ordinal-ends[g];
            int plain_id = group.plain[local/group.cipher.size()], cipher_id = group.cipher[local%group.cipher.size()];
            const auto& plain = alphabets[plain_id]; const auto& cipher = alphabets[cipher_id];
            Job job; job.key.fill(-1);
            for (auto [position, letter] : cribs) {
                int value = (cipher.ranks[ciphertext[position]-'A']-plain.ranks[letter]+26)%26;
                int& slot = job.key[position%26];
                if (slot >= 0 && slot != value) throw std::runtime_error("Incompatible pair");
                slot = value;
            }
            for (int p = 0; p < 97; ++p) if (variable(p) < 0) {
                if (job.key[p%26] < 0) throw std::runtime_error("Unexpected free phase");
                job.fixed[p] = plain.letters[(cipher.ranks[ciphertext[p]-'A']-job.key[p%26]+26)%26];
            }
            Score old_bound = 0;
            for (int start : starts) {
                int slot = 0;
                for (int p = start; p < start+4; ++p) slot = 27*slot + (variable(p) < 0 ? job.fixed[p] : 26);
                old_bound += wildcard[slot];
            }
            if (mode != "inspect" && prune(old_bound, ordinal, incumbent, best_pair)) { ++old_pruned; continue; }
            for (int p = 0; p < 97; ++p) if (variable(p) >= 0) {
                int rank = cipher.ranks[ciphertext[p]-'A'];
                for (int k = 0; k < 26; ++k) job.choices[p][k] = plain.letters[(rank-k+26)%26];
            }
            Score unary = old_bound;
            if (use_unary) {
                unary = unary_bound(job, starts, wildcard, unary_lookups);
                if (unary > old_bound) throw std::runtime_error("Invalid unary bound");
                if (mode != "inspect" && prune(unary, ordinal, incumbent, best_pair)) { ++unary_pruned; continue; }
            }
            Score shared = shared_bound(job, starts, wildcard, shared_lookups);
            if (shared > old_bound) throw std::runtime_error("Invalid shared bound");
            if (mode != "inspect" && prune(shared, ordinal, incumbent, best_pair)) { ++shared_pruned; continue; }
            auto result = complete(job, starts, weights, exact_lookups);
            ++completed;
            if (result.score > shared || result.score > unary) throw std::runtime_error("Invalid exact bound");
            if (mode == "inspect") {
                if (!first_inspection) std::cout << ',';
                first_inspection = false;
                std::cout << "{\"ordinal\":" << ordinal << ",\"old_bound\":" << old_bound
                          << ",\"unary_bound\":" << unary << ",\"shared_bound\":" << shared
                          << ",\"score\":" << result.score << ",\"assignment_index\":" << result.assignment << '}';
            }
            if (result.score > incumbent || (result.score == incumbent &&
                (ordinal < best_pair || (ordinal == best_pair && result.assignment < best_assignment)))) {
                incumbent = result.score; best_pair = ordinal; best_plain = plain_id;
                best_cipher = cipher_id; best_assignment = result.assignment;
            }
        }
        auto ended = std::chrono::steady_clock::now();
        std::cout.precision(12);
        std::cout << "],\"visited\":" << cases.size() << ",\"unary_pruned\":" << unary_pruned << ",\"unary_lookups\":" << unary_lookups
                  << ",\"old_pruned\":" << old_pruned << ",\"shared_pruned\":" << shared_pruned
                  << ",\"completed\":" << completed << ",\"shared_lookups\":" << shared_lookups
                  << ",\"exact_lookups\":" << exact_lookups << ",\"ordinal\":" << best_pair
                  << ",\"plaintext_id\":" << best_plain << ",\"ciphertext_id\":" << best_cipher
                  << ",\"assignment_index\":" << best_assignment << ",\"score\":" << incumbent
                  << ",\"setup_seconds\":" << std::chrono::duration<double>(prepared-began).count()
                  << ",\"scan_seconds\":" << std::chrono::duration<double>(ended-prepared).count()
                  << ",\"native_seconds\":" << std::chrono::duration<double>(ended-began).count() << "}\n";
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
