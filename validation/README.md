# Validation evidence

The recorded enterprise test run passed 68 test cases without skips. The seven supplementary business acceptance checks comprise six handwritten SQL result checks and one duplicate-dimension-key publication guard. They are backend acceptance checks, not model-generated Text-to-SQL accuracy measurements.

The demo evaluation used scripted chat decisions, actual PostgreSQL/MCP/tools, and explicit test embedding/reranking services. Its completion score is an integration result. The LoRA Spider-dev result reported in the main README is a separate project result confirmed by the project owner. Model checkpoints and raw training logs are not included in this source release.

`evidence_probe.json` records an additional limitation: numeric evidence membership does not fully bind each value to its metric name. Passing the existing suite is not a claim of complete semantic verification.
