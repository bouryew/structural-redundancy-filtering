// CSV loader for mr-shortcut smoothed trajectory CSVs
// Format: q0_0..q0_6, q1_0..q1_6, ... qN-1_0..qN-1_6, time
#pragma once
#include <string>
#include <vector>

namespace tpg::cascade {

struct Trajectory {
    int T = 0;                                  // number of waypoints
    int num_arms = 0;
    std::vector<std::vector<double>> q_per_arm; // q_per_arm[arm][t * 7 + j]
    std::vector<double> times;                  // seconds
};

// Load smoothed.csv from mr-shortcut output
// Returns false on failure
bool load_trajectory_csv(const std::string& path, int num_arms, Trajectory& out);

// List all smoothed CSVs in a directory
std::vector<std::string> list_csvs(const std::string& dir, int max_count = 20);

}  // namespace tpg::cascade
