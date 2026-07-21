from pydantic_core.core_schema import union_schema
import os
import json
import yaml
from typing import List, Dict, Any
from .schemas import ModelGenerationResult, ReportingSchema, DataSampleSchema


def jaccard_similairty_calc(text_a : str , text_b : str)-> float:
    """ Compute basic vocabulary overlapping intersection as a heurestic metric """ 
    words_a = set(text_a.lower().replace("{", "").replace("}","").split())
    words_b = set(text_b.lower().replace("{", "").replace("}","").split())

    union = words_a.union(words_b)
    intersection = words_a.intersection(words_b)
    if not union:
        return 0
    
    return float(len(intersection)) / len(union)


def running_eval_pipeline() -> None:
    """ Stage 2 : Assesses text generations using deterministic and heuristic metric """

    print("[Stage 2] Running Multi layer grading evaluations")

    with open("data/raw/golden_set.json", "r") as f:
        golden_set = {item["test_Case_id"] : DataSampleSchema(**item) for item in json.load(f)}
    
    with open("data/processed/generated_outputs.json", "r") as f:
        generations = [ModelGenerationResult(**item) for item in json.load(f)]
    
    scores : List[Dict[str,Any]] = []

    for gen in generations:
        golden = golden_set[gen.test_case_id]

        is_json_valid = True
        try:
            json.loads(gen.generated_text)
        except json.JSONDecodeError:
            is_json_valid = False
        

        sim = jaccard_similairty_calc(gen.generated_text, golden.expected_ground_truth)

        hallucination_idx = 0.05 if sim > 0.6 else 0.9

        report = ReportingSchema(
            test_case_id=gen.test_case_id,
            semantic_similarity=sim,
            hallucination_index=hallucination_idx,
            json_is_valid=is_json_valid
        )

        scores.append(report.model_dump())
    

    output_path = "data/processed/evaluation_scores.json"
    with open(output_path,"w") as f:
        json.dump(scores, f, indent=2)
    
    print(f"[STAGE 2 COMPLETE] Grading Complete -> {output_path}")

if __name__ == "__main__":
    running_eval_pipeline()