# D17Insight

### A multi-agent platform for enterprise business analytics

D17Insight turns a business question into a traceable analytical workflow: discover the relevant business dataset, resolve metric definitions, generate and validate SQL, analyze the returned data, investigate contributing dimensions, create visualizations, and deliver an evidence-linked report.

The platform combines a LangGraph multi-agent workflow with an independent business semantic layer, metadata RAG, MCP business tools, and durable execution state. Language models plan and explain the analysis; backend services own data access, metric authority, calculation, validation, and artifact storage.

The central query path is:

```text
Business question
    -> semantic retrieval and QuerySpec construction
    -> LLM-authored SQL
    -> backend validation and read-only execution
    -> analysis, visualization, and report delivery
```

## Highlights

- **Dynamic multi-agent collaboration.** A supervisor routes work among specialized agents and supports additional data requests, revisions, and further analysis of contributing dimensions.
- **Independent semantic modeling.** Trusted configuration defines metric formulas, data grain, relationships, dimensions, time conventions, business descriptions, units, and mandatory filters.
- **Metadata RAG with explicit authority.** Embedding retrieval and BM25 feed RRF fusion and reranking. Retrieved documents locate candidate datasets; authoritative definitions are then loaded by dataset ID.
- **Structured SQL generation.** Search produces a validated QuerySpec. The SQL model receives the approved request and authoritative field and metric context, then writes SQL itself.
- **Backend-controlled execution.** SQLGlot checks the generated SQL against a bounded SQL policy, the QuerySpec, and canonical metric definitions before PostgreSQL execution.
- **Reference-based data handoff.** Agents exchange immutable references to query results, calculations, charts, and reports instead of repeatedly copying full tables into their prompts.
- **Traceable and resumable tasks.** Tool events, model responses, reviews, artifacts, and LangGraph checkpoints support inspection and recovery.
- **Text-to-SQL specialization.** The repository includes a Spider-derived semantic configuration dataset and an assistant-only LoRA SFT workflow for Qwen2.5-1.5B-Instruct.

## Project results

| Area | Result |
| --- | --- |
| Semantic configuration dataset | **5,015 source question samples, 2,831 unique SQL queries, 112 databases, and 26 custom business domains** |
| SQL model specialization | **Qwen2.5-1.5B-Instruct + LoRA**, using supervised Text-to-SQL fine-tuning |
| Model outcome | **Approximately 14.4% improvement in Spider 1.0 dev execution accuracy**, as reported for the project's fine-tuning experiment |
| Business acceptance | **7 checks passed**: six SQL query acceptance cases and one data publication integrity check |
| Automated tests | **68 test cases passed** in the recorded enterprise test run |
| Integration | End-to-end analysis delivery and checkpoint recovery validated with real PostgreSQL and MCP tools |

Model quality, dataset construction checks, and platform integration tests measure different things. The 14.4% model result is the project's reported fine-tuning outcome. The scripted integration demo described below exercises orchestration and business tools; it is not the experiment used to establish that model improvement.

## What the platform analyzes

The included business example asks:

> Compare east-region paid revenue in August and September 2026, identify the channel contributions to the decline, and produce a chart and report.

For this fixture, a complete analysis must do more than execute a valid query. It must use payment time, apply the paid-order condition, use the approved revenue formula, compare the correct periods, calculate the decline, determine channel contributions, and ground the final narrative in the saved results.

The expected fixture outcomes include:

- August paid revenue: **2,000**.
- September paid revenue: **1,600**.
- Revenue growth rate: **-20%**.
- Search-channel contribution to the total decline: **75%**.

These are controlled business-fixture values, separate from Spider model evaluation.

## Architecture

