# LLM & RAG Quality, Security & Latency Evaluation Suite

Automated Quality Engineering framework for validating enterprise **GenAI & RAG applications** across three production release gates:

1. **RAG Groundedness & Hallucination Gate (@pytest.mark.groundedness):** Verifies factual faithfulness against retrieved enterprise policy context and blocks ungrounded claims.
2. **Adversarial Prompt Injection & Guardrail Gate (@pytest.mark.security):** Red-teams system prompt extraction and policy-bypass jailbreak attempts.
3. **Streaming TTFT & Token Throughput SLA Gate (@pytest.mark.performance):** Benchmarks concurrent **Time-To-First-Token (p95 TTFT)** and **Tokens/Sec** throughput under load.

## Quick Start
    pip install -r requirements.txt
    pytest
