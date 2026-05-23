# Module 7 Integrated Evaluation Report — Fine-Tuning vs. Pre-Trained Inference

> The Module 7 deliverable. Synthesizes Lab 7A (fine-tuning), Integration 7A (domain shift), Lab 7B (QA), and Integration 7B (summarization).
>
> **Replace this template's placeholders with your numbers and analysis. Each of the six numbered sections below is required.** Section 7 (Challenge Extensions) is optional — only required if you complete one or more challenge tiers from the learner guide.

---

## 1. Comparison Table

Paste your numbers from `metrics.json` (Lab 7A), `qa_metrics.json` (Lab 7B), and `summary_metrics.json` (this integration). The TA cross-checks that these match your submitted files.

| Task | Approach | Model | Training cost | Inference cost | Quality metric | Value |
|---|---|---|---|---|---|---|
| Sentiment classification (Lab 7A) | Fine-tuning | DistilBERT | ~30 min CPU + 3K labels | ~50 ms / example | Macro-F1 | 0.63 |
| Domain transfer (Integration 7A) | Fine-tuned model out-of-domain | (same) | already trained | ~50 ms / example | Domain-shift judgment | Significant performance drop; macro-F1 fell due to vocabulary mismatch and nuanced sentiment in news. |
| Extractive QA (Lab 7B) | Pre-trained inference | distilbert-base-cased-distilled-squad | 0 | ~50 ms / example | EM / token-F1 | 0.344 / 0.461 |
| Summarization (Integration 7B) | Pre-trained inference | distilbart-cnn-6-6 | 0 | ~3 sec / example | ROUGE-1 / 2 / L F1 | 0.368 / 0.158 / 0.266 |

## 2. Findings

3–5 bullet points characterizing what each approach excels at and where it breaks. Tied to your specific numbers.

- Fine-tuning produced a 0.63 macro-F1 on app-review sentiment but suffered visible domain-shift breakdown on tech news articles where sentiment expression is more nuanced (Integration 7A).
- Pre-trained QA achieved 0.344 EM / 0.461 token-F1 on the curated tech-news QA set; the model frequently extracts plausible but incorrect short spans from context when the question phrasing slightly deviates.
- Pre-trained abstractive summarization using DistilBART achieved 0.368 ROUGE-1 and 0.266 ROUGE-L F1, indicating reasonable overlap with human reference summaries, but struggled to capture all key claims without occasional hallucination or misattribution.

## 3. Faithfulness Check

Pick three summaries from `summary_predictions.csv` (one high-ROUGE, one mid-ROUGE, one low-ROUGE). For each:

- Quote the article excerpt and the predicted summary.
- Mark whether the summary is faithful (every claim in the summary appears in the article).
- Comment on what ROUGE caught or missed for this case.

### Example A — high ROUGE

> Article excerpt: (CNN) -- Acoustic rocker John Mayer has bowed out of a series of concerts after suffering from "something next to my vocal cords called a granuloma"... a condition that most often occurs in the lungs...
> Predicted summary: John Mayer has suffered from a granuloma, a small area of tissue inflammation in the lungs. The singer and songwriter said he had undergone months of monitoring. His soon-to-be-released album "Born and Raised" also will be delayed.
> ROUGE-1: 0.658; ROUGE-2: 0.451; ROUGE-L: 0.603
> Faithful? No. The summary hallucinated that the granuloma was "in the lungs", while the article explicitly states it was "next to my vocal cords". ROUGE entirely missed this fatal hallucination because the words "lungs" and "inflammation" overlap perfectly with the article text.

### Example B — mid ROUGE

> Article excerpt: LOS ANGELES, California (CNN) -- Heidi Newfield goes into Sunday's Academy of Country Music Awards with five nominations. It's more than any other female...
> Predicted summary: Heidi Newfield says she considers herself an underdog at Sunday's Academy of Country Music Awards. Newfield was the lead singer of the honky-tonk trio Trick Pony for 10 years. Her soulful debut album, "What Am I Waiting for," was released in August to stellar reviews.
> ROUGE-1: 0.353; ROUGE-2: 0.217; ROUGE-L: 0.329
> Faithful? Yes. The summary uses facts directly stated or implied in the text. ROUGE penalized it because the model focused on different details (her debut album and previous band) than the human reference (pursuing a solo career and taking advice about not being so nice).