```mermaid
flowchart TD
    User[Business question] --> Hypothesis[Hypothesis]
    Hypothesis --> HumanChoice[Goal confirmation]
    HumanChoice --> Supervisor[Supervisor]

    Supervisor --> Search[Search]
    Supervisor --> SQL[SQL]
    Supervisor --> Analysis[Analysis]
    Supervisor --> Visualization[Visualization]
    Supervisor --> Report[Report]

    Search --> Review[QualityReview]
    SQL --> Review
    Analysis --> Review
    Visualization --> Review
    Report --> Review

    Review -->|Revision| Worker[Selected worker]
    Worker --> Review
    Review -->|Record outcome or replan| NoteTaker[NoteTaker]
    NoteTaker --> Supervisor

    Supervisor -->|Finish| Refiner[Refiner]
    Refiner --> HumanReview[Delivery review]
    HumanReview --> Delivery[Report and charts]
    HumanReview -->|Continue analysis| Supervisor
```

The diagram shows logical responsibilities. A worker can make several model and tool calls before producing its final structured output. Review results distinguish local revisions from work that must be replanned or returned to an upstream owner.

### Agent responsibilities

| Agent | Responsibility |
| --- | --- |
| Hypothesis | Establish an initial analytical direction and relevant business context. |
| Supervisor | Select the next worker, assign instructions and input references, and track task completion. |
| Search | Discover datasets, load canonical definitions, resolve dimension values, and construct a QuerySpec. |
| SQL | Read the approved specification, generate PostgreSQL SQL, request validation, and execute the validated statement. |
| Analysis | Compare periods, calculate dimension contributions, and request additional data where needed. |
| Visualization | Render charts from stored query results. |
| Report | Produce a narrative using calculation and data references. |
| QualityReview | Combine deterministic checks with review feedback and choose pass, revise, or replan. |
| NoteTaker | Summarize reviewed progress while host logic commits task states and accepted findings. |
| Refiner | Assemble the delivery and prepare the report for final review. |

Human goal and delivery review nodes can be used interactively. `--auto-confirm` supplies predefined confirmation for controlled demonstrations and tests; it does not resolve an ambiguous business question.

## Business semantic modeling

Database column names alone do not establish a business metric. A revenue query also needs its unit, valid order states, time definition, aggregation grain, and allowed dimensions.

D17Insight maintains this knowledge independently of an individual model prompt. The trusted example configuration is [`config/semantic/sales.yaml`](config/semantic/sales.yaml). Its preparation process:

1. Imports the configured example tables into PostgreSQL.
2. Checks relationship keys, missing dimension keys, and logical dataset grain.
3. Creates administrator-defined logical views.
4. Reads the real view fields and types from PostgreSQL metadata.
5. Publishes semantic dataset and metric definitions under a versioned snapshot.
6. Builds metadata documents and embeddings for dataset discovery.

A logical dataset can combine multiple physical tables. The model queries the approved logical view, while its underlying join definition remains trusted preparation configuration.

For example, the sales model defines:

| Concept | Definition |
| --- | --- |
| Logical dataset | `sales_orders` |
| Grain | One row per order |
| Time field | `paid_at` |
| Revenue | `SUM(paid_amount)`, described in CNY |
| Paid order count | `COUNT(DISTINCT order_id)` |
| Average order value | Revenue divided by distinct paid orders, with a zero-denominator guard |
| Mandatory business filter | `status = 'PAID'` |
| Dimensions | Payment month, channel, and region |

Units and business meaning belong to the semantic metadata. The current validator checks the configured expressions and constraints; it does not perform general dimensional analysis of arbitrary formulas.

### Schema, semantics, and QuerySpec

These are three different kinds of information, even when stored in one object:

| Component | Purpose |
| --- | --- |
| Schema | Names and types of the fields that are available for querying. |
| Semantic configuration | Approved metric formulas, dimensions, grain, business rules, and field constraints. |
| QuerySpec | The user's current requested metrics, grouping dimensions, filters, and time range. |

The Search model reads Schema information; it does not invent Schema. It generates the QuerySpec, then asks the backend to validate that request.

```json
{
  "dataset_id": "sales_orders",
  "semantic_version": "1",
  "metrics": ["payment_gmv"],
  "dimensions": ["payment_month", "channel_name"],
  "filters": {"region_id": "east"},
  "start": "2026-08-01",
  "end": "2026-10-01",
  "time_field": "paid_at"
}
```

