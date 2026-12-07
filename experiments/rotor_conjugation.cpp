// Test partial permutation consistency for every clock and coefficient pair.
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    int patterns, observations, conventions;
    if (!(std::cin >> patterns >> observations >> conventions)) return 1;
    std::vector<int> positions(observations);
    for (int &value : positions) std::cin >> value;
    std::vector<std::vector<int>> carries(patterns, std::vector<int>(observations));
    for (auto &row : carries) for (int &value : row) std::cin >> value;
    std::vector<std::vector<int>> plain(conventions, std::vector<int>(observations));
    auto cipher = plain;
    for (int k = 0; k < conventions; ++k) {
        for (int &value : plain[k]) std::cin >> value;
        for (int &value : cipher[k]) std::cin >> value;
    }
    if (!std::cin) return 2;
    std::vector<std::array<int, 4>> survivors;
    std::uint64_t tested = 0;
    for (int pattern = 0; pattern < patterns; ++pattern)
        for (int convention = 0; convention < conventions; ++convention)
            for (int a = 0; a < 26; ++a)
                for (int b = 0; b < 26; ++b) {
                    ++tested;
                    std::array<int, 26> forward, inverse;
                    forward.fill(-1);
                    inverse.fill(-1);
                    bool possible = true;
                    for (int j = 0; j < observations; ++j) {
                        int shift = (a * positions[j] + b * carries[pattern][j]) % 26;
                        int x = (plain[convention][j] + shift) % 26;
                        int y = (cipher[convention][j] + shift) % 26;
                        if ((forward[x] != -1 && forward[x] != y) ||
                            (inverse[y] != -1 && inverse[y] != x)) {
                            possible = false;
                            break;
                        }
                        forward[x] = y;
                        inverse[y] = x;
                    }
                    if (possible) survivors.push_back({pattern, convention, a, b});
                }
    std::cout << "{\"tested\":" << tested << ",\"fitting_settings\":" << survivors.size() << "}\n";
    for (const auto &row : survivors)
        std::cout << row[0] << ' ' << row[1] << ' ' << row[2] << ' ' << row[3] << '\n';
}
