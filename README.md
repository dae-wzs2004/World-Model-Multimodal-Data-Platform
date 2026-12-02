# 多模态世界模型数据生成平台

**World Model Data Platform**

面向驾驶场景的多模态合成数据协作工程，覆盖场景编辑、数据生成、泛化增强、数据集管理、质量评估与私有化部署。

> 当前版本：工程主干已建立，业务代码与模型由各模块成员逐步接入。目录和接口示例代表集成约定，不表示算法能力、性能指标或完整系统已经实现。

## 成员从这里开始

1. 阅读 [成员上传指南](docs/onboarding/member-upload.md)，按职责选择模块。
2. 在自己的分支提交已有代码、依赖、运行命令和小规模样例。
3. 使用 [模块接入模板](docs/templates/module-handover.md) 记录服务器成果。
4. 权重按 [模型资产规范](docs/models/model-assets.md) 登记，提交前运行仓库检查。
5. 创建 Pull Request，说明已验证能力、复现方式和待解决问题。

无需先汇总全系统。每位成员只登记自己负责的代码、模型和运行方式。

## 工程导航

| 路径 | 职责 |
| --- | --- |
| [apps/console](apps/console/README.md) | 门户、场景编辑、任务与数据可视化 |
| [backend](backend/README.md) | 业务 API、权限、场景、任务与数据集管理 |
| [scheduler](scheduler/README.md) | 异步编排、资源调度、重试和状态管理 |
| [engines](engines/README.md) | 生成、泛化增强、推理运行时与硬件适配 |
| [pipelines](pipelines/README.md) | 数据接入至评估、入库、导出的流程定义 |
| [contracts](contracts/README.md) | 场景、任务、结果和模型元数据协议 |
| [datasets](datasets/README.md) | 接入、预处理、索引与下游格式转换代码 |
| [models](models/README.md) | 模型登记、权重清单和完整性校验 |
| [training](training/README.md) | 训练与微调代码、配置及复现记录 |
| [evaluation](evaluation/README.md) | 生成质量、几何一致性和下游效果评估 |
| [deploy](deploy/README.md) | 独立镜像、单机/集群部署与离线交付 |
| [tests](tests/README.md) | 集成、端到端、性能及验收测试接入 |
| [docs](docs/README.md) | 架构、协作、接口、运维与验收资料 |

## 架构

```mermaid
flowchart TD
    A[门户与场景编辑] --> B[业务 API 与权限]
    B --> C[任务编排与资源调度]
    C --> D[多模态生成]
    C --> E[泛化增强]
    D --> F[推理运行时与硬件适配]
    E --> F
    F --> G[质量评估与入库]
    G --> H[检索与导出]
    H --> A
    C --> I[任务状态与日志]
    I --> A
```

一个仓库统一管理交付版本，各引擎分别锁定依赖、构建镜像和部署。业务接口提交长任务后返回任务编号，GPU 执行由调度器管理。视频、点云和权重通过资产引用传递。

## 当前状态

| 项目 | 状态 |
| --- | --- |
| 工程布局、接入规范、登记模板 | 已建立 |
| 仓库结构及资产清单检查工具 | 可运行 |
| 现有服务器代码与环境 | 待成员接入 |
| 核心模型权重及评估结果 | 待负责人登记 |
| 业务界面、API、调度和完整流程 | 待接入与联调 |
| 性能与验收指标 | 待定义测量口径并验证 |

## 本地检查

使用 Python 3.11 或更新版本，无需安装第三方依赖：

```bash
python3 tools/check_repository.py
python3 tools/verify_model_files.py --help
```

当前没有虚构的系统启动命令。各模块完成接入后，在模块 README 提供真实的安装、启动和验证命令。

## 协作与发布

- `main` 保存集成基线；成员使用 `feat/<module>/<topic>` 等分支提交 PR。
- [模块登记表](docs/project/module-registry.csv) 分别登记负责人、接入状态与证据。
- [需求追踪表](docs/acceptance/requirements.csv) 关联需求、实现、测试和结果。
- [发布规范](docs/releases/release-process.md) 绑定代码、模型、配置、镜像及报告版本。
- 权限邀请、CODEOWNERS、分支保护需要仓库维护者按实际成员配置，当前不宣称已经启用。

## 资产与访问

本项目按私有协作设计。普通 Git 保存源码、配置、清单和小型样例；大体积模型与数据使用受控资产存储，或在确认额度后显式配置 Git LFS。访问凭据由运行环境注入。

未指定项目开源许可证。项目代码权属与分发范围由项目负责人确定；第三方组件与模型保留其来源和授权说明。