After validation, the backend saves a `spec_ref` containing the approved QuerySpec, the data snapshot ID, and authoritative `semantic_context`: field names and types, the selected metric definitions, required filters, and field constraints. SQL generation can therefore use exact definitions without relying on a retrieved excerpt to recreate them.

## Metadata RAG

Dataset discovery follows this pipeline:

```text
Business question
  -> query embedding and BM25 lexical retrieval
  -> reciprocal rank fusion
  -> grouping evidence by dataset
  -> model reranking
  -> candidate dataset IDs, descriptions, scores, and evidence
  -> authoritative lookup by dataset ID
```

The retrieval corpus contains six document categories:

| Category | Indexed content |
| --- | --- |
| Dataset | Dataset description, aliases, source-table context, supported dimensions, and metric names. |
| Field | Field names, descriptions, and types. |
| Dimension | Supported grouping and filtering context. |
| Metric | Metric names and business descriptions. |
| Business document | Configured business guidance associated with dataset IDs. |
| Verified query | Reviewed example questions and SQL that pass canonical validation. |

Long documents are split into bounded chunks, each linked to a dataset ID. Dataset grouping prevents many chunks from a single dataset from occupying all reranking candidates.

This index contains business metadata and guidance. Actual order rows are retrieved through SQL rather than embedded as the metadata corpus. High-cardinality dimension values can be resolved separately through a bounded, paginated lookup tool.

Retrieved text is advisory. The runtime loads authoritative dataset and metric definitions from PostgreSQL semantic tables before execution. An excerpt cannot override a metric formula, mandatory filter, or trusted view relationship.

The BM25 corpus is currently scored in process and has an explicit metadata-size budget. A large installation should partition its catalog or introduce a dedicated lexical retrieval service rather than removing that bound silently.

## LLM-authored SQL and backend validation

The SQL model writes SQL. Backend tools validate and execute it; they do not compile the business QuerySpec into SQL on the model's behalf.

The current execution policy deliberately supports a bounded aggregate-query subset over a single approved logical view. It checks:

- Exactly one `SELECT` statement.
- The approved logical view as the only query source.
- Exact requested dimensions and canonical metric expressions with their required aliases.
- Grouping that matches the QuerySpec.
- The approved half-open time interval: `time_field >= start` and `time_field < end`.
- The requested equality filters together with mandatory business filters.
- Supported ordering and a bounded explicit `LIMIT` when supplied.

The runtime rejects joins, subqueries, CTEs, window functions, wildcards, writes, table aliases, and unsupported clauses. Physical joins needed by a business dataset are prepared inside trusted logical views. A more expressive offline training example does not automatically expand these runtime permissions.

Validation uses SQLGlot parsing and normalized expression comparison, rather than keyword screening. A syntactically valid expression such as `SUM(paid_amount) * 2` is rejected when the canonical revenue formula is `SUM(paid_amount)`.

On success, `validate_sql` saves the statement as `sql_ref` and creates a `validation_ref` bound to that statement and snapshot. `execute_sql` accepts those references, checks their relationship and the current publication, and executes the saved statement in a read-only PostgreSQL transaction. It does not accept a replacement SQL string at execution time.

Execution is bounded by statement and lock timeouts, controlled memory settings, a server-side cursor, and a maximum result size of 10,000 rows. These controls complement database permissions; deployments should still provision a suitably restricted query account.

## Business analysis and multidimensional investigation

The Analysis agent works with persisted query-result references. Built-in tools calculate period changes and signed dimension contributions from the complete saved query result, rather than asking the model to do arithmetic over a truncated preview.

For example:

```python
compare_periods(
    dataset_ref="dataset_<id>",
    metric="payment_gmv",
    baseline_period="2026-08",
    current_period="2026-09",
)
```

For a deeper investigation, an agent can request a new breakdown. The supervisor routes that request through Search and SQL, and the returned dataset must match the requested scope before the request is marked fulfilled. This supports iterative exploration of configured dimensions without giving the Analysis agent unrestricted SQL access.

Generated Python analysis is an explicit opt-in through `--allow-python`. It runs in a local subprocess with input manifests and output checks. This mechanism is intended for trusted or separately isolated environments and is not an operating-system security sandbox.

