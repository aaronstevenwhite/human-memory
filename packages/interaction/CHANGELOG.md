# Changelog

## 0.1.0

- Define weighted branches over a model's next state and action, with
  normalization, sequential composition, and interruption.
- Run a finite model through a task that chooses each input from the actions
  so far, and return every path with its probability, in the module
  `interaction.runs`.
- Compute the probability of the paths that satisfy a condition.
