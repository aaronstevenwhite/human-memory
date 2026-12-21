# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - Unreleased

### Added

- Define weighted branches over a model's next state and action, with
  normalization, sequential composition, and interruption, in the module
  `interaction`.
- Run a finite model through a task that chooses each input from the actions
  so far, and return every path with its probability, in the module
  `interaction.runs`.
- Compute the probability of the paths that satisfy a condition with
  `interaction.runs.probability`.
