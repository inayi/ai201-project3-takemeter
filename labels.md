# Labels for r/ArtificialInteligence Comments

This dataset uses three mutually exclusive labels.

## `analysis`
Structured reasoning, mechanism, caveats, evidence, or a balanced argument. A comment belongs here if it explains *why* something is true, compares alternatives, or offers a concrete chain of reasoning.

Examples of signals:
- specific tradeoffs or causal explanation
- references to workflow, policy, technical behavior, or domain constraints
- hedged claims supported by examples

Boundary rule:
- If a comment includes facts but its main conclusion is a large unsupported leap, it should **not** be `analysis`.
- If the comment is mostly opinion and only uses facts as decoration, label it `hot_take`.

## `hot_take`
Sweeping prediction, strong opinion, speculation, or a future claim stated without enough support.

Examples of signals:
- "everyone will..."
- "all jobs will..."
- "this will collapse..."
- AI doom / bubble / saturation claims without evidence

Boundary rule:
- If the comment makes a strong prediction but also gives a clear mechanism, caveat, or evidence chain, move it to `analysis`.
- If the comment is short but aggressively speculative, keep it `hot_take`.

## `reaction`
Short emotional response, agreement/disagreement, sarcasm, or low-information reply.

Examples of signals:
- brief assent or rejection
- jokes, frustration, hype, disbelief
- comments that react to another comment without adding a real argument

Boundary rule:
- If a short comment also contains a clear mechanism or evidence, prefer `analysis`.
- If it is short and opinionated but not explanatory, prefer `reaction`.

## Ambiguous Cases
When a comment sits on the boundary:
- evidence + unsupported conclusion -> `hot_take`
- emotion + no reasoning -> `reaction`
- explanation + causal structure -> `analysis`
