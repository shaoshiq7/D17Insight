# PostgreSQL、语义配置与混合检索

## 存储边界

项目使用一个 PostgreSQL 服务，以不同 schema 和表分离业务数据、权威语义配置、RAG文本与向量。pgvector 是 PostgreSQL 扩展。RAG不存整份业务行数据；原始数据只进入业务表。查询产生的小规模结果和分析产物仍由SQLite Artifact Store持久化；LangGraph检查点继续使用SQLite。本次没有迁移这两类运行存储。

| 位置 | 内容 | 权威范围 |
|---|---|---|
| `business_<snapshot>/orders, channels` | 从原始CSV导入的业务行 | 本次发布的业务数据 |
| `business_<snapshot>/sales_orders` | 预定义的逻辑View | 受控关联和字段投影 |
| `datagen.semantic_datasets` | 描述、字段含义、字段约束、粒度、时间、维度、过滤、可信视图定义等JSONB | 数据集正式定义 |
| `datagen.semantic_metrics` | 指标公式、说明与口径 | 指标正式定义 |
| `datagen.semantic_relationships` | 物理表关联键配置JSONB | 关联正式定义 |
| `datagen.retrieval_documents` | 文本、类型、dataset_id、document_id、snapshot_id、元信息、`vector(N)` | 搜索候选和背景知识；不覆盖正式定义 |
| `datagen.catalog_snapshots` | 画像、业务schema、向量模型和维度、向量空间指纹、文档数 | 快照描述 |
| `datagen.catalog_publications` | catalog_id指向的已发布快照 | 当前发布指针 |

`datagen` 可用 `DATAGEN_METADATA_SCHEMA` 调整。关联配置在准备阶段完成校验与View创建。Search看到逻辑数据集；SQL模型不能自行关联物理表。字段约束当前实现过滤值的类型与枚举检查，不宣称实现任意约束语言。

本地 `catalog.json` 只存 `catalog_id`，例如 `{"catalog_id":"sales"}`。它不是语义配置副本。代码不再读取旧 semantic.json、embeddings.json 或DuckDB文件。已有DuckDB数据文件没有原地转换；应从保留的源数据重新执行准备。

## 配置和启动

安装依赖、复制.env.example为.env。需准备：

```dotenv
DATAGEN_POSTGRES_PASSWORD=自行设置的本地数据库密码
DATAGEN_DATABASE_URL=postgresql://datagen:对应密码@127.0.0.1:5432/datagen
DATAGEN_QUERY_DATABASE_URL=
DATAGEN_METADATA_SCHEMA=datagen

DATAGEN_EMBEDDING_URL=https://服务商提供的完整embeddings地址
DATAGEN_EMBEDDING_API_KEY=向量模型密钥
DATAGEN_EMBEDDING_MODEL=可用的Embedding模型ID
DATAGEN_EMBEDDING_DIMENSIONS=模型实际输出维度

DATAGEN_RERANK_URL=https://服务商提供的完整rerank地址
DATAGEN_RERANK_API_KEY=重排模型密钥
DATAGEN_RERANK_MODEL=可用的Rerank模型ID

OPENAI_API_KEY=聊天模型密钥
DATAGEN_MODEL=可用的聊天模型ID
```

连接URL内密码中的特殊字符需URL编码；DATAGEN_POSTGRES_PASSWORD填写未编码的原密码。URL不自动补`/v1`或`/rerank`。Embedding采用OpenAI兼容输入输出；Rerank采用Cohere风格协议。不是任意服务商的任意接口都无需适配。聊天模型YAML的base_url不影响这两个客户端。

```powershell
docker compose up -d
python prepare_data.py --root data/research
python main.py --root data/research --query "分析2026年9月华东成交额相比8月的变化，定位主要下降渠道，生成图表和报告。"
```

也可使用已有PostgreSQL+pgvector。准备账号需要创建扩展/schema/表/View和写入权限，应使用独立DATAGEN数据库。准备不执行DROP，也不会覆盖同名物理表；相同快照复用，不同快照创建新schema，旧快照保留。

生产使用应在准备后换成受限的运行账号：元数据连接只需读取配置/检索表；查询账号只需访问本次逻辑视图及读取发布指针。`DATAGEN_QUERY_DATABASE_URL`可指定单独只读查询账号，不填写时沿用主连接，但后端依然开启只读事务。项目没有自动创建和管理数据库用户。业务查询设置15秒statement_timeout、5秒lock_timeout、16MB work_mem；work_mem不是进程总内存硬上限。

MCP只接收数据库连接和检索服务所需的环境变量；聊天模型密钥不会传入业务子进程。Python执行器另外使用精简环境，不继承数据库和检索密钥。不要把.env放进Git或交付包。

## 发布过程

