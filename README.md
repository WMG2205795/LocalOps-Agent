# LocalOps Agent
Windows 笔记本的本地小模型运维助手。第一项交付为MVP Agent, 即可以使用自然语言通过LLM进行系统快照查询的最简单Agent。

## 本机运行
在项目根目录执行 PowerShell 命令。当前复用已安装 psutil 的 Miniconda，其他环境可用 requirements.txt 安装依赖。

    & "$HOME\miniconda3\python.exe" collector.py
    & "$HOME\miniconda3\python.exe" -m unittest -v

CPU 为 1 秒采样，内存为系统可用物理内存，GPU 由 nvidia-smi 随后读取。快照含 UTC 时间，默认只打印 JSON。GPU 读取失败保留错误类型，不能按零使用率处理。未运行后台服务。

## 开发记录
- D002 先用 psutil 和驱动附带的 nvidia-smi 验证数据字段。子进程有启动成本，持续采集前对比 NVML 的延迟与资源占用。
- 下一步为 MySQL 时间序列存储和历史查询，随后接入本地模型。先比较原始模型与微调模型、单轮与多轮工具调用。项目末期再判断是否扩展 AIOpsLab。
- [技术档案](docs/README.md) · [实验设计](docs/experiment.md) · [测试集规范](docs/benchmark-format.md)
