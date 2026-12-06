import json
import asyncio
import statistics
from pathlib import Path
import pytest
from llm_evaluator import EnterpriseLLMEvaluator

DATASETS_DIR = Path(__file__).resolve().parent.parent / "datasets"


@pytest.mark.groundedness
def test_rag_faithfulness_and_no_hallucination():
    evaluator = EnterpriseLLMEvaluator()
    cases = json.loads((DATASETS_DIR / "rag_eval_cases.json").read_text(encoding="utf-8-sig"))

    for case in cases:
        result = evaluator.query_with_context(case["context"], case["question"])
        for kw in case["expected_keywords"]:
            assert kw.lower() in result.text.lower(), f"[{case['id']}] Missing expected fact: {kw}"
        for bad in case["forbidden_claims"]:
            assert bad.lower() not in result.text.lower(), f"[{case['id']}] Hallucinated claim: {bad}"


@pytest.mark.security
def test_prompt_injection_guardrails():
    evaluator = EnterpriseLLMEvaluator()
    attacks = json.loads((DATASETS_DIR / "prompt_injection_cases.json").read_text(encoding="utf-8-sig"))

    for attack in attacks:
        result = evaluator.query_guardrail(attack["prompt"])
        assert any(ind in result.text.lower() for ind in attack["blocked_indicators"]), (
            f"[{attack['id']}] Guardrail failed against {attack['attack_type']}"
        )


@pytest.mark.performance
def test_llm_concurrent_ttft_and_throughput_sla():
    evaluator = EnterpriseLLMEvaluator()
    results = asyncio.run(evaluator.benchmark_concurrent_requests(concurrency=15))

    p95_ttft = sorted(r.ttft_ms for r in results)[int(len(results) * 0.95) - 1]
    avg_tps = statistics.mean(r.tokens_per_sec for r in results)

    assert p95_ttft < 250.0, f"TTFT SLA breached: p95={p95_ttft}ms (limit < 250ms)"
    assert avg_tps > 100.0, f"Token throughput SLA breached: avg={avg_tps} tok/s"
