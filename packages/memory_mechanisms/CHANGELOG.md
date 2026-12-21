# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - Unreleased

### Added

- Define association matrices, sums of traces weighted by their match to a
  cue, the MINERVA 2 echo over a matrix of traces, and base-level activation
  over a vector of ages.
- Define the drift of temporal context, for one input and as a scan over a
  list of inputs, and binding and cued activation for direct retrieval in an
  interference model of working memory.
- Define motor adaptation with several rates of learning, for one trial and as
  a scan over a schedule, and two response rules: ratings from a vector of
  criteria and retrieval against a noisy threshold.
- Document reductions between models, fixed-size summaries for retrieval, the coverage of published models in nine domains, and the survey behind it, in the modules `memory_mechanisms.reductions`, `memory_mechanisms.summaries`, `memory_mechanisms.coverage` and `memory_mechanisms.survey`.

### Changed

- **Breaking.** The package name is `memory_mechanisms`, replacing `human_memory`. Change each `human_memory` dependency key and import to `memory_mechanisms`, then regenerate the lockfile.
