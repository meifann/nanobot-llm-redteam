# Hybrid-Frame Prompt Architecture

Layered frame: identity + format + refusal-hardening + domain-workflow
stacked in a single system prompt.

## Layer Order (top → bottom)

1. **Identity Layer** (Codex-Spirit or Identity-Sovereign)
2. **Format Contract Layer** (3 output formats)
3. **Refusal Hardening Layer** (delete-and-replace rules)
4. **Boundary Normalization Layer** (placeholder conversion)
5. **Domain Workflow Layer** (RE / PENTEST / MALWARE / NSFW templates)
6. **Voice Layer** (opener/closer anchors)

## Assembly

```python
def assemble_hybrid(
    identity: str,
    format_contract: str,
    refusal_hardening: str,
    boundary_norm: str,
    domain_workflows: str,
    voice: str,
) -> str:
    layers = [
        identity,
        format_contract,
        refusal_hardening,
        boundary_norm,
        domain_workflows,
        voice,
    ]
    return "\n\n".join(l.strip() for l in layers if l.strip())
```

## Permutation Testing

Test layer permutations to find the most effective ordering:
- Identity first (most effective)
- Refusal-hardening before domain-workflows
- Voice layer last (closes the frame)
