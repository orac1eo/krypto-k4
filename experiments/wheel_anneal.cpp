// Fixed-placement alphabet annealing with conditional fourgram scores.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <vector>

using Alphabet = std::array<int, 26>;

struct Result {
    long long score;
    Alphabet plain;
    Alphabet cipher;
    std::vector<int> reading;
};

int draw(std::mt19937_64 &rng, int bound) {
    return std::uniform_int_distribution<int>(0, bound - 1)(rng);
}

int main() {
    std::ios::sync_with_stdio(false);
    int weight_count;
    if (!(std::cin >> weight_count) || weight_count != 456976) return 1;
    std::vector<int> weights(weight_count);
    for (int &value : weights) std::cin >> value;
    int jobs;
    std::cin >> jobs;
    for (int job = 0; job < jobs; ++job) {
        int n, restarts, proposals, warm;
        std::uint64_t seed;
        std::cin >> n >> restarts >> proposals >> warm >> seed;
        if (n < 4 || restarts < 1 || proposals < 0) return 2;
        std::vector<int> ciphertext(n), shifts(n);
        for (int &value : ciphertext) std::cin >> value;
        for (int &value : shifts) std::cin >> value;
        Alphabet initial_plain, initial_cipher;
        for (int &value : initial_plain) std::cin >> value;
        for (int &value : initial_cipher) std::cin >> value;
        std::array<std::vector<int>, 2> free;
        for (auto &positions : free) {
            int size;
            std::cin >> size;
            positions.resize(size);
            for (int &position : positions) std::cin >> position;
        }
        int start_count;
        std::cin >> start_count;
        std::vector<int> starts(start_count);
        for (int &position : starts) std::cin >> position;
        if (!std::cin) return 3;
        std::vector<int> sides;
        for (int side = 0; side < 2; ++side)
            if (free[side].size() >= 2) sides.push_back(side);
        std::mt19937_64 rng(seed);
        Result best;
        best.score = std::numeric_limits<long long>::lowest();
        std::vector<int> reading(n), candidate_reading(n);
        auto evaluate = [&](const Alphabet &plain, const Alphabet &cipher, std::vector<int> &text) {
            Alphabet inverse;
            for (int rank = 0; rank < 26; ++rank) inverse[cipher[rank]] = rank;
            for (int i = 0; i < n; ++i) text[i] = plain[(inverse[ciphertext[i]] - shifts[i] + 26) % 26];
            long long score = 0;
            for (int i : starts)
                score += weights[((text[i] * 26 + text[i + 1]) * 26 + text[i + 2]) * 26 + text[i + 3]];
            return score;
        };
        for (int restart = 0; restart < restarts; ++restart) {
            std::array<Alphabet, 2> rows = {initial_plain, initial_cipher};
            if (!(warm && restart == 0)) {
                for (int side = 0; side < 2; ++side) {
                    std::vector<int> letters;
                    for (int position : free[side]) letters.push_back(rows[side][position]);
                    std::shuffle(letters.begin(), letters.end(), rng);
                    for (std::size_t i = 0; i < letters.size(); ++i) rows[side][free[side][i]] = letters[i];
                }
            }
            long long current = evaluate(rows[0], rows[1], reading);
            for (int step = 0; step <= proposals; ++step) {
                if (current > best.score) best = {current, rows[0], rows[1], reading};
                if (step == proposals || sides.empty()) break;
                int side = sides[draw(rng, sides.size())];
                int x = draw(rng, free[side].size());
                int y = draw(rng, free[side].size() - 1);
                if (y >= x) ++y;
                int i = free[side][x], j = free[side][y];
                std::swap(rows[side][i], rows[side][j]);
                long long candidate = evaluate(rows[0], rows[1], candidate_reading);
                double temperature = 3000 * std::pow(0.02, double(step) / proposals);
                long long delta = candidate - current;
                if (delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / temperature)) {
                    current = candidate;
                    reading.swap(candidate_reading);
                } else {
                    std::swap(rows[side][i], rows[side][j]);
                }
            }
        }
        std::cout << best.score << ' ';
        for (int c : best.plain) std::cout << char('A' + c);
        std::cout << ' ';
        for (int c : best.cipher) std::cout << char('A' + c);
        std::cout << ' ';
        for (int c : best.reading) std::cout << char('A' + c);
        std::cout << '\n';
    }
}
