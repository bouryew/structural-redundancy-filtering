#include "csv_loader.h"
#include <fstream>
#include <sstream>
#include <filesystem>
#include <algorithm>

namespace tpg::cascade {

namespace fs = std::filesystem;

bool load_trajectory_csv(const std::string& path, int num_arms, Trajectory& out) {
    std::ifstream ifs(path);
    if (!ifs.is_open()) return false;

    std::string header;
    if (!std::getline(ifs, header)) return false;

    // Format is: q0_0,...,q0_6, q1_0,...,q1_6, ... , time
    // Number of expected columns = 7 * num_arms + 1
    const int expected_cols = 7 * num_arms + 1;
    (void)expected_cols;  // header verification is loose

    out.num_arms = num_arms;
    out.q_per_arm.assign(num_arms, {});
    out.times.clear();
    out.T = 0;

    std::string line;
    while (std::getline(ifs, line)) {
        if (line.empty()) continue;
        std::stringstream ss(line);
        std::string cell;
        std::vector<double> row;
        while (std::getline(ss, cell, ',')) {
            try { row.push_back(std::stod(cell)); }
            catch (...) { row.push_back(0.0); }
        }
        if ((int)row.size() < 7 * num_arms + 1) continue;

        for (int a = 0; a < num_arms; ++a) {
            for (int j = 0; j < 7; ++j) {
                out.q_per_arm[a].push_back(row[a * 7 + j]);
            }
        }
        out.times.push_back(row[7 * num_arms]);
        out.T++;
    }
    return out.T > 0;
}

std::vector<std::string> list_csvs(const std::string& dir, int max_count) {
    std::vector<std::string> result;
    if (!fs::exists(dir)) return result;
    for (const auto& entry : fs::directory_iterator(dir)) {
        std::string p = entry.path().string();
        // Accept either .smoothed.csv (preferred) or plain .csv
        if (p.size() >= 13 && p.substr(p.size() - 13) == ".smoothed.csv") {
            result.push_back(p);
        } else if (p.size() >= 4 && p.substr(p.size() - 4) == ".csv") {
            result.push_back(p);
        }
    }
    std::sort(result.begin(), result.end());
    if ((int)result.size() > max_count) result.resize(max_count);
    return result;
}

}  // namespace tpg::cascade
