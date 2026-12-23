# Laya 网络架构

本图依据 **English checkpoint `convaiinnovations/laya`** 的固定版本源码与配置绘制。
这是 Laya 的公开实现，不代表 TypeSafe Jev 的内部结构。

## 数据路径

1. 每个问题独立构造 `[CLS] type question: instructions [SEP] [MASK] option0 ... [SEP] state [SEP]`。
2. ModernBERT-large 输出 `[B,L,1024]`：28 层、16 个注意力头、中间维度 2624；局部窗口配置 128，每 3 层使用全局注意力，从第 1 层开始。
3. 将三种问题类型的可学习向量加入全部 token 表示；再经过 2 层额外 TransformerEncoderLayer。该部分 16 个头、中间维度 4096、Pre-LN、ReLU、dropout 0.1。
4. Gather 所有选项 `[MASK]` 的表示，得到 `[B,K,1024]`。
5. 共享评分器 `LayerNorm(1024) -> Linear(1024,1024) -> GELU -> Linear(1024,1)` 输出每个选项的 logit。
6. 屏蔽填充选项，再根据类型与选项数选择温度，计算 `softmax(logits/T)`。Choice 返回最高概率选项，Score 返回等级期望，Noul 返回 true 概率。

辅助行动分支将最后 head 的 `[CLS]` 向量与四个概率统计量拼接，经 `1028 -> 256 -> GELU -> 2` 输出行动 logits。四个统计量来自 **未温度校准、detach 后的 logits**，分别为最高概率、前两项差值、归一化熵、选项数/255。输出维度 2 由本检查点配置中的一个 escalate 成本项加默认行动得到。

多个问题作为 batch 中不同序列并行处理；state 文本存在于每条序列。B 是问题序列数量，K 为批内填充后的最大选项数。它不包含自回归解码，也没有在此版本中将同一 state 只编码一次后跨问题共享。

检查点 `max_len=512`，与主干配置的 `max_position_embeddings=8192` 是两个不同限制。本图使用检查点的实际输入长度配置。

## 可追溯来源

核对日期：2026-11-02。

- [DecisionModel 与 build_sequence 源码，固定 commit](https://github.com/NandhaKishorM/laya/blob/9ac2115df190748bdfae6a7b1f6e57081f1b7527/laya/common.py)
- [推理与校准后处理，固定 commit](https://github.com/NandhaKishorM/laya/blob/9ac2115df190748bdfae6a7b1f6e57081f1b7527/laya/agent.py)
- [主干配置，固定 revision](https://huggingface.co/convaiinnovations/laya/blob/c5d78730f3493e4fe16d61507ef4b78eef7318cf/encoder/config.json)
- [检查点配置，固定 revision](https://huggingface.co/convaiinnovations/laya/blob/c5d78730f3493e4fe16d61507ef4b78eef7318cf/rl_agent_config.json)

## 重新生成

使用用户提供的 `D:\projects\PlotNeuralNet` 中 `pycore.tikzeng` 和 `layers/Box.sty`；无需下载模型权重。

在本目录执行：

```powershell
python draw_laya.py --plotneuralnet D:/projects/PlotNeuralNet
xelatex -interaction=nonstopmode -halt-on-error laya_architecture.tex
pdftoppm -singlefile -scale-to 2600 -png laya_architecture.pdf laya_architecture
```

输出为可编辑 Python 与 TeX、矢量 PDF 和高清 PNG。中文字体使用 Microsoft YaHei。
