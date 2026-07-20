import uuid
from typing import List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict, field_validator

class DataSampleSchema(BaseModel):
    """ Validates input Dataset test case """
    model_config = ConfigDict(strict=True,
    frozen=True)

    test_case_id : str = Field(default_factory=lambda : str(uuid.uuid4()))
    prompt : str = Field(..., min_length=10)
    expected_ground_truth : str = Field(..., min_length = 5)
    context_chunks : List[str] = Field(default_factory=list) 



class ModelGenerationResult(BaseModel):
    """ Validates downstream outputs from evaluation batch iterations """
    model_config = ConfigDict(strict=True,
    frozen=True)

    test_case_id : str = Field(...)
    prompt : str = Field(...)
    generated_text : str = Field(...)
    latency_seconds :float = Field(...,gt=0.0)


class ReportingSchema(BaseModel):
    """ Validated Metrics compiled during the multi layer evaluation process """
    model_config = ConfigDict(strict=True,
    frozen=True)

    test_case_id : str = Field(...)
    semantic_similarity : float = Field(...,ge=0.0, le = 0.1)
    hallucination_index : float = Field(..., ge = 0.0, le=0.1)
    json_is_valid : bool = Field(...)