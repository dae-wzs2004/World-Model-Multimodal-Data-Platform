# 核心引擎

| 引擎 | 职责 |
| --- | --- |
| [generation](generation/README.md) | 多模态场景与数据生成 |
| [augmentation](augmentation/README.md) | 风格泛化与数据增强 |
| [runtime](runtime/README.md) | 模型运行、并行执行与硬件适配 |

共享协议放在 `contracts/`，通用流水线放在 `pipelines/`。算法专属依赖留在对应引擎中。不同环境可构建独立镜像，经统一任务和结果协议对接。