## Artifacts, evidence, and task recovery

Agents pass references, not copies of full business tables:

```text
spec_<id>
    -> sql_<id>
    -> validation_<id>
    -> dataset_<id>
         -> calculation_<id>
         -> chart_<id>
    -> report_<id>
```

Artifacts have immutable IDs, run scope, stored payloads, content digests, and parent references. A reference is resolved by a backend tool such as `load_artifact`; it is not a filesystem path or a public image URL.

| Storage | Responsibility |
| --- | --- |
| PostgreSQL | Business tables, logical views, canonical semantic definitions, retrieval documents, and vectors. |
| `<root>/artifacts.sqlite` | Query results, calculations, charts, reports, model and tool events, and selected operation receipts. |
| `<root>/checkpoints.sqlite` | LangGraph checkpoints and writes used to resume the workflow. |
| `<root>/deliveries/<run_id>/` | Exported Markdown report, SVG charts, and final state JSON. |

An agent cannot establish task success by writing “completed” in prose. The execution harness requires an appropriate real artifact reference from a successful tool response. Review also checks whether output artifacts descend from the task's assigned inputs. Reports cite data or calculation references, and numeric consistency checks help detect unsupported values.

Tool failures are stored as structured events. Task state keeps the last output, current review, unresolved issues, attempts, and accepted artifact references. The event history is the detailed execution trace; the `failure_history` state field is not a complete log of every tool error.

Recovery uses the same storage root and run ID. Completed graph progress can be resumed from persisted checkpoints. A process interruption inside a node can cause that node to run again, so checkpoint recovery is not an exactly-once guarantee for every tool action. Selected tools use request IDs and fingerprints to reuse completed results. The MCP transport does not automatically replay an operation whose outcome became uncertain after a timeout.

## Spider semantic configuration dataset

The dataset is included in [`datasets/spider_semantic_5015/`](datasets/spider_semantic_5015/).

| Property | Count or policy |
| --- | --- |
| Source samples | **5,015** |
| Unique SQL | **2,831** by both original text and SQLite-normalized text |
| Databases | **112** |
| Business domains | **26** custom Schema-based categories |
| Training split | **4,413 samples across 100 databases** |
| Validation split | **602 samples across 12 databases** |
| Train/validation database overlap | **0** |
| Overlap with official Spider dev databases | **0** |
| Unique structured input/output pairs | **2,831** |

The 26 domains group databases by their principal business entities, including education, research, healthcare, finance, insurance, commerce, aviation, transport, sports, culture, and public administration. They are a project-defined taxonomy, not a claimed count of official Spider domain labels. Database assignments and the rationale for cross-domain cases are provided in `domain_taxonomy.json`.

Every sample preserves its original training index, database ID, question, and SQL. Sampling uses only `train_spider.json`, keeps the official dev databases separate, and applies deterministic count constraints with seed 42. No question rewriting or synthetic copies are used to reach the sample total. Different original questions can map to the same structured request and SQL; 5,015 source samples therefore correspond to 2,831 distinct structured training pairs.

### Input and output

```text
Input:
    QuerySpec + technical semantic configuration + selected SQLite Schema

Target:
    original Spider gold SQL
```

The dataset's QuerySpec is reverse-derived from gold SQL as an extended logical tree. Semantic configuration is automatically derived from Schema metadata and parameterized aggregate definitions. Prompt context uses gold-referenced tables from the fixed per-database catalog.

This is a structured-input SQL translation dataset. Its logical representation contains more information than an ordinary natural-language question and can be deterministically decoded. Evaluation with that representation measures a different input condition from standard natural-language Text-to-SQL. The dataset's extended logical contract also differs from the narrower business QuerySpec accepted by the online sales example; applications must align the model input contract with the runtime interface they deploy.

### Dataset files

