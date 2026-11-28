# Denoising Diffusion Probabilistic Models

# First Time

## 1.Title & Authors
题名可译为《去噪扩散概率模型》。论文发表于 NeurIPS 2020，作者依原文顺序为 Jonathan Ho、Ajay Jain 和 Pieter Abbeel。
核心主张是用加噪样本训练噪声预测网络，再用其预测构造反向扩散的逐步更新，从高斯噪声生成图像。

## 2.Abstract
- <font color="#ff0000">问题：</font> 如何用扩散概率模型生成高质量图像？
- <font color="#ff0000">动机：</font> 扩散模型的变分训练与去噪分数匹配及 Langevin 动力学存在联系，可据此设计训练目标。
- <font color="#ff0000">方法：</font> 调整变分目标中不同噪声级别的权重，训练网络预测加入样本的高斯噪声，再逐步反向采样。
- <font color="#ff0000">结果：</font> 在无条件 CIFAR-10 生成上，摘要报告 Inception Score 为 9.46，FID 为 3.17。作者也将逐步生成解释为渐进式有损解压。

## 3.Conclusion
结论回顾了扩散模型生成的高质量图像样本，以及变分推断、去噪分数匹配和 Langevin 动力学之间的联系。逐步生成也可理解为渐进式有损解压，从这一视角推广了自回归解码。作者提出的后续方向包括在其他模态探索扩散模型，以及将它作为其他生成模型或机器学习系统的组件。

# Second Time

## 1.Notation & Parameters
符号来自原文 §2、§3 及两项算法。

| 符号或参数 | 含义与作用 | 关键设定 |
|---|---|---|
| $\mathbf{x}_0$ | 干净数据样本 | 训练时从 $q(\mathbf{x}_0)$ 抽取，采样时由反向过程生成 |
| $\mathbf{x}_t$ | 第 $t$ 步的状态 | 训练时可直接从 $q(\mathbf{x}_t \mid \mathbf{x}_0)$ 采样 |
| $T$ | 扩散总步数 | 反向采样从 $\mathbf{x}_T$ 开始 |
| $\beta_t$ | 第 $t$ 步的前向噪声方差 | 控制该步加入的高斯噪声 |
| $\alpha_t$ | 单步保留系数 | $\alpha_t=1-\beta_t$ |
| $\bar{\alpha}_t$ | 累积保留系数 | $\bar{\alpha}_t=\prod_{s=1}^{t}\alpha_s$ |
| $\boldsymbol{\epsilon}$ | 构造训练样本所用的高斯噪声 | 服从 $\mathcal{N}(\mathbf{0},\mathbf{I})$，与 $\mathbf{x}_0$ 同形 |
| $\boldsymbol{\epsilon}_\theta$ | 带参数 $\theta$ 的噪声预测网络 | 输入 $\mathbf{x}_t$ 和 $t$，输出与 $\boldsymbol{\epsilon}$ 同形 |
| $\sigma_t$ | 反向更新中噪声的尺度 | $\sigma_t^2$ 为第 $t$ 步反向高斯转移的方差系数 |
| $\mathbf{z}$ | 反向采样所用的噪声 | $t>1$ 时重新抽取，$t=1$ 时取 $\mathbf{0}$ |

