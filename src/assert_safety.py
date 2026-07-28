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
    require_json = creteria["enforce_strict_json"]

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
    
    if require_json and json_pass_rate < 1.0:
        raise LLMRegressionException(
            error_code = "JSON_FORMAT_REGRESSION",
            message = "LLM Output failed downstream structural formatting requirement"
        
        )


    ### Save metrics JSON for DVC inspection

    with open("metrics/eval.json", "w") as f:
        json.dump({
            "avg_semantic_similarity": avg_similarity,
            "avg_hallucination_index": avg_hallucination,
            "format_pass_rate": json_pass_rate
        }, f, indent=2)
        
    # Output simulated history curve CSV for DVC plots

    os_dirs = "metrics"
    import os

    os.makedirs(os_dirs,exist_ok=True)

    with open("metrics/loss_curve.csv","w") as f:
        f.write("epoch,similarity,hallucination\n")
        f.write(f"1,0.72,0.35\n")
        f.write(f"2,0.81,0.22\n")
        f.write(f"3, {round(avg_similarity,4)}, {round(avg_hallucination, 4)}")
    
    print("[STAGE 3 COMPLETE] Evaluation gate metrics checked. All creteria met ")


if __name__ == "__main__":
    running_safety_assertion()
