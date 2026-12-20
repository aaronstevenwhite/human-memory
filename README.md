# Human Memory

Experiments on human memory ask people to learn something and later to recognize it, recall it, or act on it. Theories of memory differ in what they say is stored and how it is retrieved, but an experiment observes only the responses, and two theories that store different things can predict the same ones. To compare theories, we thus need to compute what each predicts for everything that an experiment records.

This workspace provides [QVR](https://quivers.dev/reference/qvr/) packages for doing so. One has the operations from which models of memory are built, one runs a model through a task that responds to it, and one states when information becomes available, so that a model of memory can be connected to models of other cognitive systems, such as a parser. Each can be installed separately.

The packages are [literate programs](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically and gives the source of each, and `qvr test` checks the examples.

## Getting started

Use Python 3.14 and Quivers 0.92.0 with its `layers` extra. In this checkout, `qvr ci layout` lists the members. The [first client](examples/memory_examples/src/memory_examples.qvr.md) gives the expected result of its calculation.

## Packages

| Member | Purpose | Direct siblings |
| --- | --- | --- |
| [`memory_mechanisms`](packages/memory_mechanisms/README.md) | Human Memory | None |
| [`interaction`](packages/interaction/README.md) | The joint law of a model's next state and action as weighted branches, with normalization, sequential composition, interruption and the mass of a condition. | None |
| [`cognitive_interface`](packages/cognitive_interface/README.md) | Events with occurrence and availability times, and processes that connect parsing, memory and vision models using only available information. | `interaction` |

## Examples

- [Memory examples](examples/memory_examples/src/memory_examples.qvr.md) uses `examples/memory_examples`. Run `qvr ci source --member memory_examples` to check the client.

## Development

Run `qvr ci layout` at the workspace root and `qvr ci source --member MEMBER` for each member and registered application. The source check stages sibling dependencies by path and runs the literate examples. Reusable libraries resolve their dependencies afresh.

### Packages

| Package | What it provides |
|---|---|
| [`memory_mechanisms`](packages/memory_mechanisms/README.md) | associations, traces, temporal context, interference, motor adaptation, and response rules |
| [`interaction`](packages/interaction/README.md) | the probability of every record that a model can produce in a task, including tasks that respond to the participant |
| [`cognitive_interface`](packages/cognitive_interface/README.md) | timed information and the part of it available at each moment, for connecting models of different systems |

`cognitive_interface` depends on `interaction`, and `memory_mechanisms` and `interaction` depend only on the standard library of Quivers.

### Examples

Each package includes examples that need only the package and its dependencies. The [examples across packages](examples/README.md) combine them: models from `memory_mechanisms` in experimental tasks run by `interaction`.

### Use a package

Install Quivers with the `layers` extra using Python 3.14 or later, and run `qvr add` with the name of a package from the directory containing your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/memory_mechanisms
```

The [release guide](README.md) describes how versions are checked and published.

[MIT license](LICENSE)

## Releases

The workspace identifier is `human_memory`. The GitHub repository is [`aaronstevenwhite/human-memory`](https://github.com/aaronstevenwhite/human-memory).

A workspace release records its Git commit and the selected version of each
member. Set member versions in their `qvr.toml` files and the workspace
version in `.github/qvr-ci.toml`.

### What needs to be available first?

The workspace must be in the public `aaronstevenwhite/human-memory` repository that
`.github/qvr-ci.toml` names, since consumers fetch member sources at the
published Git commit. The Quivers version that the setup action pins must be
available on PyPI.

### What runs before a release?

On pull requests and pushes to `main`, the layout job checks the member
manifests. The source job builds each member, and the example
package `examples/memory_examples` that `[source]` in `.github/qvr-ci.toml` lists,
against its path-linked siblings and runs its literate checks on Linux and
macOS. The setup action
names the released Quivers version.

### What happens when I publish a GitHub release?

1. Set each changed member's version and changelog, raise dependency
   minimums where required, and set the workspace version in
   `.github/qvr-ci.toml`.
2. Merge to `main` and wait for the layout job and every source job
   to pass on the merge commit.
3. Tag that commit `vMAJOR.MINOR.PATCH` and publish a stable GitHub
   release. For the initial release, save the notes as `release-notes.md`
   and use these commands.

   ```sh
   git tag -a v0.1.0 -m "memory 0.1.0"
   git push origin v0.1.0
   gh release create v0.1.0 --verify-tag --title "memory 0.1.0" --notes-file release-notes.md
   ```

4. The verified-tag job writes a publication plan, and the publisher then
   writes the member records before the workspace record. Publication starts
   without an approval step, so publish the GitHub release only when the
   members are ready.
5. The public verification job installs the published workspace and its
   members in a fresh consumer.

A publication resumed after an interruption reuses records that already
match the plan's source and versions.

### Which credential does GitHub need?

Set `QVR_ATPROTO_APP_PASSWORD` as a secret in the `package-index`
environment using a dedicated app password for `aaronstevenwhite.io`. Configure the
environment to permit only version tags.
Only the publishing step receives the password. The Quivers reference explains
[package publication and grants](https://quivers.dev/reference/qvr/packages/#publish-and-grant-a-name).

See the [workspace changelog](CHANGELOG.md) for changes shared by its members.

## License

[Workspace license](LICENSE). Member READMEs identify their applicable licenses.