| Path | Content |
| --- | --- |
| `samples.jsonl` | Source-linked structured samples. |
| `unique_sql.jsonl` | Unique SQL queries and their associated sample IDs. |
| `train.json`, `valid.json` | Two-turn conversation arrays accepted by the SFT scripts. |
| `schemas/` | Per-database Schema metadata and coarse SQLite DDL. |
| `semantic_configs/` | Fixed technical semantic configuration for each database. |
| `domain_taxonomy.json`, `domain_mapping.json` | Custom domain definitions and assignments. |
| `statistics.json`, `domain_statistics.json` | Dataset and domain counts. |
| `validation_report.json` | Source, count, split, codec, and empty-Schema compilation checks. |
| `token_lengths.json` | Qwen tokenizer length audit. |
| `source_manifest.json` | Download sources, revision, and checksums. |
| `scripts/` | Selection, conversion, validation, and token-counting tools. |

The construction audit checks all 5,015 source identities, SQL round trips, input/target alignment, and empty SQLite compilation. Empty-Schema compilation is not execution-result equivalence on the original database rows. The package does not include the original Spider SQLite row databases or Qwen model weights.

## Text-to-SQL fine-tuning

The project's SQL specialization uses **Qwen2.5-1.5B-Instruct with LoRA supervised fine-tuning**. The project reports an approximately **14.4% improvement in Spider 1.0 dev execution accuracy** after fine-tuning.

The training workflow in [`finetuning/`](finetuning/) uses assistant-only loss: the user-side structured input is context, while the assistant SQL tokens provide the supervised target.

| Setting | Script default |
| --- | --- |
| Method | LoRA SFT for a causal language model |
| LoRA rank / alpha | 16 / 32 |
| Dropout | 0.05 |
| Target modules | `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` |
| Learning rate | `2e-4` |
| Epochs | 3 |
| Per-device batch / accumulation | 1 / 16 |
| Maximum training sequence | 4,096 tokens |
| Precision | BF16 where supported, otherwise FP16 |
| Memory control | Gradient checkpointing |
| Seed | 42 |

The supplied tokenizer audit places every delivered sample within 4,096 tokens. The trainer also records retained and skipped examples instead of silently truncating away Schema or target SQL.

Use a separate CUDA training environment. The application and SFT dependency sets serve different purposes; install them in separate virtual environments. The SFT requirements pin Transformers 4.46.3, satisfying the project's **Transformers >= 4.37.0** requirement. Install a PyTorch build appropriate for the host GPU and CUDA environment separately.

```bash
# In a dedicated Python 3.10/3.11 CUDA environment, from the repository root:
python -m pip install -r finetuning/requirements.txt
nvidia-smi

python finetuning/download_model.py \
  --repo Qwen/Qwen2.5-1.5B-Instruct \
  --source hf \
  --out models/qwen15b

python finetuning/train_lora.py \
  --model models/qwen15b \
  --train datasets/spider_semantic_5015/train.json \
  --valid datasets/spider_semantic_5015/valid.json \
  --out runs/qwen15b-semantic-lora \
  --max-length 4096 \
  --rank 16 \
  --epochs 3
```

Adapters and tokenizer files are written under the training output's `adapter/` directory. `merge_adapter.py` can export a standalone merged model. Model weights and generated checkpoints should remain outside Git history.

The standalone SFT model is a SQL synthesis specialist. Agent orchestration, tool authorization, SQL validation, and execution remain backend responsibilities. The training and prediction CLIs are separate entry points from the multi-agent runtime model adapter.

### Execution accuracy protocol

Execution accuracy compares generated-query results with reference-query results under an evaluator's execution rules. It is different from SQL string equality, dataset compilation, or workflow completion rate.

For a baseline/tuned comparison, keep the evaluation questions, input protocol, database files, evaluator revision, decoding settings, and SQL normalization policy fixed. Keep relative improvements and percentage-point differences explicit when comparing runs.

Prepare an evaluation JSON array in the same two-turn format as the predictor. Use the same file for both models:

```bash
EVAL_DATA=data/evaluation/dev.json

python finetuning/predict.py \
  --model models/qwen15b \
  --data "$EVAL_DATA" \
  --out results/base.sql

python finetuning/predict.py \
  --model models/qwen15b \
  --adapter runs/qwen15b-semantic-lora/adapter \
  --data "$EVAL_DATA" \
  --out results/lora.sql
```