1. 读取管理员维护的YAML及CSV，计算快照指纹。
2. 创建隔离的业务schema，COPY导入原始表并统计画像。
3. 检查维度键唯一性、缺失关联键、逻辑视图粒度与字段存在性。
4. 创建PostgreSQL逻辑View；写入准确语义定义与指标、关联配置。
5. 从表名描述、字段含义、指标简介、维度、业务文档、已审核查询构造文本。
6. 文本按3500字符切块；同一文本用于BM25和Embedding；批量调用Embedding模型。
7. 文本与向量按同一ID写入检索表，更新发布指针并提交事务。

Embedding失败、维度不匹配或配置校验失败会回滚本次发布，旧指针不受影响。准备阶段只有受信任配置能定义View；LLM不能写语义表。向量空间由接口地址、模型ID、维度共同标识；改变任一项需要重新准备。一个元数据schema固定一个向量维度，改变维度应使用新schema。

业务数据、语义和RAG材料属于同一快照。运行中切换发布指针会触发快照冲突，要求新建任务；不是让现有任务无提示地混用两份数据。本地locator与PostgreSQL提交没有跨系统事务；locator写失败时可用相同配置重新准备恢复。

## 文档来源与已验证查询

YAML的 `field_descriptions` 提供字段含义，`business_documents` 支持内联text或相对path，且每篇材料明确绑定dataset_ids；跨数据集文档分别建立可追踪的检索条目。

`verified_queries`必须提供审核来源reviewed_by、问题、完整QuerySpec及SQL。发布时仍执行正式规范校验和同一套SQL AST校验。该记录代表管理员维护的已审核查询示例；并不是LLM自行标记“verified”即可入库。当前没有从QualityReview自动追加可变查询记忆的后台任务。修改语义版本后，旧查询示例也必须重新校验。

检索返回的已审核SQL只是例子，新任务仍需Search生成规范、SQL模型生成SQL、后端重新校验。文档中的口径冲突不能覆盖semantic_metrics。

## 检索的实际执行

```text
用户问题
   ├─ Embedding模型 → pgvector余弦距离查询 → dense候选文档
   └─ 同快照的检索文本 → BM25 → lexical候选文档
                   ↓
            RRF：按document_id融合两路排名
                   ↓
        按dataset_id聚合；每个数据集保留最多3段证据
                   ↓
             Rerank模型重排候选数据集
                   ↓
       返回dataset_id、正式说明、重排分数和命中文本
                   ↓
       Search读取正式语义定义、解析候选值、生成QuerySpec
```

双路各召回最多40篇文本，RRF常数60，名次从1开始，公式`sum(1/(60+rank))`。融合后最多20个数据集进入Rerank，最终返回1–10个数据集。按数据集聚合避免同一张表的多个字段文档占满重排名额。

BM25由rank-bm25在内存构建，源文本持久化在PostgreSQL；不是PostgreSQL全文检索冒充BM25。支持英文词和中文单字/二元词切分。当前预算最多读取50000条元数据文本，超过时明确报错，需分区目录或换持久BM25服务。

向量相似度由PostgreSQL的pgvector `<=>` 算子计算，不在NumPy中计算。当前采用精确向量检索，没有创建HNSW/IVFFlat索引，优先避免多快照过滤造成近似召回不足；不宣称已经完成海量向量性能优化。

Embedding和Rerank是独立模型调用；Rerank实际调用模型接口，不用RRF分数或关键词规则代替。返回索引重复/越界、非有限数值、维度变化、向量为零、语料缺失等情况都报错。没有静默BM25降级。

## SQL执行与产物

SQL Agent仍根据Search规范直接生成PostgreSQL SQL。后端用SQLGlot按postgres方言验证单逻辑视图、准确公式、分组、等值条件和半开时间范围。执行使用同一校验绑定的不可变SQL，受控search_path、只读事务和服务端游标，最多接收10000行。

后端保存Search规范时附加`semantic_context`，从PostgreSQL绑定本次所选指标的准确公式、字段名与类型、强制过滤和字段约束。SQL模型通过load_artifact即可获得正式定义，不必从指标ID猜测底层金额字段；物理View SQL不会注入。该操作附加定义，不生成查询SQL，SQL仍由模型直接编写。

查询结果写入SQLite Artifact Store并返回dataset_ref。Analysis按引用读取完整结果计算，不把原始业务表复制到向量库。QualityReview与NoteTaker的审核—记录—调度回路不变。

## 验证与费用边界

普通pytest可运行独立单元测试；完整数据库集成需设置专用`DATAGEN_TEST_DATABASE_URL`，数据库名必须以`_test`结尾。测试只清理自己创建的随机schema，不应使用生产库。测试Embedding/Rerank为明确的本地假HTTP服务；CI配置使用原生PostgreSQL+pgvector。

`--demo`只替换聊天决策，仍需要数据库和Embedding/Rerank配置。prepare和真实检索可能计费。评测当前只自动估算聊天成本，Embedding/Rerank费用另计。没有真实模型密钥就不能宣称验证了真实模型召回率、重排质量或任务准确率。

参考：[pgvector](https://github.com/pgvector/pgvector)、[Psycopg事务](https://www.psycopg.org/psycopg3/docs/basic/transactions.html)、[Rerank接口](https://docs.cohere.com/v2/reference/rerank)。
