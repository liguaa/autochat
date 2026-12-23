"""Draw the source-verified English Laya checkpoint with PlotNeuralNet.

Run: python draw_laya.py --plotneuralnet D:/projects/PlotNeuralNet
Then: xelatex -interaction=nonstopmode -halt-on-error laya_architecture.tex
No model weights, torch, or Laya installation are required.
"""
from pathlib import Path
import argparse
import contextlib
import io
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plotneuralnet', type=Path, default=Path('D:/projects/PlotNeuralNet'))
    args = parser.parse_args()
    root = args.plotneuralnet.resolve()
    if not (root / 'pycore/tikzeng.py').is_file():
        parser.error(f'PlotNeuralNet not found: {root}')
    sys.path.insert(0, str(root))
    sys.dont_write_bytecode = True
    from pycore.tikzeng import to_head, to_cor, to_begin, to_Conv, to_generate, to_end

    arch = [to_head(str(root)), r'''
\usepackage{amsmath,amssymb,fontspec,xeCJK}
\setmainfont{TeX Gyre Heros}
\setCJKmainfont{Microsoft YaHei}
\setCJKsansfont{Microsoft YaHei}
\setCJKmonofont{Microsoft YaHei}
\usetikzlibrary{calc,fit,backgrounds}
\definecolor{Ink}{HTML}{172D41}
\definecolor{Muted}{HTML}{536879}
\definecolor{Blue}{HTML}{A3C6E8}
\definecolor{Teal}{HTML}{94CEBF}
\definecolor{Gold}{HTML}{E9C77F}
\definecolor{Lilac}{HTML}{C5B6DE}
\definecolor{Rule}{HTML}{D6E0E7}
\definecolor{Paper}{HTML}{F6F8FA}
''', to_cor(), to_begin(), r'''
\tikzset{
  every node/.style={font=\sffamily\small,text=Ink},
  arrow/.style={-{Stealth[length=2.4mm]},line width=.75pt,draw=Muted},
  aux/.style={arrow,dashed,draw=Muted},
  op/.style={draw=Rule,fill=Paper,rounded corners=2pt,align=center,
    minimum height=1.05cm,inner sep=7pt},
  note/.style={align=left,font=\sffamily\small,text=Muted},
  section/.style={anchor=west,font=\sffamily\bfseries\large},
}
\path[use as bounding box] (-.6,1.1) rectangle (32.7,-22.2);
\node[anchor=west,font=\sffamily\bfseries\Huge] at (0,.25) {Laya 网络架构};
\node[anchor=east,text=Muted] at (32,.25) {SOURCE-VERIFIED / ENGLISH CHECKPOINT};
\node[note,anchor=west] at (0,-.65) {convaiinnovations/laya · ModernBERT-large · 单次前向计算选项分数 · 非自回归决策};
\draw[Rule] (0,-1.2)--(32,-1.2);
\node[section] at (0,-1.8) {01 / 主干与决策路径};
\node[op,minimum width=30.8cm,font=\ttfamily\small] at (16,-2.85)
{[CLS] type question: instructions [SEP] [MASK] option 0 [MASK] option 1 ... [SEP] state [SEP]};
\node[note,anchor=east] at (32,-3.65) {$B$ = 批内问题数\quad $L\leq512$（此检查点配置）\quad $K$ = 填充后的选项数\quad $d=1024$};
''']

    def block(name, x, color, title, detail, shape, width=6, height=10, depth=9):
        tex = to_Conv(name, s_filer='', n_filer='', to=f'({x},-5.3,0)',
                      width=width, height=height, depth=depth, caption='')
        arch.append(tex.replace(r'fill=\ConvColor', f'fill={color}'))
        center = x + width * .1
        arch.append(fr'\node[align=center,font=\sffamily\bfseries] at ({center},-7.05) {{{title}}};'+'\n')
        arch.append(fr'\node[align=center,text=Muted,font=\sffamily\footnotesize] at ({center},-7.75) {{{detail}}};'+'\n')
        arch.append(fr'\node[align=center,font=\sffamily\small] at ({center},-8.4) {{{shape}}};'+'\n')

    block('enc', 1.1, 'Blue', r'ModernBERT-large', r'28 层双向编码器\\16 heads · FFN 2624', r'$[B,L,1024]$', width=14, height=11, depth=10)
    block('typed', 6.5, 'Gold', r'加入类型向量', r'Embedding(3, 1024)\\沿全部 token 广播相加', r'$[B,L,1024]$', width=5)
    block('head', 11.6, 'Teal', r'Transformer head', r'2 层 · 16 heads\\FFN 4096 · Pre-LN', r'$[B,L,1024]$', width=9, height=12, depth=10)
    block('gather', 17.2, 'Gold', r'Gather markers', r'提取所有 [MASK] 位置\\每个选项对应一个向量', r'$[B,K,1024]$', width=5, height=8, depth=8)
    block('scorer', 22.1, 'Lilac', r'共享选项评分头', r'LayerNorm + MLP\\全部选项共用参数', r'$z:[B,K]$', width=7, height=8, depth=7)
    arch.append(r'''
\draw[arrow] (enc-east)--(typed-west);
\draw[arrow] (typed-east)--(head-west);
\draw[arrow] (head-east)--(gather-west);
\draw[arrow] (gather-east)--(scorer-west);
\draw[arrow] (2.5,-3.43)--(2.5,-3.75);
\node[op,minimum width=3.6cm,fill=Teal!30] (prob) at (29.7,-5.3) {屏蔽填充选项\\$p=\operatorname{softmax}(z/T)$};
\draw[arrow] (scorer-east)--(prob.west);
\node[align=center,font=\sffamily\bfseries] at (29.7,-7.05) {类型化输出};
\node[align=center,text=Muted,font=\sffamily\footnotesize] at (29.7,-7.75) {Choice / Score / Noul\\由普通代码转换结果};
\node at (29.7,-8.4) {$p:[B,K]$};
\draw[Rule] (0,-9)--(32,-9);
\node[section] at (0,-9.65) {02 / 决策评分头展开};
\node[note,anchor=east] at (32,-9.65) {每个选项一个标量分数；动态选项通过输入文本表示};
\node[op,minimum width=3.5cm] (m) at (2,-11.1) {选项向量 $m_k$\\$1024$};
\node[op,minimum width=3.5cm] (ln) at (7,-11.1) {LayerNorm\\$1024$};
\node[op,minimum width=3.5cm,fill=Lilac!25] (fc1) at (12,-11.1) {Linear\\$1024\rightarrow1024$};
\node[op,minimum width=3.5cm] (gelu) at (17,-11.1) {GELU};
\node[op,minimum width=3.5cm,fill=Lilac!25] (fc2) at (22,-11.1) {Linear\\$1024\rightarrow1$};
\node[op,minimum width=5.1cm,fill=Teal!25] (z) at (29,-11.1) {每个问题收集 $K$ 个 logits\\屏蔽 padding，除以温度 $T$};
\draw[arrow] (m)--(ln); \draw[arrow] (ln)--(fc1); \draw[arrow] (fc1)--(gelu);
\draw[arrow] (gelu)--(fc2); \draw[arrow] (fc2)--(z);
\node[note,anchor=west] at (0,-12.45) {额外 2 层 Transformer：每层为 Pre-LN 自注意力 + 残差，再接 Pre-LN FFN + 残差；FFN 使用默认 ReLU，dropout = 0.1。};
\node[note,anchor=west] at (0,-13.1) {ModernBERT 主干：局部双向注意力窗口配置 128，每 3 层插入全局注意力（从第 1 层开始）；输出宽度始终为 1024。};
\draw[Rule] (0,-13.8)--(32,-13.8);
\node[section] at (0,-14.45) {03 / 辅助行动分支（act\_head）};
\node[note,anchor=east] at (32,-14.45) {独立于选项概率输出；同一次 forward 返回 act\_logits};
\node[op,minimum width=7.0cm] (cls) at (3.6,-16) {2 层 head 后的 [CLS] 向量\\$h_{:,0}\in\mathbb{R}^{1024}$};
\node[op,minimum width=7.0cm] (feat) at (3.6,-18) {从 $\operatorname{softmax}(\operatorname{detach}(z))$ 取 4 个统计量\\最大概率 / top1-top2 / 归一化熵 / $K/255$};
\node[op,minimum width=3.2cm] (cat) at (10.5,-17) {Concat\\$1024+4=1028$};
\node[op,minimum width=3.2cm,fill=Lilac!25] (act1) at (15.5,-17) {Linear\\$1028\rightarrow256$};
\node[op,minimum width=2.6cm] (actgelu) at (20,-17) {GELU};
\node[op,minimum width=3.2cm,fill=Lilac!25] (act2) at (24.2,-17) {Linear\\$256\rightarrow2$};
\node[op,minimum width=3.4cm] (actout) at (29.6,-17) {行动 logits $[B,2]$\\act / escalate};
\draw[aux] (cls.east)--(cat.west); \draw[aux] (feat.east)--(cat.west);
\draw[aux] (cat)--(act1); \draw[aux] (act1)--(actgelu); \draw[aux] (actgelu)--(act2); \draw[aux] (act2)--(actout);
\draw[Rule] (0,-19)--(32,-19);
\node[note,anchor=north west,text width=15.2cm] at (0,-19.45)
{\textbf{并行的含义}\quad 每个问题构造一条包含 state 的独立序列，再组成 batch。选项在序列内部共同编码。此实现并未将共享 state 只编码一次再供所有问题读取。};
\node[note,anchor=north west,text width=15.2cm] at (16.6,-19.45)
{\textbf{结果转换}\quad Choice 取最大概率选项；Score 为等级的概率加权和；Noul 取 true 的概率。温度按问题类型与选项数量桶选择，属于推理后处理。};
\node[anchor=west,text=Muted,font=\sffamily\scriptsize] at (0,-21.35)
{依据：laya/common.py + agent.py @ 9ac2115；convaiinnovations/laya 配置 @ c5d7873。核对日期：2026-11-02。};
\node[anchor=west,text=Muted,font=\sffamily\scriptsize] at (0,-21.85)
{绘制：PlotNeuralNet（3D Box + Python 接口）。蓝=编码器；绿=额外 Transformer / 概率；紫=MLP；金=类型信息 / 位置提取。方块比例为示意。};
''')
    arch.append(to_end())
    out = Path(__file__).resolve().parent / 'laya_architecture.tex'
    with contextlib.redirect_stdout(io.StringIO()):
        to_generate(arch, str(out))
    # PlotNeuralNet's writer uses the Windows default encoding. Rewrite as UTF-8
    # so XeLaTeX reads Chinese labels consistently on every machine.
    out.write_text(''.join(arch), encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
