// Standalone AABB (no ROS deps) - used by both mr-shortcut integration and standalone test
#pragma once
#include <array>
#include <limits>
#include <vector>
#include <cmath>

namespace tpg::cascade {

struct AABB {
    double xmin =  std::numeric_limits<double>::infinity();
    double xmax = -std::numeric_limits<double>::infinity();
    double ymin =  std::numeric_limits<double>::infinity();
    double ymax = -std::numeric_limits<double>::infinity();
    double zmin =  std::numeric_limits<double>::infinity();
    double zmax = -std::numeric_limits<double>::infinity();

    void expand(double x, double y, double z) {
        if (x < xmin) xmin = x; if (x > xmax) xmax = x;
        if (y < ymin) ymin = y; if (y > ymax) ymax = y;
        if (z < zmin) zmin = z; if (z > zmax) zmax = z;
    }
    void inflate(double r) {
        xmin -= r; xmax += r; ymin -= r; ymax += r; zmin -= r; zmax += r;
    }
    bool overlaps(const AABB& o, double margin = 0.0) const {
        if (xmax + margin < o.xmin || xmin - margin > o.xmax) return false;
        if (ymax + margin < o.ymin || ymin - margin > o.ymax) return false;
        if (zmax + margin < o.zmin || zmin - margin > o.zmax) return false;
        return true;
    }
};

using Vec3 = std::array<double, 3>;

}  // namespace tpg::cascade
