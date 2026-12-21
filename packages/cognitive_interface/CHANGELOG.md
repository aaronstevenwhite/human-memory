# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - Unreleased

### Added

- Define timed events, the prefix of a history available at a time, and
  processes evaluated on that prefix.
- Add times to the inputs, outputs, and observations of an `interaction` run,
  in the module `cognitive_interface.finite`.
- Add the `HistoryCut` signature, whose equation relates two successive time
  restrictions to one, and the `Observe` module, which evaluates a `Process`
  over any history that provides such a restriction.
- State the conditions for combining models and for connecting a grammar, a semantic theory or a parser, in the modules `cognitive_interface.composition` and `cognitive_interface.adapters`.
