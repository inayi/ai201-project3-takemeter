# TakeMeter: Evaluating Discourse Quality in r/ArtificialInteligence

TakeMeter is a three-way Reddit comment classifier for the `r/ArtificialInteligence` community. The goal is to separate substantive reasoning from speculative hype and low-information reactions.

## Community

I chose `r/ArtificialInteligence` because it is active, topical, and unusually mixed in discourse quality. The same subreddit contains detailed technical discussion, speculative job-market doom, and short emotional replies, which makes it a strong fit for a discourse-quality labeling task.

## Label Design

The project uses three mutually exclusive labels:

- `analysis`: structured argument, concrete evidence, or a technical explanation that supports its conclusion.
- `hot_take`: a sweeping opinion, prediction, or speculation stated without enough evidence or reasoning.
- `reaction`: a short emotional response, sarcasm, agreement/disagreement, or low-information reply.

### Edge Cases

The border between `analysis` and `hot_take` is the main source of ambiguity. I used these rules during annotation:

- If a comment contains facts but jumps to a much larger conclusion without a reasoning chain, it is `hot_take`.
- If a comment is mostly emotion or dismissal with little explanation, it is `reaction`.
- If a comment cites a study, a specific number, or a clear mechanism and the conclusion follows from that evidence, it is `analysis`.

## Annotated Dataset

The final curated dataset contains 394 comments from the three saved Reddit threads.

- `analysis`: 51
- `hot_take`: 204
- `reaction`: 139

The dataset is imbalanced toward `hot_take`, which matches the subreddit's overall tone: a lot of comments are speculative or future-oriented, but comparatively fewer are truly analytical.

## Model and Baseline

- Base model: `distilbert-base-uncased`
- Fine-tuning platform: Google Colab with a T4 GPU
- Baseline: Groq zero-shot classification with `llama-3.3-70b-versatile`

### Evaluation Summary

The workspace includes a saved summary of the run in [evaluation_results.json](evaluation_results.json).

- Test set size: 60
- Baseline accuracy: 53.33%
- Fine-tuned accuracy: 61.67%
- Improvement: 8.33 percentage points

Baseline per-class metrics from Section 5:

| Label | Precision | Recall | F1-Score | Support |
| :--- | :--- | :--- | :--- | :--- |
| analysis | 0.50 | 0.50 | 0.50 | 8 |
| hot_take | 0.58 | 0.45 | 0.51 | 31 |
| reaction | 0.50 | 0.67 | 0.57 | 21 |

| Model | Overall Accuracy | `analysis` F1 | `hot_take` F1 | `reaction` F1 |
| :--- | :--- | :--- | :--- | :--- |
| Llama 3.3 (Baseline Zero-Shot) | 53.33% | 0.50 | 0.51 | 0.57 |
| Fine-tuned DistilBERT | 61.67% | 0.00 | 0.73 | 0.44 |

## Confusion Matrix

The fine-tuned model's test-set confusion matrix is shown below and also saved as [confusion_matrix.png](confusion_matrix.png).

![Fine-tuned Model Confusion Matrix](confusion_matrix.png)

```text
Actual \ Predicted | analysis | hot_take | reaction
analysis           |    0     |    8     |    0
hot_take           |    0     |   31     |    0
reaction           |    0     |   15     |    6
```

Interpretation:

- `analysis` was never predicted correctly on the test set.
- `hot_take` had the strongest recall and dominated the predictions.
- `reaction` had high precision when predicted, but low recall.

## Sample Classifications

The fine-tuned model's sample-level confidence scores were retained in the Colab run notes, and the values below come from the first few representative mistakes. They show that the model often made the wrong call with only moderate confidence, not with strong certainty.

| Sample text | Predicted label | Confidence | Why the prediction is reasonable |
| :--- | :--- | :--- | :--- |
| "Nah, AI is replacing people because CEOs think AI can replace people." | `hot_take` | 0.57 | It mirrors the training set's dominant pattern: a sweeping causal claim with no supporting chain of reasoning. |
| "the LLMs you have access the publicly are good, but not the best in the world. it's still a rapidly evolving technology and will continue to evolve. right now the \"thing\" to solve from my perspective..." | `hot_take` | 0.49 | The comment sounds reflective, but it still centers on a broad speculative claim about the direction of the field rather than evidence-backed analysis. |
| "Jobs aren’t zero sum. There are new jobs all the time." | `hot_take` | 0.55 | It is a compact claim about the labor market with no supporting mechanism or data. |
| "Don‘t hyperspecialize if you are afraid of AI" | `hot_take` | 0.48 | This is an imperative rule-of-thumb rather than a reasoned argument, so the model pushes it into the speculative bucket. |
| "Well... that's a good point. New fear unlocked." | `hot_take` | 0.48 | It is a reactionary acknowledgement of anxiety, but the model still leans toward the broader hot-take cluster because of the surrounding discussion context. |

## Wrong Predictions Analysis

These examples focus on the model's error pattern rather than just the output. In every case below, the model drifted toward `hot_take` when the human label was either `reaction` or `analysis`.

| Text | Actual | Predicted | Why wrong |
| :--- | :--- | :--- | :--- |
| "Nah, AI is replacing people because CEOs think AI can replace people." | `reaction` | `hot_take` | The model over-weighted the broad causal claim and missed that the comment is really a short, reactive assertion without supporting evidence or argument structure. |
| "the LLMs you have access the publicly are good, but not the best in the world. it's still a rapidly evolving technology and will continue to evolve. right now the \"thing\" to solve from my perspective..." | `analysis` | `hot_take` | The model treated the discussion of rapid evolution and future change as speculation, but the comment is actually making a structured, explanatory point about the current state of the field. |
| "Jobs aren’t zero sum. There are new jobs all the time." | `reaction` | `hot_take` | The model converted a short conversational reply into a prediction-style claim. The human label is `reaction` because the sentence is too brief and unsupported to count as real analysis or a substantive forecast. |

## Reflection

The biggest gap between my original design and the model's learned boundary is that I expected the model to separate *substance* from *style*. In practice, the fine-tuned DistilBERT mostly learned surface cues:

- Anything speculative or strongly future-oriented was pushed toward `hot_take`.
- Short replies and casual rebuttals often collapsed into `reaction`.
- The model failed to recover `analysis` reliably, even when the text contained real evidence.

That means the model learned a weak lexical approximation of the taxonomy rather than a deeper notion of argument quality. In particular, it struggled with the distinction between a well-supported counterargument and an opinion that simply sounds polished.

## AI Usage

I used AI in three places:

1. **Label stress-testing:** I asked an LLM to generate borderline examples so I could sharpen the label boundaries in `planning.md`.
2. **Annotation assistance:** I used an LLM to pre-label comments, then manually reviewed and corrected the tricky cases.
3. **Error analysis:** I used the confusion matrix and the model's misclassifications to identify the dominant failure mode after fine-tuning.

This report keeps the AI-assisted steps transparent while still treating the final label decisions and evaluation as human-reviewed project outputs.
