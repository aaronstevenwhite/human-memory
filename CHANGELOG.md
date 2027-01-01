# Changelog

All notable changes to this workspace are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each package keeps its own changelog under [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2027-01-01

### Added

- Add the workspace `human_memory` with three members, each at version 0.1.0: [`memory_mechanisms`](packages/memory_mechanisms/CHANGELOG.md), [`interaction`](packages/interaction/CHANGELOG.md), and [`cognitive_interface`](packages/cognitive_interface/CHANGELOG.md). `memory_mechanisms` depends on the Time Series packages `timeseries/chronometry` and `timeseries/observation`, and `cognitive_interface` on `timeseries/clocks`.
- Add the example package `memory_examples` under `examples/`, which places models from `memory_mechanisms` in tasks with `interaction` and is not published.
