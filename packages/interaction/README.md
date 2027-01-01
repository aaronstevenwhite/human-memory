# Interaction

In many experiments the next input depends on the participant's last response, and so the probability of a record depends on a model of the participant and on the task together. `interaction` provides [QVR](https://quivers.dev/reference/qvr/) definitions that describe the two separately and compute the probability of a record exactly. A model and a task with finitely many states are two weighted relations, and their join gives the probability. A model with continuous or timed states is a program, and its weight gives the probability.

The package is a [literate program](https://quivers.dev/reference/qvr/literate-modules/). Its modules state each definition mathematically beside the code and include examples that `qvr test` checks.

## Getting started

The package supplies the signatures and the join, and the client writes the model and the task, as the two relations of a session or as a program. The package requires Quivers 0.100 or later with the `layers` extra, on Python 3.14 or later, and depends only on the standard library of Quivers.

In a checkout of this workspace, set the `interaction` dependency of your project to the path of this package and run `qvr lock`. To use the registry name instead, run the following commands from the directory that contains your project's `qvr.toml`.

```sh
python -m pip install 'quivers[layers]>=0.100'
qvr add @aaronstevenwhite.io/human_memory/interaction
```

Then import the root module in a QVR module, for instance with `import interaction as K`. The [first worked example](src/interaction/examples/weighted_response.qvr.md) is a checked module that reads the probability of one action as the weight of a program that observes it.

## Interface

The principal abstraction is the signature `Recorded`: a family `Record` of records and a computation `probability` from a record to a real number. A step of a model is a joint law $K(s', a \mid s, i)$ of the next state $s'$ and the response $a$, given the state $s$ and the input $i$, and the two kinds of instance of `Recorded` differ in how they state it.

For a model and a task with finitely many states, inputs, and responses, the client writes an instance of the signature `Session`. Each arc of its relation `answer` has the weight $K$ of one step, and its relation `task` reads the responses and offers the next input. `Run(P)` joins the two and gives a record of responses its probability, $\prod_n K(s_{n+1}, a_n \mid s_n, i_n)$ summed over the paths of states that spell it and over the inputs that the task could offer.

For a model whose state is continuous or whose inputs arrive at real times, the client writes a program and implements `Recorded` with its weight. In a program, the sequential composition $K \mathbin{;} L$ of two steps and the interruption of a step with probability $q$ are `marginalize` blocks, which the module [`interaction`](src/interaction.qvr.md#operations-on-a-step) states and tests for fixed outcomes. The package exports neither as a definition, since a program cannot draw over the alphabet of a signature parameter.

The following table links the two public modules and lists what each exports.

| Module | Definitions | What they compute |
|---|---|---|
| [`interaction`](src/interaction.qvr.md) | `Recorded`, `Mass` | the probability of a record of a model in a task, and the total probability of a list of records |
| | `Session`, `Run` | a model with joint weights $K(s', a \mid s, i)$ and its task as two Markov relations, and their join, whose weight is the probability of a record of responses |
| | `Obligation` | the check, from the task alone, that the weight of an offered input does not depend on the response to that input |
| [`interaction.runs`](src/interaction/runs.qvr.md) | `AttemptRate`, `Outcomes`, `Attempts` | the attempts task, in which an item is attempted until it succeeds, as a session over a module that holds the rate of success |
| | `Quarter`, `AttemptRuns` | the rate $1/4$, and the records of the attempts task with their probabilities at that rate |

Every exported computation has the empty effect row `!{}`, and none returns a failure as a value. The type checker establishes that an instance of `Recorded` or `Session` declares what its signature requires at the declared types. It does not establish that the weights of a session are the probabilities of its model and task, which is an obligation of the client.

A session owes one further obligation: the task's weight for an input may depend on the responses before it but not on the response to that input. `Obligation(P)` checks it from the task alone. When the task keeps the obligation, the probabilities of the records of one horizon sum to one up to floating-point rounding. The join does not enforce it, and the records of a task that breaks it have probabilities that sum to more than one.

A record that the model and the task cannot produce together has probability exactly zero, and a run whose weights are not those of a law stops with an error. When it runs, a program refuses a law with a negative or nonfinite weight or a total other than one. A relation refuses an arc weight that is negative or nonfinite, a record with a symbol outside its alphabet, and a record beyond the limits of `std.strings`. `Mass(R).total` does not remove duplicates from its list.

The client chooses the alphabets, the states and arc weights of the two relations, and the records whose probabilities it sums. One signature holds both relations because two signatures cannot share an alphabet, and so each session declares its own task. The module [`interaction`](src/interaction.qvr.md#references) lists the one published source that the package cites.

- The [examples in experimental tasks](https://github.com/aaronstevenwhite/human-memory/blob/v0.1.0/examples/memory_examples/src/memory_examples.qvr.md) of this workspace use these definitions with models from `memory_mechanisms` in recognition, motor adaptation, and prospective memory.
- `cognitive_interface` adds time to the interaction of a model with a task in its module [`cognitive_interface.finite`](../cognitive_interface/src/cognitive_interface/finite.qvr.md), in which a timed model is a program whose weight is the probability of a record.

## Examples

- [Reading a weighted response](src/interaction/examples/weighted_response.qvr.md) reads the probability of one action as the weight of a program that observes it. With a weight of $3/4$ for recalling an item against $1/4$ for omitting it, the program's weight at the recall action is $3/4$.

## Checks

From this directory, the following commands resolve the dependencies, build the package and run every `test` in the literate modules.

```sh
qvr lock
qvr build --offline
qvr test --no-cache src
```

The tests run in float64. They compare each positive probability with a closed form to within $10^{-15}$, require each impossible outcome or record to have probability exactly zero, and compare the gaps and totals of the obligation exactly. A passing run establishes the stated values for the following cases.

- A sequential composition has probability $5/16$.
- An interruption is checked at $q = 1/4$, $q = 1$, and $q = 0$.
- The two records of one response have total probability two under a task that reads the response to its own offer, and one under a task that keeps the obligation.
- The gap of the obligation is 1 for the first of those tasks and 0 for two tasks that keep it.
- At a rate of $1/4$, a first success on the first, second, and third attempt has probability $1/4$, $3/16$, and $9/64$, and the truncated record of three failures has probability $27/64$.
- Those four records have a total probability of one.
- At a rate of $1/2$, a first success on the first and second attempt has probability $1/2$ and $1/4$, and three failures have probability $1/8$.
- Three records that the task cannot produce each have probability zero.
- In a property, the attempts task keeps the obligation at every pair of words of one or two responses that differ in the last response.

A QVR test cannot require a run to stop with an error, and so [`checks/test_refusals.py`](checks/test_refusals.py) drives those runs from Python. From this directory, `python -m pytest -q checks` runs it. It requires an error for an interruption probability outside $[0, 1]$, a gate whose weights total zero, a gate with an infinite weight, the attempts task at a rate of $3/2$, a record with an unknown symbol, and a record with as many symbols as `std.strings` allows states. It also requires the empty record, the longest record whose states fit that limit, a valid interruption, and the sequential composition to run.

The check reads the number of states from the limits of `std.strings`, which is 4096 by default, so that the refused record has 4096 symbols and the accepted one 2047. A record of $n$ symbols has $n + 1$ positions, and its query visits two states at each, so that the longest record that fits satisfies $2(n + 1) \le 4096$. The runs that no module of the package states are in the fixture package `interaction_refusals` under `checks/fixtures`, which has its own `qvr.toml`, because `qvr test` in a package cannot test a module outside that package's namespace. At the workspace root, `qvr ci source --member interaction` stages the dependencies and runs the same checks.

## Versions

The manifest gives version 0.1.0 and requires Quivers 0.100 or later. The workspace's continuous integration checks the package against Quivers 0.100.0 on Python 3.14. The registry name is `@aaronstevenwhite.io/human_memory/interaction`. See the [changelog](CHANGELOG.md) for the changes in each version.

## License

The package is distributed under the MIT License. The [license file](LICENSE) names Aaron Steven White as the copyright holder.
