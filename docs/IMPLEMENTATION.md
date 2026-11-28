# DATAGEN 改造实现与运行边界

本目录是基于用户提供的 DATAGEN 压缩包修改后的源码。原版权和 LICENSE 保留，原 README 保存为 README-upstream.md。没有把脚本模型的演示结果作为真实大模型准确率，也没有生成虚构的简历提升数字。

## 实际接通的链路

`prepare_data.py` 使用可信 YAML 将本地 CSV 导入 PostgreSQL 业务表，生成数据画像，检查维度键唯一性、缺失维度键和逻辑视图粒度。准确语义定义写入 PostgreSQL 配置表；检索文本及 Embedding 写入 PostgreSQL+pgvector。同一事务发布内容寻址的业务 schema、语义配置与检索材料。业务 MCP 子进程从 PostgreSQL 读取同一发布快照。本地 catalog.json 只有目录 ID，没有业务数据或语义定义。详见 [数据库与检索设计](DATABASE_AND_RETRIEVAL.md)。

主图：Hypothesis → HumanChoice → Supervisor → Search/SQL/Analysis/Visualization/Report → QualityReview → NoteTaker → Supervisor；审核局部修改回专家，replan 经 NoteTaker 回 Supervisor。Refiner → HumanReview → Supervisor/END。共十个 Agent 和两个人工节点；没有新增绕过审核的 SQL→Analysis 边。

活动角色通过 BaseAgent、AgentFactory 和 Harness 执行。Supervisor 已替换 Process；旧 process_agent.py 和 code_agent.py 仅保留导入兼容别名，不在主图重复注册。提示词继续通过上游 AgentConfigLoader 读取 AGENT.md 和共享规则。

## 输入与查询

Search 调用目录、指标、候选值工具，提交经过 Pydantic 和正式配置校验的 QuerySpec。SQL 的 LLM 根据规范直接写 SQL，工具层不生成或编译 SQL。后端将 SQLGlot AST 与指标投影、分组、时间和强制条件比对，再保存不可变 SQL 和 validation_ref；执行时重新核对引用绑定和数据快照。

当前支持一个逻辑视图上的规范聚合 SELECT、AND 等值过滤、半开时间区间、允许字段排序和有限 LIMIT。Joins/CTE/子查询/窗口/写入/外部文件函数等在模型 SQL 中拒绝。复杂关联写在可信准备配置中的逻辑视图中，准备时检查粒度。该范围是明确的支持子集，不是通用 Text-to-SQL 引擎，也不宣称能静态证明任意 SQL 的业务正确性。

固定分析工具支持两期比较和维度贡献。零分母返回 null，不制造增长率。贡献可以为负或超过100%，不能强行归一化为全正数。候选值工具在PostgreSQL业务视图上使用参数化查询和分页。数据集检索执行Embedding与BM25双路召回、RRF融合、按数据集聚合命中证据、模型Rerank。文本和向量以相同document_id、dataset_id和snapshot_id绑定。检索失败显式报错，不静默降级。RAG材料不能替代PostgreSQL语义配置中的公式、字段约束或关联配置。

## 计算执行

