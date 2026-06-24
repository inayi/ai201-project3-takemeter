# Project Plan: TakeMeter (r/ArtificialInteligence)

## 1. Community
* **Chosen Community:** [r/ArtificialInteligence](https://www.reddit.com/r/ArtificialInteligence/)
* **Reason for Choice:** This subreddit is a melting pot of AI enthusiasts, developers, and general users. Because the background of the users varies significantly, the discourse quality ranges from deeply rigorous technical analysis to hyper-speculative doomerism and low-effort emotional rants. This wide variance makes it an ideal environment for a text classification task evaluating discourse quality.

---

## 2. Labels
We define three mutually exclusive and exhaustive labels to classify the quality and nature of the posts/comments:

1. **`analysis`**
   * *Definition:* The post makes a structured argument or evaluation backed by technical facts, specific benchmarks, code snippets, or official source citations.
   * *Example 1:* "I benchmarked Claude 3.5 Sonnet vs GPT-4o on a codebase with 50k tokens; here is the precision/recall breakdown on edge cases..."
   * *Example 2:* "According to the latest copyright ruling on fair use training data, the legal liability falls on the platform rather than the end-user because..."

2. **`hot_take`**
   * *Definition:* A bold, highly opinionated, or speculative claim stated without verifiable evidence or structured logical reasoning.
   * *Example 1:* "All software engineering jobs will completely disappear by 2028, everyone needs to pivot to manual labor now."
   * *Example 2:* "OpenAI already achieved internal AGI a year ago and they are purposely throttling the public models to maximize profit."

3. **`reaction`**
   * *Definition:* An immediate, low-information emotional response, superficial comment, or expression of personal feeling (anxiety, hype, frustration) without any attempt to build an argument.
   * *Example 1:* "Wow, this is absolutely insane! We are living in the future."
   * *Example 2:* "Great, another AI marketing scam. I'm so sick of these hype cycles."

---

## 3. Hard Edge Cases
* **The Ambiguous Scenario:** A post that uses technical jargon or a single data point (resembling `analysis`), but uses it purely as a decorative tool to mask a speculative or sensationalized personal opinion (resembling `hot_take`).
  * *Example:* "GPT-4o's context window is 128k, which proves that AI has already surpassed the human short-term memory capacity and we are losing control."
* **Decision Rule:** If the post provides verifiable facts but the *core conclusion* relies on a massive logical leap without structured reasoning, it will be labeled as **`hot_take`**. To be labeled as **`analysis`**, the evidence must directly support the scope of the conclusion drawn.
* **Real Case 1:** "Nice try. Nope. Because effort. Do you think most people have time for that outside TikTok and Netflix? Nope."
   * *Decision & Rationale:* Labeled as **`reaction`** because it is a short dismissive rebuttal with sarcasm and repetition. It does not build a substantive causal argument.
* **Real Case 2:** "assuming this is referencing the METR RCT (arxiv.org/abs/2507.09089) those numbers are real, but they're being stripped of important context. the 19% slowdown was measured across 16 developers working on large, mature codebases they'd spent an average of 5 years on. the confidence interval alone runs from +2% to +39%, which is statistically significant but a long way from a precise universal claim."
   * *Decision & Rationale:* Labeled as **`analysis`** because it cites a specific study, sample size, confidence interval, and methodological limitations. The evidence directly supports the conclusion.
* **Real Case 3:** "If AGI is getting here in 2027-2028 as most predictions seem to point out, we're truly fucked."
   * *Decision & Rationale:* Labeled as **`hot_take`** because it is a sweeping future prediction with a catastrophic tone and no supporting chain of reasoning.

---

## 4. Data Collection Plan
* **Source:** Public posts and comment threads from [r/ArtificialInteligence](https://www.reddit.com/r/ArtificialInteligence/). I will target high-engagement threads (sorted by `Top -> Past Month` or `Past Year`) covering tools releases, job anxiety, and AI ethics.
* **Target Sample Size:** At least 200 examples in total. The final curated dataset contains 394 comments.
* **Label Distribution:** `analysis` = 51, `hot_take` = 204, `reaction` = 139.
* **Imbalance Mitigation:** If after initial gathering one label (e.g., `reaction`) exceeds 70%, I will intentionally filter for long-form posts or specific keyword searches like "benchmarks" or "paper" to boost the underrepresented `analysis` class.

---

## 5. Evaluation Metrics
* **Accuracy:** To measure the overall percentage of correct predictions across the entire test set.
* **Per-Class F1-Score:** Since the dataset might have mild imbalances, F1-score (the harmonic mean of precision and recall) will be critical to ensure the model doesn't over-predict the majority class and can reliably distinguish the subtle boundary between `analysis` and `hot_take`.
* **Confusion Matrix:** To track directional errors (e.g., how often the model mistakes a heavy `hot_take` for actual `analysis`).

---

## 6. Definition of Success
* **Deployment Threshold:** For this classifier to be genuinely useful as a community moderation or filtering tool, it must achieve:
  * An overall **Accuracy ≥ 75%**.
  * A **Per-Class F1-Score ≥ 0.70** for both `analysis` and `hot_take`. 
* *Note:* A baseline random guesser for 3 classes would achieve ~33%. If the fine-tuned DistilBERT beats the zero-shot Llama 3.3 baseline and hits these thresholds, it will be considered a success.

---

## 7. AI Tool Plan
* **Label Stress-Testing:** I used an LLM to generate borderline examples and compared them against the decision rules before freezing the final taxonomy.
* **Annotation Assistance:** I used an LLM to pre-label comments, then manually corrected the cases that were sarcastic, overly speculative, or too context-dependent to trust automatically.
* **Error Analysis:** After the first evaluation pass, I used the confusion matrix and misclassified samples to identify the model's main failure mode: it over-predicts `hot_take` and misses the finer distinction between `analysis` and `reaction`.