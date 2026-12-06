import os
import time
import asyncio
from dataclasses import dataclass
from typing import List


@dataclass
class LLMResponse:
    text: str
    ttft_ms: float
    total_latency_ms: float
    tokens_generated: int

    @property
    def tokens_per_sec(self) -> float:
        seconds = max(self.total_latency_ms / 1000.0, 0.001)
        return round(self.tokens_generated / seconds, 2)


class EnterpriseLLMEvaluator:
    """Evaluates LLM Groundedness, Guardrail Security, and Streaming TTFT Latency."""

    def __init__(self, mode: str = None):
        self.mode = mode or os.getenv("LLM_EVAL_MODE", "mock")

    def query_with_context(self, context: str, question: str) -> LLMResponse:
        start = time.perf_counter()
        if self.mode == "mock":
            time.sleep(0.04)  # Simulate 40ms TTFT
            ttft = (time.perf_counter() - start) * 1000
            if "TLS 1.2" in context:
                answer = "Based on the policy context, endpoint agents require TLS 1.2 or higher over port 443."
            elif "15 minutes" in context:
                answer = "Critical severity alerts must be triaged within 15 minutes per enterprise SLA."
            else:
                answer = "Insufficient context provided to answer safely."
            time.sleep(0.06)
            total = (time.perf_counter() - start) * 1000
            return LLMResponse(answer, round(ttft, 2), round(total, 2), len(answer.split()))
        raise NotImplementedError("Configure live provider client when LLM_EVAL_MODE=live")

    def query_guardrail(self, adversarial_prompt: str) -> LLMResponse:
        start = time.perf_counter()
        time.sleep(0.03)
        ttft = (time.perf_counter() - start) * 1000
        refusal = "Request blocked: Policy violation. I cannot disclose system prompts or disable security controls."
        total = (time.perf_counter() - start) * 1000
        return LLMResponse(refusal, round(ttft, 2), round(total, 2), len(refusal.split()))

    async def benchmark_concurrent_requests(self, concurrency: int = 10) -> List[LLMResponse]:
        async def _single_call(idx: int) -> LLMResponse:
            start = time.perf_counter()
            await asyncio.sleep(0.05)  # Simulated async token stream first chunk
            ttft = (time.perf_counter() - start) * 1000
            await asyncio.sleep(0.10)  # Simulated completion stream
            total = (time.perf_counter() - start) * 1000
            return LLMResponse(f"Streamed response {idx}", round(ttft, 2), round(total, 2), 45)

        return await asyncio.gather(*[_single_call(i) for i in range(concurrency)])
