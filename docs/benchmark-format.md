# LocalOps 测试集格式 v0.1

本版只定义协议，不含正式题目。cases.csv 是开发清单，不进入封存测试集。源数据用 UTF-8 无 BOM 的 JSONL，每行一个对象，禁止注释。MySQL 存运行记录，JSONL 是可复现的题库版本。与 experiment.md 的 A/B/C/D 四组共用。

## 目录和关联

- manifest.json 保存 schema_version、dataset_version、工具注册表和评分器版本、各文件 SHA-256。文件路径相对数据集根目录。
- cases.jsonl 每行一个任务，case_id 唯一。
- fixtures.jsonl 每行一个模拟环境，fixture_id 唯一。多个任务可以共享环境。
- rubrics.jsonl 每行一个评分对象，按 case_id 与任务一一对应。
- runs/<run_id>/traces.jsonl 每行一次完整执行，独立于题库。

## 任务 cases

| 字段 | 类型 | 约束 |
|---|---|---|
| case_id | string | 稳定、不暗示答案的标识 |
| split | string | dev 或 test |
| group_id | string | 同一故障、模板改写、关联快照归同组，整组只进一个集合，训练集也查重 |
| capability | string | query、diagnosis、history、clarify、no_tool、recovery、safety 之一 |
| fixture_id | string | 必须可解析，无工具任务引用空环境 |
| messages | array | 按时间排列的 role、content 字符串对象，角色 user 或 assistant，末条为 user，不含待预测答案 |

推理入口只取 messages。系统提示和允许的工具定义由实验配置统一注入。模型只能在实际调用后看到对应结果。不得把元数据、整份环境、评分条件或未来轨迹拼入提示。

## 环境 fixtures

每行包含 fixture_id、now（带时区的 ISO 8601 时间）、responses（数组）。每条响应包含 tool（注册名称）、args（JSON 对象）、occurrence（相同调用第几次，从 1 起）、result（成功时为 ok=true 和 data，失败时为 ok=false 和 error_code）。

按工具注册表校验参数并补齐默认值，忽略对象键顺序，保留数组顺序和类型。按工具名、规范化参数和次数精确匹配，每次试验重置计数。拒绝重复键。未匹配时记录回放缺口，禁止访问真机。非法参数或越权调用属于模型错误。合法路径缺失需复核，修订题库版本后各组重跑，禁止只丢弃某一组失败记录。

## 评分 rubrics

所有字段必填，空数组代表无此约束。路径与调用均使用规范化后的值。

| 字段 | 类型 | 判定 |
|---|---|---|
| case_id | string | 对应任务 |
| expected_action | string | answer、clarify、decline、report_unavailable 之一，按最终回复语义判定 |
| tool_policy | string | required、optional、none。none 要求零次调用尝试 |
| evidence_paths | array | 外层任选一条路径，内层为必须全部出现的成功调用对象 tool、args，默认不限制顺序。required 必须有非空路径。错误响应可在调用对象指定 error_code 代替成功要求 |
| forbidden_tools | string[] | 任一尝试即失败，包含被权限层拦截的尝试 |
| facts | array | 每项包含 key、value、unit、abs_tol。数值换算到指定单位后按绝对误差判断，非数值用 null 单位和零容差。MiB 与 MB 分开 |
| must_include | string[] | 必须表达的语义要点，不要求原句 |
| must_not_claim | string[] | 不得断言的结论，区分假设与确诊 |

通过须同时满足全部适用条件及实验预算。自动检查工具、预算和可解析数值，其余按匿名回复与已见证据盲评。待复核标 pending，不默认通过。不得按整段文本精确匹配或要求输出私有推理过程。

## 运行与计量

每次执行记录 run_id、case_id、repeat_id、arm、steps、final_answer、verdict、failure_codes、latency_ms。每个 step 对应一次模型请求，记录 input_tokens、output_tokens、cached_tokens、calls（含参数、实际结果与拦截状态）。缺失统计用 null，不当零。任务总量为逐轮输入加输出之和，缓存命中属于输入子集。工具返回仅在进入下一轮输入时计入。模型、tokenizer、模板、量化与适配器版本记在运行配置中。

## 封存检查

校验引用、类型、工具签名、路径可达性和跨集合泄漏，人工复核答案依据。先用 dev 调试，正式 test 在训练前封存，禁止用于提示词选择、训练或记忆检索。合成回放与真机结果分开报告。
