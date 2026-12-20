# Examples across packages

The packages of this workspace make no assumptions about grammars, semantic theories, or experiments. The examples here combine packages of this workspace. Examples that need only one package and its dependencies are part of that package instead.

| Example | What it shows | Packages from other workspaces |
|---|---|---|
| [Memory models in experimental tasks](memory_examples/README.md) | recognition, motor adaptation, and prospective memory, with the probability of every record | none |

## Run the examples

The example is a package of its own, `memory_examples`, which depends on `memory_mechanisms` and `interaction` by path. The workspace's release check tests it with the members, and it can also be run from its directory as its README describes.