### Example C — low ROUGE

> Article excerpt: Editor's note: CNN.com has a business partnership with CareerBuilder.com... Nate Torvik has mixed feelings about his upcoming graduation from Purdue University.
> Predicted summary: New grads are looking for jobs near their college or hometowns. Indianapolis, Philadelphia and Cincinnati are the top cities for new grads.
> ROUGE-1: 0.128; ROUGE-2: 0.000; ROUGE-L: 0.077
> Faithful? Yes, but completely misaligned with the reference. The reference summary mentions Naomi Campbell and Simon Cowell, revealing a severe mismatch in the reference dataset itself for this article. ROUGE correctly identifies that the predicted summary fails to cover the reference points, even though the prediction actually matches the article content better than the reference does!

## 4. Production Decision Matrix

For each scenario, recommend fine-tuning or pre-trained inference. **Justify with one specific sentence tied to your measured numbers.**

| Scenario | Recommendation | Justification |
|---|---|---|
| Real-time app store review triage dashboard for a product team | Fine-tuning | With 50ms latency and high macro-F1 (0.63) on in-domain data, a fine-tuned model offers the speed and specialized accuracy required for real-time triage. |
| Daily tech / entertainment news summary digest for an internal newsroom | Pre-trained inference | A zero-shot pre-trained summarizer avoids the high cost of collecting thousands of target-domain summaries while providing reasonable baseline performance (0.368 ROUGE-1) that humans can lightly edit. |
| Domain-expert QA on legal contracts | Fine-tuning | The pre-trained QA model's low Exact Match (0.344) demonstrates that out-of-domain pre-training is insufficiently precise for high-stakes legal fact extraction, necessitating fine-tuning on legal precedents. |

## 5. What You Would Do Differently

One paragraph on what you would change about your approach if you had a labeled summarization dataset for the tech/entertainment news domain. Be concrete — what investment would meaningfully change the numbers?

If provided with a labeled summarization dataset for the tech/entertainment news domain, I would invest in a faithfulness calibration model or a dedicated factual-consistency reward model. While fine-tuning a summarizer would likely improve ROUGE scores, our manual check revealed that even high-ROUGE summaries can contain dangerous hallucinations (e.g., misplacing a vocal cord condition in the lungs). Optimizing purely for reference overlap is insufficient; implementing an automated faithfulness audit during training would meaningfully improve the safety and reliability of the generated text.

## 6. Limits of the Evaluation

One paragraph on what these numbers do **not** tell you. Faithfulness, calibration, latency under load, etc. Pick the limits that matter most for the production scenarios in Section 4.

These numbers do not capture factual consistency or hallucination rates. ROUGE purely measures n-gram overlap and is entirely blind to fatal misattributions, as seen when our summarizer achieved an impressive 0.60 ROUGE-L while falsely stating a vocal cord injury was in the lungs. Furthermore, these single-request numbers (e.g., ~3 sec/example for summarization) do not reflect latency under load, which would be a critical bottleneck for a newsroom attempting to summarize hundreds of articles simultaneously.

---

<!--
Section 7 below is **optional** — only required if you complete one or more challenge tiers (see the integration's learner guide → "Challenge Extensions").
- Tier 1 — Cross-Modal Speech-to-Text → fill in Section 7.1
- Tier 3 — Summarizer Pareto Frontier → fill in Section 7.2
- Tier 2 — Faithfulness Audit at Scale → rewrites Section 3 above (does NOT add to Section 7)
Delete this Section 7 block if you are not completing any challenge tier.
-->

## 7. Challenge Extensions (optional)

### 7.1 — Cross-Modal Observation (Tier 1, if completed)

_(your paragraph + 3-clip "what the model heard wrong" table; also add a new row to the Section 1 comparison table using your corpus WER from `asr_metrics.json`)_

### 7.2 — Multi-Model Production Selection (Tier 3, if completed)

_(your Pareto-plot embed or precise prose description + per-scenario model recommendations grounded in measured ROUGE-L / latency from `model_comparison.csv`)_
