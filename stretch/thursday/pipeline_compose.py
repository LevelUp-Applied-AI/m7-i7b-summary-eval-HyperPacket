"""
Module 7 Week B — Thursday Stretch (Honors): Summarize-then-QA.

Composes the Integration 7B summarizer with the Lab 7B QA pipeline. You will
need the QA pipeline + EM/F1 functions from your Lab 7B `lab.py` — copy them
into `qa_utils.py` here, or import them via a path stub (see TODO below).

Implement the four TODO functions; see the stretch page for full task description.
"""

import json
import os
import sys

import pandas as pd

# Import the integration's summarizer functions
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import summarize  # noqa: E402

# QA pipeline + EM/F1 functions are NOT in this Integration 7B repo. Copy them
# from your Lab 7B `lab.py` into `stretch/thursday/qa_utils.py` so this script
# can import them. The autograder verifies these functions are callable; do not
# proceed without them.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import qa_utils  # noqa: E402  (provides build_qa_pipeline, predict_one, exact_match, token_f1, normalize_answer, get_qa_model_name)
except ImportError as e:
    raise ImportError(
        "qa_utils.py not found. Copy build_qa_pipeline, predict_one, exact_match, "
        "token_f1, normalize_answer, and get_qa_model_name from your Lab 7B lab.py "
        "into stretch/thursday/qa_utils.py."
    ) from e


def qa_full_article(qa, question: str, article: str, max_chunk: int = 384) -> str:
    """
    Run QA over the full article, chunking with overlap when it exceeds max_chunk tokens.

    Returns the answer span from the highest-scoring chunk.
    """
    words = str(article).split()
    if len(words) <= max_chunk:
        return qa_utils.predict_one(qa, question, article)
        
    best_score = -1.0
    best_answer = ""
    overlap = 64
    step = max_chunk - overlap
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + max_chunk])
        result = qa(question=question, context=chunk)
        if result['score'] > best_score:
            best_score = result['score']
            best_answer = result['answer']
    return best_answer


def qa_via_summary(qa, summ, question: str, article: str, max_summary_length: int = 120) -> str:
    """
    Summarize the article first, then run QA on the summary.

    Returns the answer string. Uses Integration 7B's summarize_one (do_sample=False, num_beams=4).
    """
    summary = summarize.summarize_one(summ, article, max_length=max_summary_length)
    return qa_utils.predict_one(qa, question, summary)


def evaluate_strategies(qa, summ, test_set: pd.DataFrame, articles_df: pd.DataFrame) -> dict:
    """
    Run both strategies on every row of the test set; compute per-strategy EM/F1.

    Returns:
        {
          "strategy_a": {"em": float, "f1": float, "n": int},
          "strategy_b": {"em": float, "f1": float, "n": int},
          "predictions": [
            {qid, question, strategy_a_pred, strategy_b_pred, gold_answer,
             strategy_a_em, strategy_a_f1, strategy_b_em, strategy_b_f1},
            ...
          ],
        }
    """
    predictions = []
    a_em, a_f1, b_em, b_f1 = [], [], [], []
    
    for _, row in test_set.iterrows():
        qid = row['qid']
        question = row['question']
        gold_answer = str(row['gold_answer'])
        article_id = row['article_id']
        
        article_text = articles_df[articles_df['article_id'] == article_id].iloc[0]['text']
        
        pred_a = qa_full_article(qa, question, article_text)
        pred_b = qa_via_summary(qa, summ, question, article_text)
        
        em_a = qa_utils.exact_match(pred_a, gold_answer)
        f1_a = qa_utils.token_f1(pred_a, gold_answer)
        em_b = qa_utils.exact_match(pred_b, gold_answer)
        f1_b = qa_utils.token_f1(pred_b, gold_answer)
        
        a_em.append(em_a)
        a_f1.append(f1_a)
        b_em.append(em_b)
        b_f1.append(f1_b)
        
        predictions.append({
            "qid": qid,
            "question": question,
            "strategy_a_pred": pred_a,
            "strategy_b_pred": pred_b,
            "gold_answer": gold_answer,
            "strategy_a_em": em_a,
            "strategy_a_f1": f1_a,
            "strategy_b_em": em_b,
            "strategy_b_f1": f1_b,
        })
        
    n = len(test_set)
    return {
        "strategy_a": {"em": sum(a_em)/n if n else 0, "f1": sum(a_f1)/n if n else 0, "n": n},
        "strategy_b": {"em": sum(b_em)/n if n else 0, "f1": sum(b_f1)/n if n else 0, "n": n},
        "predictions": predictions
    }


def main() -> None:
    """Load test set + articles, build pipelines, run both strategies, write artifacts."""
    test_set = pd.read_csv("stretch/thursday/qa_test_set.csv")
    articles_df = pd.read_csv("data/tech_news_articles.csv")

    qa = qa_utils.build_qa_pipeline(qa_utils.get_qa_model_name())
    summ = summarize.build_summarizer(summarize.get_summarizer_model_name())

    result = evaluate_strategies(qa, summ, test_set, articles_df)

    pred_df = pd.DataFrame(result["predictions"])
    pred_df.to_csv("stretch/thursday/compose_predictions.csv", index=False)

    metrics = {
        "strategy_a": result["strategy_a"],
        "strategy_b": result["strategy_b"],
        "qa_model": qa_utils.get_qa_model_name(),
        "summarizer_model": summarize.get_summarizer_model_name(),
    }
    with open("stretch/thursday/compose_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Strategy A (full-article QA) — EM={result['strategy_a']['em']:.4f}, F1={result['strategy_a']['f1']:.4f}")
    print(f"Strategy B (summarize-then-QA) — EM={result['strategy_b']['em']:.4f}, F1={result['strategy_b']['f1']:.4f}")


if __name__ == "__main__":
    main()
