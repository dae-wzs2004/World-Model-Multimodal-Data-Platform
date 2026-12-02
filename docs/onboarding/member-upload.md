# 成员上传已有代码与权重

每位成员只需整理自己负责的成果。首先在模块登记表填写负责模块、GitHub 用户名与接入状态，再分批上传。

## 1. 取得权限与创建分支

管理员邀请后，先接受邀请。选择 SSH 或 HTTPS 克隆；HTTPS 需要 GitHub 支持的凭据认证方式。

```bash
git clone https://github.com/dae-wzs2004/world-model-data-platform.git
cd world-model-data-platform
git switch -c feat/generation/import-existing-engine
```

将示例中的 `generation` 和分支主题改为自己的模块。通过网页上传时也先创建成员分支，再选择目标目录上传文件。

## 2. 选择目录

| 成果 | 提交位置 |
| --- | --- |
| Web、场景编辑与预览 | `apps/console/` |
| 业务接口、权限和数据集管理 | `backend/` |
| 世界模型视频、点云生成 | `engines/generation/` |
| 天气、昼夜与风格泛化 | `engines/augmentation/` |
| 推理优化与硬件适配 | `engines/runtime/` |
| 调度与生产流程 | `scheduler/`、`pipelines/` |
| 数据清洗、转换和导出 | `datasets/` |
| 训练微调与质量评估 | `training/`、`evaluation/` |
| 模型说明、权重清单 | `models/manifests/`、`models/cards/` |

## 3. 导入代码

先保留服务器中已有的可运行目录作为基线，再复制需要纳入项目的代码。排除虚拟环境、缓存、权重、原始数据、日志和嵌套 Git 元数据。

在模块目录创建 `HANDOVER.md`，按 `docs/templates/module-handover.md` 填写。至少提供依赖文件、启动命令、输入输出和已知限制；暂未补齐的项目明确标注。

不同模型可使用不同依赖环境，不要求全项目共用一份 requirements 文件。第三方代码保留许可证和来源，修改点在接入说明中记录。

## 4. 登记核心权重

复制 `models/manifests/example.model.json` 为唯一模型版本文件，将 `status` 保持为 `draft`，逐项填写来源、配置、权重文件、哈希和受控存储引用。参考 `docs/models/model-assets.md`。

权重上传到团队确定的受控存储后，再更新引用并做哈希校验。存储还未确定时可以先提交清单与待办；不要把本机存在误写成团队已可获取。不要把长期令牌或临时签名下载 URL 写入仓库。

## 5. 检查并提交 PR

```bash
python3 tools/check_repository.py
git add engines/generation docs/project/module-registry.csv
git diff --cached --stat
git status
git commit -m "feat(generation): import existing engine and handover notes"
git push -u origin feat/generation/import-existing-engine
```

以上路径按实际模块替换；模型清单和模型卡片按需显式暂存。然后在 GitHub 创建目标为 `main` 的 PR，附上实际运行命令、结果、环境和未完成项。

## 网页上传

在仓库分支菜单创建成员分支，进入目标目录，选择 Add file → Upload files。目录 README 用来说明模块职责；提交时更新对应文档。大体积权重使用既定资产存储或已确认的 Git LFS 流程。

## 接入状态

`awaiting_import` 待接入；`importing` 导入中；`reproducible` 已独立复现；`integrated` 已完成上下游联调；`verified` 已通过约定验证。将验证命令和证据写入 `module.json` 的 `verification`，不要只修改状态。