固定函数直接读取数据引用计算，结果写回产物库。生成 Python 先解析输入引用，准备 inputs/manifest.json（引用到 JSON 文件的映射）、analysis.py、outputs 目录。代码必须输出 outputs/result.json，图片可写 outputs/*.png。后端收集代码、日志和结果引用。

生成代码默认关闭，只有主机启动参数 `--allow-python` 开启。AST允许列表、超时、精简环境等只提供有限执行控制，**不是操作系统或容器安全沙箱**。不能让不可信用户使用该开关，不能把本实现描述成网络隔离、内存强限制或完整后代进程隔离。运行任意模型代码应另接真正隔离的执行器。

固定图表工具使用依赖轻的SVG渲染，避免宿主机字体扫描阻塞。Matplotlib/SciPy保留在分析环境中，供明确启用的Python代码使用。最终交付会导出SVG并在Markdown报告中引用。

## Harness、上下文和恢复

Harness 统一角色工具允许列表、模型/工具/节点计数、总耗时、内部迭代次数、输出Schema和成功工具回执。模型未真正得到要求的产物，不能用一句“完成”绕过执行。底层模型SDK重试关闭，MCP不盲目重放执行状态不确定的操作；超时后当前MCP通道拒绝继续提交，需检查执行记录。

每次内部模型调用前重组角色上下文；工具结果作为配对ToolMessage返回。超限时归档整个完成的调用序列，不能留下孤立ToolMessage。大结果先可靠保存，随后由单线程、有界队列异步生成提取式摘要；摘要记录来源和内容摘要值，不直接修改图状态。当前摘要是确定性截取，**不是已实现的大模型高质量压缩**。上下文使用保守UTF-8字节预算，实际模型用量以usage_metadata记录，不冒充精确tokenizer预算。

SQLite检查点保存图状态，Artifact Store保存完整JSON产物及引用谱系。无有效模型或未完成数据准备时显式失败。run-id有格式限制并用独立SQLite排他锁防止同一运行并发写入，进程退出可释放锁。恢复使用已有检查点，普通恢复不重新初始化任务；HumanReview继续请求保留累计用量和原有证据，不通过反复新建任务清空全局预算。

## 审核、记录和失败

QualityReview 审核当前任务和明确review_target。后端强制检查产物种类、输入谱系、引用有效性、Finding数值以及报告数字；LLM负责解释、目标覆盖和证据边界。程序检查失败不能被模型的pass覆盖。报告数字检查是保守数值集合核验，不是通用语义证明，尤其不能自动证明因果解释。

局部失败进入revise；上游规范错误或阻塞进入replan，经NoteTaker交Supervisor。Search修正只关闭关联问题，不清除全部运行问题。固定函数、动态代码和写报告都有独立产物记录；带request_id的操作拒绝用同一ID提交不同内容。保持单运行串行执行，不宣称分布式exactly-once。

NoteTaker只提供解释性摘要与合法Finding重点，任务状态、审核状态、待满足数据请求和引用由后端提交。无效摘要保留旧摘要和正式问题。新SQL仅在数据集、规范版本、过滤和期间一致且列满足请求时，才关闭对应DataRequest。Supervisor FINISH要求批准报告、必需角色任务、无阻塞/未满足请求；到END不自动视为成功。

## 验证边界

`--demo` 使用明确标注的脚本聊天模型；MCP进程、PostgreSQL查询、Embedding/Rerank接口、固定计算、绘图、产物写入及检查点仍执行。该参数不保证零API费用。演示仅支持样例销售问题，不能把其他问题的脚本演示当成智能分析。pytest集成用例使用明确的假Embedding/Rerank HTTP服务，不产生模型质量结论。

默认pytest执行 tests/enterprise，覆盖新协议、真实MCP主图和恢复。tests下原始上游测试保留供参考，其Process/Coder及旧节点接口已不再代表活动实现；没有将原测试的结果冒充新架构验证。原有网页搜索及旧供应商模块仍保留为上游参考，未进入默认经营分析工具允许列表。活动模型默认OpenAI兼容接口，可配置Anthropic/Google/Ollama并安装相应集成包；其他上游Provider没有宣称已在新Harness中验证。

`evals/tasks.jsonl`只有一条可手算的冒烟任务，标准答案只交给执行后的评分器。要报告简历指标，需要独立冻结真实任务集、配置模型、重复运行并做人工语义验收。不能把演示中的100%报告为LLM效果。评测记录聊天模型输入/输出Token、工具次数和耗时；可选择提供聊天价格得到未考虑缓存折扣的成本估算。Embedding/Rerank费用没有自动计入该聊天成本估算，须按服务商账单另计。
