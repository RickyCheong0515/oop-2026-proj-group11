#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <unordered_map>
#include <vector>

namespace py = pybind11;
using Rect = std::array<int, 4>;
using Row = std::vector<size_t>;
using Wide = std::int64_t;

static Wide cell(Wide x) {
    return x >= 0 ? x / 64 : -1 - (-1 - x) / 64;
}

template<class Visit>
void cells(const Rect& r, Visit visit) {
    const auto [x, y, w, h] = r;
    if (w <= 0 || h <= 0) return;
    if (w > 4096 || h > 4096) throw std::invalid_argument("oversized game sprite");
    for (Wide j = cell(y); j <= cell(Wide(y) + h - 1); ++j)
        for (Wide i = cell(x); i <= cell(Wide(x) + w - 1); ++i)
            visit((std::uint64_t(std::uint32_t(j)) << 32) | std::uint32_t(i));
}

static bool overlaps(const Rect& a, const Rect& b) {
    return a[0] < Wide(b[0]) + b[2] && b[0] < Wide(a[0]) + a[2]
        && a[1] < Wide(b[1]) + b[3] && b[1] < Wide(a[1]) + a[3];
}

static std::vector<Row> grid(const std::vector<Rect>& shots,
                             const std::vector<Rect>& targets) {
    std::unordered_map<std::uint64_t, Row> buckets;
    for (size_t i = 0; i < targets.size(); ++i)
        cells(targets[i], [&](auto key) { buckets[key].push_back(i); });

    std::vector<Row> result(shots.size());
    std::vector<size_t> seen(targets.size(), shots.size());
    for (size_t i = 0; i < shots.size(); ++i) {
        auto& row = result[i];
        cells(shots[i], [&](auto key) {
            auto it = buckets.find(key);
            if (it == buckets.end()) return;
            for (auto j : it->second) {
                if (seen[j] == i) continue;
                seen[j] = i;
                if (overlaps(shots[i], targets[j])) row.push_back(j);
            }
        });
        std::sort(row.begin(), row.end());
    }
    return result;
}

PYBIND11_MODULE(_sd_collision, module) {
    module.def("grid", &grid, py::arg("shots"), py::arg("targets"),
               py::call_guard<py::gil_scoped_release>());
}
