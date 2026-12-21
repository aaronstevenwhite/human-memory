# Human Memory

Experiments on human memory ask people to learn something and later to recognize it, recall it or act on it. Theories of memory differ in what they say is stored and how it is retrieved, but an experiment observes only the responses, and two theories that store different things can predict the same ones. Comparing theories thus requires computing what each predicts for everything that an experiment records.

This workspace provides [QVR](https://quivers.dev/reference/qvr/) packages for doing so. One has operations from which models of memory are built, one runs a model through a task that responds to it, and one states when information becomes available, so that a model of memory can be connected to models of other cognitive systems, such as a parser. Each can be installed separately.

The packages are [literate programs](https://quivers.dev/reference/qvr/literate-modules/). Each module states its definitions mathematically and gives the source of each, and `qvr test` checks the examples.

## Getting started

The collection covers mechanisms of memory, the probability of a task record, and the timing of information between models. It surveys more published models than it implements end to end. A test in a module checks one operation at stated parameters, a reduction in `memory_mechanisms` is an argument made by hand about one stated experiment, and no package reproduces a published fit. The `memory_mechanisms` [coverage tables](packages/memory_mechanisms/src/memory_mechanisms/coverage.qvr.md) say which kind of support each published model has.

Use Python 3.14 and Quivers 0.92.0 with its `layers` extra, which is the configuration that the workspace's checks run. To use one package in a project of your own, install Quivers and run `qvr add` with the package's name from the directory that contains your project's `qvr.toml`, as in the following commands.

```sh
python -m pip install 'quivers[layers]>=0.91'
qvr add @aaronstevenwhite.io/memory_mechanisms
```

In a checkout, `qvr ci layout` at the workspace root lists the members, and `qvr ci source --member memory_examples` builds the [first client](examples/memory_examples/src/memory_examples.qvr.md) against the packages in the checkout and runs its checks. The expected result is that every example passes. The client's first calculation, the probability of two "old" responses to one incompletely stored event, is $1/4$.

## Packages

The following table lists the members in the order of the workspace manifest, with the purpose of each and the siblings it depends on directly. None has an optional integration.

| Member | Purpose | Direct siblings |
| --- | --- | --- |
| [`memory_mechanisms`](packages/memory_mechanisms/README.md) | Associations, traces, temporal context, interference, motor adaptation and response rules, as separate operations from which a model of memory is assembled. | None |
| [`interaction`](packages/interaction/README.md) | The joint law of a model's next state and action as weighted branches, with normalization, sequential composition, interruption and the mass of a condition, and the probability of every record that a model can produce in a task, including a task that responds to the participant. | None |
| [`cognitive_interface`](packages/cognitive_interface/README.md) | Events with occurrence and availability times, and processes that connect parsing, memory and vision models using only available information. | `interaction` |

`memory_mechanisms` and `interaction` depend only on the standard library of Quivers. `interaction` is the common task machinery, so a client still writes the task and the memory model, and `cognitive_interface` is a bridge between models, each of which needs its own statement of what it covers.

## Examples

- [Memory examples](examples/memory_examples/src/memory_examples.qvr.md) places memory models in experimental tasks and computes the probability of every record, for recognition, motor adaptation, prospective memory and cued recall. It uses `memory_mechanisms` and `interaction`, and its source is `examples/memory_examples`. Run `qvr ci source --member memory_examples` at the workspace root to check it.

The client combines more than one package of the workspace. Each package also includes examples that need only the package and its dependencies.

## Development

The workspace root holds `qvr-workspace.toml`, which lists the publishable members under `packages/`, and `.github/qvr-ci.toml`, which registers the client under `examples/` for the source check. Each member has its own `qvr.toml`, README, changelog and license.

Run `qvr ci layout` at the workspace root to check the member manifests, and `qvr ci source --member MEMBER` for each member and for the registered client. The source check stages sibling dependencies by path and runs the literate examples. Reusable libraries carry no lockfile and resolve their dependencies afresh. The checks need no data and run on Linux and macOS.

## Releases

The workspace identifier is `human_memory`, and the GitHub repository is [`aaronstevenwhite/human-memory`](https://github.com/aaronstevenwhite/human-memory). The [workspace changelog](CHANGELOG.md) records the changes shared by the members.

A workspace release records its Git commit and the selected version of each member. Set member versions in their `qvr.toml` files and the workspace version in `.github/qvr-ci.toml`.

### Prerequisites

The workspace must be in the public `aaronstevenwhite/human-memory` repository that `.github/qvr-ci.toml` names, since consumers fetch member sources at the published Git commit. The Quivers version that the setup action pins must be available on PyPI.

### Checks before a release

On pull requests and pushes to `main`, the layout job checks the member manifests. The source job builds each member, and the example package `examples/memory_examples` that `[source]` in `.github/qvr-ci.toml` lists, against its path-linked siblings and runs its literate checks on Linux and macOS. The setup action names the released Quivers version.

### Publishing a release

1. Set each changed member's version and changelog, raise dependency minimums where required, and set the workspace version in `.github/qvr-ci.toml`.
2. Merge to `main` and wait for the layout job and every source job to pass on the merge commit.
3. Tag that commit `vMAJOR.MINOR.PATCH` and publish a stable GitHub release. For the initial release, save the notes as `release-notes.md` and use these commands.

   ```sh
   git tag -a v0.1.0 -m "memory 0.1.0"
   git push origin v0.1.0
   gh release create v0.1.0 --verify-tag --title "memory 0.1.0" --notes-file release-notes.md
   ```

4. The verified-tag job writes a publication plan, and the publisher then writes the member records before the workspace record. Publication starts without an approval step, so publish the GitHub release only when the members are ready.
5. The public verification job installs the published workspace and its members in a fresh consumer.

A publication resumed after an interruption reuses records that already match the plan's source and versions.

### Publishing credential

Set `QVR_ATPROTO_APP_PASSWORD` as a secret in the `package-index` environment using a dedicated app password for `aaronstevenwhite.io`. Configure the environment to permit only version tags, so that only the publishing step receives the password. The Quivers reference explains [package publication and grants](https://quivers.dev/reference/qvr/packages/#publish-and-grant-a-name).

## License

The workspace is distributed under the MIT License. The [license file](LICENSE) names Aaron Steven White as the copyright holder, and each member's README links the license file distributed with that member.
