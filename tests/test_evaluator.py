import pytest
from .schemas import DataSampleSchema, ReportingSchema
from pydantic import ValidationError

def test_golden_sample_schema_valid() ->None:
    data = {
        "test_case_id": "test-uuid-12345",
        "prompt": "Explain the transaction verification steps cleanly.",
        "expected_ground_truth": "Refund policy limits processing down to 30 business days.",
        "context_chunks": ["Line item limit set at 30 days."]
    }

    sample = DataSampleSchema(**data)
    assert sample.test_case_id == "test-uuid-12345"

def test_golden_sample_schema_invalid_prompt() ->None:
    data = {
        "test_case_id": "test-uuid-12345",
        "prompt": "Short",
        "expected_ground_truth": "Refund policy limits processing",
        "context_chunks": [""]
    }

    with pytest.raises(ValidationError):
        DataSampleSchema(**data)