# E003 单工具原生调用基线
在项目根目录激活 localops 后运行 python -m agent --model qwen2.5:7b，输入 /exit 退出。每个问题独立。python -m agent --compare "现在CPU占用是多少？" 对比两种模型。--log 追加完整输入、模型消息、工具证据及分轮耗时和 Token 到 logs/agent.log，默认关闭。测试命令 python -m unittest agent.test_runtime。

首轮统一 Ollama tools，temperature=0、seed=42、num_ctx=4096、num_predict=256。仅允许一次空参数 get_system_status，读取最后一条采样与库统计。第二轮不提供工具，只复述结果。无自动重试、文本补救或模型特判。旧 agent_demo.py 仅作历史对照。
 
| 真机探索问题 | 1.5B | 7B |
|---|---|---|
| 现在CPU占用是多少？ | 文本 JSON | 执行，28.90%，未说明年龄 |
| LocalOps数据库有多少条监控记录？ | 文本 JSON，额外参数 | 文本 JSON |
| 查询当前电脑的系统状态 | 文本 JSON | 执行，MiB 被写成 MB |
| CPU是什么？ | 文本 JSON | 直接回答 |

前两题原始日志将文本 JSON 归入 no_call，之后增加 text_call 诊断，不执行文本。executed 只表示执行后获得回答。首轮请求一致，模型模板和后端解析可能影响结果，动态 SQL 数据也会变化。四题仅作调试，不能当独立测试集。
下一阶段分开统计调用意图、协议、名称、参数、事实和单位。先增加有区分度的工具及无需工具负例，固定快照后再比较多轮状态机、LangGraph 和微调模型。