## <font color="#ff0000">2.Diffusion Process and Training Objective</font>
前向过程逐步衰减信号并加入高斯噪声。§2 的公式 (4) 给出任意一步的边缘条件分布，因此给定 $\mathbf{x}_0$ 可直接采样 $\mathbf{x}_t$。
$$
q(\mathbf{x}_t\mid\mathbf{x}_0)=\mathcal{N}\left(\mathbf{x}_t;\sqrt{\bar{\alpha}_t}\mathbf{x}_0,(1-\bar{\alpha}_t)\mathbf{I}\right)
$$
§3.4 的简化目标（公式 (14)）在均匀采样的时间步上比较真实噪声与网络输出。
$$
L_{\text{simple}}(\theta)=\mathbb{E}_{t,\mathbf{x}_0,\boldsymbol{\epsilon}}\left[\left\|\boldsymbol{\epsilon}-\boldsymbol{\epsilon}_\theta\left(\sqrt{\bar{\alpha}_t}\mathbf{x}_0+\sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon},t\right)\right\|^2\right]
$$
训练用已知噪声监督网络。生成时，§3.2 的反向均值使用网络在当前状态上的预测，再按对应步的方差加入采样噪声，使状态逐步从 $\mathbf{x}_T$ 走向 $\mathbf{x}_0$。
算法对应：[Algorithm1 精读](#algorithm1)、[Algorithm2 精读](#algorithm2)。

## 3.Algorithms
<a id="algorithm1"></a>
#### <font color="#ff0000">Algorithm1:</font>
原文题名 Training，见 §3。算法用数据分布、前向噪声日程和噪声预测网络训练参数 $\theta$，供反向采样使用。
1. 从数据分布采样 $\mathbf{x}_0\sim q(\mathbf{x}_0)$，取得本次梯度步所用的干净样本。
2. 均匀采样 $t\sim\operatorname{Uniform}(\{1,\dots,T\})$。这个时间步决定保留多少信号，也作为网络输入。
3. 采样 $\boldsymbol{\epsilon}\sim\mathcal{N}(\mathbf{0},\mathbf{I})$。用公式 (4) 构造 $\sqrt{\bar{\alpha}_t}\mathbf{x}_0+\sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon}$，同时将抽到的噪声作为监督目标。
4. 对下式给出的梯度执行一步下降。网络读取加噪状态和时间步，参数更新使预测噪声逼近实际加入的噪声。
$$
\nabla_\theta\left\|\boldsymbol{\epsilon}-\boldsymbol{\epsilon}_\theta\left(\sqrt{\bar{\alpha}_t}\mathbf{x}_0+\sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon},t\right)\right\|^2
$$
5. 重复采样与更新直至收敛。算法框将收敛作为停止条件，训练所得的 $\boldsymbol{\epsilon}_\theta$ 用于 Sampling。
<a id="algorithm2"></a>
#### Algorithm2:
原文题名 Sampling，见 §3。算法读取训练好的 $\boldsymbol{\epsilon}_\theta$、噪声日程及各步的 $\sigma_t$，输出生成样本。
1. 从 $\mathbf{x}_T\sim\mathcal{N}(\mathbf{0},\mathbf{I})$ 初始化反向链。
2. 按 $t=T,\dots,1$ 逆序循环。若 $t>1$，重新采样 $\mathbf{z}\sim\mathcal{N}(\mathbf{0},\mathbf{I})$。若 $t=1$，令 $\mathbf{z}=\mathbf{0}$，末步保留反向均值。
3. 用当前的 $\mathbf{x}_t$ 和 $t$ 预测噪声，计算反向均值并加上该步的随机项。所得 $\mathbf{x}_{t-1}$ 是下一轮的输入。
$$
\mathbf{x}_{t-1}=\frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t-\frac{1-\alpha_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t,t)\right)+\sigma_t\mathbf{z}
$$
4. 执行完 $t=1$ 的更新后返回 $\mathbf{x}_0$。每步依赖上一步得到的状态，因此每个样本需串行完成 $T$ 次噪声预测。
# Overall Review

- <font color="#ff0000">主要贡献：</font> 将反向高斯转移的均值写成噪声预测的函数，并给出简化目标及配套的训练与采样算法。（§3）
- <font color="#ff0000">技术优点：</font> 训练可在随机时间步直接构造状态，每次梯度更新可使用噪声监督。论文报告的无条件 CIFAR-10 指标支持该设置下的生成效果。（公式 (4)、§4.1）
- <font color="#ff0000">潜在不足：</font> Algorithm 2 的状态依赖使采样需要逐步执行网络。CIFAR-10 的质量指标对应论文的评测设置，减少采样步数后的质量与延迟需单独测量。
- <font color="#ff0000">相关工作定位：</font> 继承扩散概率模型的正反向过程，并通过噪声预测参数化联系去噪分数匹配。（§2、§3.2）
- <font color="#ff0000">启发与延伸：</font> 可对比不同采样步数下的延迟与 FID，检验减少网络调用时的质量变化。
- <font color="#ff0000">适合谁读：</font> 熟悉高斯分布和梯度下降，希望理解扩散模型训练与生成如何衔接的读者。
