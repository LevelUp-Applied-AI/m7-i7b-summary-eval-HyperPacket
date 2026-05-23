import re
import string
from collections import Counter
from transformers import pipeline

def get_qa_model_name() -> str:
    return "distilbert-base-cased-distilled-squad"

def normalize_answer(s: str) -> str:
    """SQuAD-style normalization."""
    def lower(text):
        return text.lower()
    def remove_punc(text):
        exclude = set(string.punctuation)
        return "".join(ch for ch in text if ch not in exclude)
    def remove_articles(text):
        return re.sub(r"\b(a|an|the)\b", " ", text)
    def white_space_fix(text):
        return " ".join(text.split())
    return white_space_fix(remove_articles(remove_punc(lower(s))))

def exact_match(pred: str, gold: str) -> int:
    return int(normalize_answer(pred) == normalize_answer(gold))

def token_f1(pred: str, gold: str) -> float:
    pred_tokens = normalize_answer(pred).split()
    gold_tokens = normalize_answer(gold).split()
    if len(pred_tokens) == 0 and len(gold_tokens) == 0:
        return 1.0
    if len(pred_tokens) == 0 or len(gold_tokens) == 0:
        return 0.0
    common = Counter(pred_tokens) & Counter(gold_tokens)
    num_same = sum(common.values())
    if num_same == 0:
        return 0.0
    precision = num_same / len(pred_tokens)
    recall = num_same / len(gold_tokens)
    return 2 * precision * recall / (precision + recall)

def build_qa_pipeline(model_name: str):
    return pipeline("question-answering", model=model_name)

def predict_one(qa, question: str, context: str) -> str:
    result = qa(question=question, context=context)
    return result["answer"]
