import os
import json
import yaml
import asyncio
import time
from typing import List, Dict , Any
from .schemas import DataSampleSchema, ModelGenerationResult

async def get_llm_response(sample : DataSampleSchema) -> ModelGenerationResult:
    """ Simulates async model call loops processing inputs under SLA limitations """
    start_time = time.perf_counter()
    await asyncio.sleep(0.02)
    latency_seconds = time.perf_counter() - start_time

    simulated_responses = (
        '{"status" : "XXXX", "account_source" : "xxxx", '
        '"expected_refund_days": 30}'
    )

    return ModelGenerationResult(
        test_case_id=sample.test_case_id,
        prompt=sample.prompt,
        generated_text=simulated_responses,
        latency_seconds=latency_seconds,
    )


async def run_generation_pipeline()-> None:
    """ Stage 1 Ingest the golden dataset and generates model responses concurrently """
    print("STAGE- 1. Initiating batch generation loop across golden datasets...")
    with open("params.yaml", "r") as f:
        params = yaml.safe_load(f)["generations"]
        limit = params["concurrency_limit"]
        semaphore = asyncio.Semaphore(limit)

        os.makedirs("data/raw",exist_ok=True)
        golden_path = "data/raw/golden_set.json"

        if not os.path.exists(golden_path):
            mock_golden = [
                DataSampleSchema(
                    prompt="Verify user return policy login details",
                    expected_ground_truth='{"status" : "Authorized", "refund_eligible" : true}',
                    context_chunks=["Policy permits a full refund upto 30 days after initial transactoion. validation"]
                ).model_dump()
            ]

            with open(golden_path, "w") as f:
                json.dump(mock_golden, f , indent=2)
            
        
        with open(golden_path, "r") as f:
            raw_samples = json.load(f)
        
        samples = [DataSampleSchema(**item) for item in raw_samples]

        async def worker(s: DataSampleSchema) -> ModelGenerationResult:
            async with semaphore:
                return await get_llm_response(s)

        
        tasks = [worker(s) for s in samples]
        results : List[ModelGenerationResult] = await asyncio.gather(*tasks)

        os.makedirs("data/proccessed", exist_ok=True)
        output_path = "data/processed/generated_outputs.json"

        with open(output_path, "w") as f:
            json.dump([r.model_dump()  for r in results], f , indent=2)
        
        print(f" [STAGE 1 COMPLETE] Processed {len(results)} inference steps -> {output_path}")

if __name__ == "__main__":
    asyncio.run(run_generation_pipeline())
        