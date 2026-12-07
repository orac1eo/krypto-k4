// Independently solve the repeated-cipher equations over both prime factors of 26.
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>

using Row = std::vector<int>;

bool consistent(const Row& linear, const Row& first, const Row& second,
                const Row& required, int prime) {
    int basis[3][4] = {};
    bool present[3] = {};
    for (std::size_t edge = 0; edge < linear.size(); ++edge) {
        int row[4] = {linear[edge] % prime, first[edge] % prime,
                      second[edge] % prime, required[edge] % prime};
        bool inserted = false;
        for (int column = 0; column < 3; ++column) {
            if (!row[column]) continue;
            if (present[column]) {
                int factor = row[column];
                for (int k = column; k < 4; ++k) {
                    row[k] = (row[k] - factor * basis[column][k] % prime + prime) % prime;
                }
            } else {
                int inverse = 1;
                while (inverse * row[column] % prime != 1) ++inverse;
                for (int k = column; k < 4; ++k) basis[column][k] = row[k] * inverse % prime;
                present[column] = true;
                inserted = true;
                break;
            }
        }
        if (!inserted && row[3]) return false;
    }
    return true;
}

int residue(int value) {
    return (value % 26 + 26) % 26;
}

int main() {
    int length, comparisons, alphabets;
    if (!(std::cin >> length >> comparisons >> alphabets) || length < 1 || comparisons < 1 || alphabets < 1) return 1;
    std::vector<std::array<int, 2>> positions(comparisons);
    for (auto& pair : positions) {
        std::cin >> pair[0] >> pair[1];
        if (pair[0] < 0 || pair[1] < 0 || pair[0] >= length || pair[1] >= length) return 2;
    }
    std::vector<Row> required(alphabets, Row(comparisons));
    for (auto& row : required) for (int& value : row) std::cin >> value;
    if (!std::cin) return 3;

    std::set<Row> full_patterns;
    for (int period = 1; period <= length; ++period) {
        for (int phase = 0; phase < period; ++phase) {
            Row pattern(length);
            for (int i = 0; i < length; ++i) pattern[i] = (i + phase) / period;
            full_patterns.insert(pattern);
        }
    }
    Row linear;
    for (const auto& pair : positions) linear.push_back(residue(pair[0] - pair[1]));
    std::vector<Row> differences;
    for (const auto& pattern : full_patterns) {
        Row row;
        for (const auto& pair : positions) row.push_back(residue(pattern[pair[0]] - pattern[pair[1]]));
        differences.push_back(row);
    }
    std::vector<std::array<std::uint64_t, 3>> counts(alphabets);
    for (std::size_t first = 0; first < differences.size(); ++first) {
        for (std::size_t second = first; second < differences.size(); ++second) {
            for (int alphabet = 0; alphabet < alphabets; ++alphabet) {
                int outcome = 0;
                if (consistent(linear, differences[first], differences[second], required[alphabet], 2)) {
                    outcome = consistent(linear, differences[first], differences[second], required[alphabet], 13) ? 2 : 1;
                }
                ++counts[alphabet][outcome];
            }
        }
    }
    std::cout << "{\"patterns\":" << differences.size() << ",\"counts\":[";
    for (int alphabet = 0; alphabet < alphabets; ++alphabet) {
        if (alphabet) std::cout << ',';
        std::cout << '[' << counts[alphabet][0] << ',' << counts[alphabet][1] << ',' << counts[alphabet][2] << ']';
    }
    std::cout << "]}\n";
}
