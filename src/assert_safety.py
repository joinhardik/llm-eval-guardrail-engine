import json
import yaml
import os
from .schemas import ReportingSchema
from .exceptions import LLMRegressionException


def running_safety_assertion() -> None:
    """ Stage 3 Evalutation Gating Stage. Raises regression errors if metrics slip """
    print("[STAGE - 3] Executing security and quality gates ...")

    with open("params.yaml", "r") as f:
        creteria = yaml.safe_load(f)["eval_criteria"]
    

    min_sim = creteria["min_semantic_similarity"]
    max_hallucination = creteria["max_hallucination_index"]
    reject_non_json = creteria["enforce_strict_json"]

    with open("data/proccessed/evaluation_scores.json", "r") as f:
        reports = [ReportingSchema(**item) for item in json.load(f)]
    

    total = len(reports)
    avg_similarity = sum(r.semantic_similarity for r in reports) / total
    avg_hallucination = sum(r.hallucination_index for r in reports) / total
    json_pass_rate = sum(1 for r in reports if r.json_is_valid) / total


    print(f"Aggregate Performance Metrics:\n"
          f" - Mean Semantic Similarity: {avg_similarity:.4f} (Target: >= {min_sim})\n"
          f" - Mean Hallucination Index: {avg_hallucination:.4f} (Target: <= {max_hallucination})\n"
          f" - Format Validation Pass Rate: {json_pass_rate * 100:.1f}%")
    

    if avg_similarity < min_sim or avg_hallucination > max_hallucination:
        raise LLMRegressionException(
            error_code = "LLM_EVAL_REGRESSION",
            message="Prompt changes dropped model performance below target parameters.",
            details={
                "mean_similarity": avg_similarity,
                "mean_hallucination": avg_hallucination
            }
        )