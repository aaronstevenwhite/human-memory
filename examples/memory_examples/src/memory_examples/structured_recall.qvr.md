---
title: Structured responses in cued recall
description: Encode an ordered cue and use a bounded structural decoder to sample or score recall responses.
---

A cued recall task can record an omission, a single item, or a pair of items in the reported order. A pair given in reverse order is a different response. This example uses an alphabet of two items so that the full response law can be checked by enumeration.

The encoder folds each cue into a vector. When it reaches a pair it weights the second item twice as heavily as the first, so the representation can distinguish orders when the item codes differ. The decoder gives a conditional distribution over responses as a function of that vector. Its depth bound admits all seven responses, including repetitions and the omission. Both `recall` and `score` use the same law over this set.

```qvr
export syntax Response
    sorts
        Recall : object [dim=4]
        Word : object [dim=4]
        Name : data [dim=4, vocab=["a", "b"]]
    constructors
        Omission : -> Recall
        Item : Name -> Recall
        Ordered : Word, Word -> Recall
        Token : Name -> Word

encoder Encode : Response
    op Ordered(first, second) |-> first + 2.0 * second

decoder Decode : Response [depth=1, max_candidates=7]
    body |-> recursive

export instance random : Random

export define recall(cue : Response.Recall) : Response.Recall !{random} =
    let code <- Encode(cue)
    let law <- Decode.law(code)
    perform random.sample[Response.Recall](site("recall"), law)

export define score(cue : Response.Recall, response : Response.Recall) : LogWeight !{} =
    let code <- Encode(cue)
    let law <- Decode.law(code)
    return log_prob(law, response)
```

The example uses initial encoder and decoder parameters. The checks verify the response space, exercise sampling through the reference machine, and compare the authored scorer with the generated law. A fitted account would also have to explain how the cue representation depends on the studied items and on the interval before recall.

## Run a recall trial

The reference machine uses double precision for host calls with symbolic arguments. Initialize the encoder and decoder with the same dtype before loading the example.

```python
from pathlib import Path

import torch

from quivers.dsl import load
from quivers.structural.signature import Term

previous_dtype = torch.get_default_dtype()
try:
    torch.set_default_dtype(torch.float64)
    model = load(Path("src/memory_examples/structured_recall.qvr.md"))
    cue = Term(op="Ordered", args=(Term(op="Token", args=("a",)), Term(op="Token", args=("b",))))
    response = model.run("recall", cue, seed=481).value
    log_probability = model.run("score", cue, response).value
finally:
    torch.set_default_dtype(previous_dtype)
```