The prediction script writes SQL, aligned gold files, raw generations, and completion metadata with hashes. It rejects overlong evaluation inputs instead of dropping difficult rows.

The evaluation wrapper supports the [Spider test-suite evaluator](https://github.com/taoyds/test-suite-sql-eval):

```bash
git clone https://github.com/taoyds/test-suite-sql-eval tools/test-suite-sql-eval

bash finetuning/eval_exec.sh \
  results/base.sql raw/spider/database raw/spider/tables.json

bash finetuning/eval_exec.sh \
  results/lora.sql raw/spider/database raw/spider/tables.json
```

Original Spider databases provide the single-database EX setting. Multi-database test-suite evaluation requires the corresponding test-suite database resources. Keep the same evaluator checkout and flags for both model runs.

`finetuning/prepare_data.py` creates the separate natural-language-question plus DDL format. It should not overwrite the supplied structured semantic training files. The 602-example training-domain holdout is not the official Spider dev set.

## Quick start: application runtime

The main application runs through a Python CLI and an MCP business service. It exports Markdown reports and SVG charts. The repository does not require a web dashboard to run the analytical workflow.

### 1. Install application dependencies

Use Python 3.12 or newer for the application. The recorded local integration run used Windows with Python 3.14.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` to activate the environment and `Copy-Item .env.example .env` to create the configuration file.

### 2. Configure PostgreSQL and retrieval services

Edit `.env` before running preparation:

| Variable | Purpose |
| --- | --- |
| `DATAGEN_DATABASE_URL` | PostgreSQL setup and semantic catalog connection. |
| `DATAGEN_QUERY_DATABASE_URL` | Optional separate business-query connection. |
| `DATAGEN_METADATA_SCHEMA` | Schema containing semantic and retrieval metadata. |
| `DATAGEN_POSTGRES_PASSWORD` | Local Compose database password. |
| `DATAGEN_EMBEDDING_URL` | Complete OpenAI-compatible embeddings endpoint URL. |
| `DATAGEN_EMBEDDING_API_KEY` | Embedding service credential. |
| `DATAGEN_EMBEDDING_MODEL` | Embedding model identifier. |
| `DATAGEN_EMBEDDING_DIMENSIONS` | Actual embedding output dimension. |
| `DATAGEN_RERANK_URL` | Complete Cohere-style reranking endpoint URL. |
| `DATAGEN_RERANK_API_KEY` | Reranking service credential. |
| `DATAGEN_RERANK_MODEL` | Reranking model identifier. |
| `OPENAI_API_KEY` | Chat model credential for live agent decisions. |
| `DATAGEN_MODEL` | An account-accessible chat model. |

The `DATAGEN_*` names are retained for compatibility with the inherited runtime configuration. Do not commit a populated `.env` file. URL-encode special characters in database passwords.

```bash
docker compose up -d
```

The provided Compose service runs PostgreSQL with pgvector and binds the database port to localhost. Preparation needs the privileges to create the configured objects and extension. Production query credentials should be provisioned separately with the necessary restricted access.

Embedding and reranking services are configured separately from the chat model. Changing the embedding space requires preparing a compatible catalog again; the application does not silently truncate vectors to a different dimension.

### 3. Publish the example business catalog

```bash
python prepare_data.py \
  --config config/semantic/sales.yaml \
  --root data/research
```

This step uses PostgreSQL and the configured embedding endpoint. It creates a published catalog snapshot and a small local catalog pointer under the root directory.

### 4. Run the scripted integration demo

```bash
python main.py \
  --root data/research \
  --run-id demo_sales \
  --demo \
  --auto-confirm
```

`--demo` replaces chat decisions with the supplied script. PostgreSQL, MCP, calculations, chart rendering, artifacts, and checkpoints still execute. The CLI demo still requires configured retrieval services and may make billable embedding/reranking calls. Local fake retrieval endpoints are supplied by the automated test fixtures, not implicitly enabled by `--demo`.

Find the exported report and charts under:

```text
data/research/deliveries/demo_sales/
```

### 5. Run live model decisions

Set `OPENAI_API_KEY` and `DATAGEN_MODEL`, then run:

```bash
python main.py \
  --root data/research \
  --run-id live_sales_001 \
  --query "Compare east-region paid revenue in August and September 2026, identify the channel contributions, and produce a chart and report."
```

Per-role model settings are available in [`config/agent_models.yaml`](config/agent_models.yaml). Provider packages beyond the default OpenAI integration may require additional dependencies.

### 6. Resume an existing run

```bash
python main.py \
  --root data/research \
  --run-id demo_sales \
  --demo \
  --auto-confirm \
  --resume
```

Use the same root, run ID, and compatible run configuration. The runtime refuses to overwrite an existing run as a new task. A changed business snapshot is also rejected to avoid mixing data versions during one analysis.

## Evaluation and quality assurance

The evaluation design covers business correctness, actual tool execution, and workflow reliability.

### Business acceptance

The seven recorded acceptance checks are:

| Check | Expected behavior |
| --- | --- |
| Monthly paid revenue | August 2,000; September 1,600. |
| Monthly paid order count | Four paid orders in each month. |
| Monthly average order value | August 500; September 400. |
| Channel revenue | Live 1,900; Search 1,700 over the example period. |
| Region without matching data | Return an empty result. |
| September paid order count | Four orders, excluding the unpaid fixture order. |
| Duplicate dimension key | Reject publication and preserve the previous valid snapshot. |

The six query checks use handwritten SQL to test canonical validation and execution. The seventh checks preparation integrity. Run them after preparing the sample catalog with `python -m evals.business_acceptance --root data/research`. They are business acceptance checks, not seven independent model-generated Text-to-SQL benchmark questions.

### Automated test coverage

The default enterprise test suite contains the following 68 recorded cases, including parameterized cases:

| Module | Cases | Coverage |
| --- | ---: | --- |
| Harness | 5 | Completion references, permissions, repair routing, evidence requirements, bounded history. |
| Integration | 2 | Real MCP graph execution, restart, and worker-to-review recovery. |
| PostgreSQL catalog | 4 | Semantic authority, business/vector separation, vector reuse, publication failure. |
| Retrieval | 28 | Fusion, embedding response checks, reranking validation, indexing, and semantic constraints. |
| Runtime | 6 | Replanning, failed review, task completion, context, and persistent budgets. |
| Services | 23 | SQL restrictions, calculations, artifact lineage, Python failures, and report consistency. |
| **Total** | **68** | **Recorded run: all passed.** |

Run the suite:

```bash
python -m pytest -q -ra --junitxml=validation/pytest_results.xml

python -m ruff check --select E9,F \
  src main.py prepare_data.py evals tests/enterprise
```

Database-backed tests require a dedicated PostgreSQL database with pgvector. Its name must end in `_test`:

```bash
export DATAGEN_TEST_DATABASE_URL='postgresql://USER:PASSWORD@127.0.0.1:5432/d17insight_test'
python -m pytest -q -ra
```

Without that variable, the suite explicitly skips tests that require PostgreSQL. A run with skipped integration tests is not equivalent to the recorded full 68-case pass.

The integration tests use real PostgreSQL and MCP processes, scripted chat decisions, and explicit local fake HTTP embedding/reranking fixtures. They test contracts and workflow execution without claiming to measure live retrieval relevance or the fine-tuned model's EX score.

### End-to-end task evaluation

```bash
python -m evals.run \
  --root data/research \
  --demo \
  --output data/eval-demo.json
```

The supplied scripted task checks the known revenue decline and channel contribution results. For live task evaluation, omit `--demo` and supply an appropriate task file. Expected values are used after execution for grading rather than injected into the model context. Inspect the generated evaluation JSON, including errors and completion status, when interpreting a run.

Recorded evidence is collected under [`validation/`](validation/), including the [pytest report](validation/pytest_results.xml), [business acceptance results](validation/business_acceptance.json), and [scripted task evaluation](validation/demo_evaluation.json).

## Repository map

```text
D17Insight/
├── main.py                       # Agent workflow CLI
├── prepare_data.py               # Trusted business catalog publication
├── compose.yaml                  # Local PostgreSQL + pgvector
├── config/
│   ├── agents/                   # Role prompts and tool allowlists
│   ├── semantic/                 # Business semantic preparation configuration
│   ├── agent_models.yaml         # Per-role model settings
│   └── runtime.yaml              # Execution budgets
├── src/
│   ├── core/                     # State, nodes, routing, and checkpoints
│   ├── runtime/                  # Harness, MCP transport, policy, and context
│   ├── services/                 # Semantics, retrieval, SQL, analytics, artifacts
│   └── mcp_servers/              # Business tool server
├── examples/                     # Small business fixture data
├── tests/enterprise/             # Default automated test suite
├── evals/                        # Frozen task evaluation and grading
├── finetuning/                   # Qwen download, LoRA SFT, inference, evaluation
├── datasets/spider_semantic_5015/ # Structured dataset and construction metadata
├── validation/                   # Recorded evaluation evidence
└── docs/                         # Detailed and inherited implementation documents
```

The root README is in English. Some historical implementation documents and dataset business labels are retained in their original language.

## Extending the platform

### Add a business dataset

1. Prepare trusted table sources and a logical-view definition.
2. Specify grain, keys, relationships, time field, metrics, units, dimensions, and filters.
3. Add field descriptions, business documents, and reviewed query examples.
4. Publish through `prepare_data.py`.
5. Add acceptance cases for expected results and invalid configurations.
6. Evaluate dataset discovery and QuerySpec interpretation separately from SQL generation.

### Add a model specialization

Keep the specialist's input contract aligned with the request format produced by Search and the format accepted by the backend. A standalone SQL model should receive the approved semantic and Schema context; model selection should not grant new tool permissions or widen the backend SQL policy.

### Add analytical capabilities

Prefer a business tool with an explicit input/output contract for a repeated calculation. Store its result as an artifact with input lineage, expose it only to the relevant roles, and add meaningful checks for both successful results and failure behavior.

## Design boundaries

- The online example targets configured logical views and a bounded SQL subset, rather than arbitrary warehouse exploration.
- A valid QuerySpec and SQL do not prove that an ambiguous user question was interpreted correctly; semantic disambiguation remains a Search responsibility.
- Numeric report checks are conservative and do not establish every semantic relationship between an indicator and a cited value.
- Data publication, task checkpoints, and individual tool operations are separate persistence boundaries. Recovery can replay work inside an interrupted node.
- The Python execution option is not a multi-tenant sandbox. Production deployments need appropriate isolation, authorization, and infrastructure controls.
- The Spider dataset's automatically derived technical semantics are different from business-owner-reviewed enterprise metric definitions.

## Acknowledgments and licensing

D17Insight is derived from [DATAGEN](https://github.com/starpig1129/DATAGEN), with additions for authoritative business semantics, SQL/Analysis separation, MCP tools, runtime validation, durable artifacts, evaluation, and the Spider-derived training workflow. The upstream MIT copyright and license are retained in [`LICENSE`](LICENSE); see [`README-upstream.md`](README-upstream.md) for the inherited project description.

Licenses apply by component:

- **Application code:** MIT, subject to the retained upstream notices.
- **Spider source and derived dataset:** CC BY-SA 4.0, with source attribution and transformation provenance in the dataset directory. The code license does not replace the dataset license.
- **Qwen tokenizer/model assets:** Follow the upstream Qwen2.5-1.5B-Instruct license and model card. The included tokenizer provenance identifies its source; model weights are obtained separately.
- **External dependencies and evaluators:** Their respective licenses continue to apply.

Please cite the original Spider work when using the dataset:

```bibtex
@inproceedings{yu-etal-2018-spider,
  title = "Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task",
  author = "Yu, Tao and others",
  booktitle = "Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing",
  year = "2018",
  url = "https://aclanthology.org/D18-1425/"
}
```

Useful upstream references: [Spider](https://yale-lily.github.io/spider), [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [LangGraph](https://github.com/langchain-ai/langgraph), [Model Context Protocol](https://modelcontextprotocol.io/), and [pgvector](https://github.com/pgvector/pgvector).
