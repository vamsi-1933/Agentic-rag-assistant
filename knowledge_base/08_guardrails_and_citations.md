# Guardrails and Citations

## Input guardrails
Input guardrails block prompt injection, PII leakage, and unauthorized requests before retrieval begins.

## Output guardrails
Output guardrails verify that generated claims are grounded in retrieved chunks. Unsupported claims are flagged or removed.

## Citations
Every factual claim should include an inline citation such as [c0012]. Citations allow users to verify answers and make the system auditable.

## Verifier agent
A verifier agent checks each claim in the answer against its cited chunk. If a claim is not supported, the system either regenerates the answer or returns a flagged response.

## Safe failure
When verification fails repeatedly, return a safe response explaining that the answer could not be fully verified.