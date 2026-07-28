# llm-eval-guardrail-engine
An enterprise-grade, high-concurrency LLMOps evaluation engine that utilizes asyncio and strict Pydantic gates to catch prompt regressions and format drift. The entire workflow is orchestrated via a deterministic DVC pipeline DAG to isolate compute costs and automate regression testing in local or CI/CD environments.

An enterprise-grade, asynchronous validation and regression testing framework designed for Large Language Model (LLM) applications. This repository contains a production-ready **evaluation and guardrail engine** that runs locally or inside CI/CD pipelines to protect against silent regressions in prompts, dataset updates, or model choice variations.

Using a Directed Acyclic Graph (DAG) managed by **Data Version Control (DVC)**, the engine scales up inference runs concurrently and runs a multi-layered verification pass (deterministic schema adherence, vocabulary Jaccard index similarity, and simulated LLM-as-a-judge scoring) to assert application quality before code merges.

---

## 🏗️ System Architecture & DAG Flow

               ┌──────────────────────────────────────────────┐
               │         Git Pull Request / CLI Trigger       │
               └──────────────────────┬───────────────────────┘
                                      │
                                      ▼
               ┌──────────────────────────────────────────────┐
               │    DVC Pipeline DAG Invalidation Gate        │
               │ (Detects prompt, model, or dataset changes)  │
               └──────────────────────┬───────────────────────┘
                                      │
                                      ▼
               ┌──────────────────────────────────────────────┐
               │          Async Generation Engine             │
               │ (Spawns concurrent generation worker tasks)   │
               └──────────────────────┬───────────────────────┘
                                      │
                                      ▼
               ┌──────────────────────────────────────────────┐
               │      Multi-Layer Evaluation Gateway          │
               │  - Layer 1: Deterministic Formatting Schema  │
               │  - Layer 2: Heuristic Semantic Similarity    │
               │  - Layer 3: LLM-as-a-Judge Faithfulness      │
               └──────────────────────┬───────────────────────┘
                                      │
                   ┌──────────────────┴──────────────────┐
                   ▼ (Below Tolerances)                  ▼ (Within Bounds)
      ┌──────────────────────────────┐         ┌──────────────────────────────┐
      │   Surgical Pipeline Fault    │         │      Audit Trail Saved       │
      │  Throws RegressionException  │         │  Writes metrics/eval.json    │
      │  Blocks PR Merge Action      │         │  Updates dvc.lock & Commits  │
      └──────────────────────────────┘         └──────────────────────────────┘


ey Technical Features
High-Concurrency Async Architecture: Utilizes Python's asyncio and semaphore bounds (asyncio.Semaphore) to execute high-volume downstream inference requests cleanly, optimizing network performance while avoiding API rate limits.
Deterministic Evaluation Pipeline: Structured with three isolated steps (Generate → Evaluate → Assert Safety) declared via a reproducible dvc.yaml DAG. Pipeline stages are skipped dynamically when input parameters or model code remain unchanged.
Multi-Layer Quality Gate Verification:
Deterministic Layer: Ensures generated responses strictly match schema rules using raw validation parser checks.
Heuristic Layer: Evaluates vocabulary overlapping distributions using mathematical Jaccard similarity metrics.
LLM-as-a-Judge Layer: Extracts reference checks to detect hallucination drift before deployment.
Memory-Optimized Exception Matrix: Restricts object footprint with __slots__ declared throughout the custom hierarchy, guaranteeing resource-efficient tracing when executing heavy parallel batches.
Pydantic V2 Structural Guards: Models and validates both Golden Datasets and raw generation structures dynamically to block corrupted streams.