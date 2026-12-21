# Changelog

All notable changes to this workspace are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each package keeps its own changelog under [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Name the workspace Human Memory and use `human_memory` as its registry identifier. The memory mechanisms library changes its package name in the same change, and its [changelog](packages/memory_mechanisms/CHANGELOG.md) gives the import migration.
- Adopt the common QVR workspace layout: publishable members under `packages/`, the example client under `examples/`, and literate sources under each member's `src/`.
