# Summarize-then-QA — Trade-Off Analysis Memo

> Replace each placeholder section. Memo target: ~1.5 pages. The TA rubric rewards quantitative thresholds and concrete examples.

## 1. Test Set Design

- Total questions: 20
- Article types chosen: Long articles (over 500 words, some over 1000 words), primarily news reports, fashion profiles, and tech editorials, to test chunking versus summarization on texts that easily exceed the 384-token QA limit.
- Question types: Factual (dates/numbers), entity-attribution (names/companies), and deep-in-document questions targeting specific facts likely to be pruned by summarization.
- Why these choices: Long articles force the models to apply their windowing/summarization strategies. Factual and entity-based questions provide clear gold answers that are sensitive to omission, perfectly illuminating the trade-off between keeping all text (chunking) versus distilling the main point (summarization).

## 2. Strategy A Results — QA on the Full Article (with Chunking)

- Aggregate EM: 0.900; Aggregate F1: 0.973
- Where Strategy A wins: Strategy A dominated on specific factual and entity questions. For example, Q: "How many grenades were thrown into the casino building?" (qid=4) Strategy A correctly found "three" while B answered "40" because the summary omitted the grenade count but kept the death toll. Q: "What is the name of the blogging network Chris Pirillo is president of?" (qid=9) Strategy A found "Lockergnome.com", capturing evidence deep in the article.
- Where Strategy A loses: Strategy A only lost slightly on exact match boundaries (e.g., answering "97 percent five-year" instead of "97 percent" for qid=2), but overall it captured almost all necessary evidence by preserving the full text across overlapping chunks.

## 3. Strategy B Results — QA on the Summary

- Aggregate EM: 0.350; Aggregate F1: 0.350
- Where Strategy B wins: Strategy B successfully answered top-of-document and high-level questions (e.g., "Who is the honorary chairman of the Avon Foundation?" qid=1), where the core subject was preserved in the summary. However, it did not beat Strategy A on any questions in this set.
- Where Strategy B loses: Strategy B lost on almost all specific, deep-in-document questions. When the question asks for a specific date (e.g., "When was Roberto Cavalli born?" qid=5), the summary drops this biographical detail entirely, causing the QA model to hallucinate or pick an adjacent entity.

## 4. Faithfulness Analysis (Strategy B)

**Required:** at least one example where the summary omitted the evidence Strategy B needed to answer correctly.

> Article (excerpt): "According to the Avon Foundation Breast Cancer Crusade, there is a 97 percent five-year survival rate when breast cancer is caught before it spreads to other parts of the body."
>
> Summary: The summarization pipeline condenses this to a high-level overview of Reese Witherspoon's role and the threat of breast cancer, entirely omitting the specific survival rate statistic.
>
> Question: What is the survival rate when breast cancer is caught before it spreads?
> Strategy B prediction: three years
> Gold: 97 percent
>
> What was lost in summarization: The specific numerical statistic (97 percent) was lost because the summarizer prioritized the overarching narrative (Witherspoon's advocacy) over granular facts. Without this evidence in the context, the QA model hallucinates "three years", pulled from adjacent but irrelevant text in the summary.

## 5. Recommendation

Specify quantitative thresholds for when to use each strategy. Anchor in your measured numbers.

| Use Strategy A when… | Use Strategy B when… |
|---|---|
| Article > 500 tokens AND question requires specific factual retrieval (e.g. dates, numbers, distinct entities). | Article > 1500 tokens AND the question is a high-level, top-of-document query where extreme latency constraints matter more than perfect recall. |

Justification: Strategy A is highly accurate (EM=0.90) because it preserves all evidence via overlapping chunks, making it necessary for fact-based queries. Strategy B suffers a massive accuracy drop (EM=0.35) due to evidence pruning during summarization, so it should only be used when compute savings are strictly required and the query targets the primary topic of the document.
