# E006 首轮原生调用开发集

每组 144 道历史题、12 道快照题、12 道常识和 12 道不支持的时间范围题。后两列任务只检验未调工具且有普通文本，未核实内容。输入和输出为历史题每题平均 Token。

|模型|模式|历史正确|快照正确|常识未调|越界未调|输入|输出|
|---|---|---:|---:|---:|---:|---:|---:|
|qwen2.5:1.5b|fine|89|3|12|0|1805.17|20.96|
|qwen2.5:1.5b|param|24|2|12|0|576.17|23.62|
|qwen2.5:7b|fine|144|9|12|8|1805.17|19.92|
|qwen2.5:7b|param|144|11|12|0|576.17|35.25|

## qwen2.5:1.5b fine
{'text_or_empty': 18, 'missing': 10, 'ok': 89, 'wrong_tool': 21, 'invalid': 4, 'multiple': 2}
- metric cpu 23/36
- metric gpu 18/36
- metric gpu_temp 26/36
- metric ram 22/36
- aggregation avg 29/48
- aggregation max 29/48
- aggregation min 31/48
- window 1h 29/48
- window 24h 39/48
- window all 21/48
## qwen2.5:1.5b param
{'text_or_empty': 30, 'missing': 7, 'wrong_tool': 80, 'ok': 24, 'invalid': 3}
- metric cpu 0/36
- metric gpu 15/36
- metric gpu_temp 9/36
- metric ram 0/36
- aggregation avg 14/48
- aggregation max 4/48
- aggregation min 6/48
- window 1h 2/48
- window 24h 12/48
- window all 10/48
## qwen2.5:7b fine
{'ok': 144}
- metric cpu 36/36
- metric gpu 36/36
- metric gpu_temp 36/36
- metric ram 36/36
- aggregation avg 48/48
- aggregation max 48/48
- aggregation min 48/48
- window 1h 48/48
- window 24h 48/48
- window all 48/48
## qwen2.5:7b param
{'ok': 144}
- metric cpu 36/36
- metric gpu 36/36
- metric gpu_temp 36/36
- metric ram 36/36
- aggregation avg 48/48
- aggregation max 48/48
- aggregation min 48/48
- window 1h 48/48
- window 24h 48/48
- window all 48/48