# 模型与权重资产规范

## 代码与资产的关系

仓库保存模型说明、配置、版本清单和校验工具。基础模型、微调权重及必要的 tokenizer、VAE、编码器等组件都应登记，防止单独上传一个文件后无法复现。

默认将大权重放在团队批准的私有模型存储、对象存储或交付存储中。存储方案待维护者确定；清单中的 URI 仅是引用，不代表本仓库已完成上传或分配访问权限。

## 清单填写

复制 `models/manifests/example.model.json`，一个不可变模型版本对应一份清单。填写来源、授权、代码版本、配置、运行环境、所有文件大小与 SHA-256、受控存储 URI、评估报告和能力限制。切勿保存访问令牌、用户名密码或临时签名 URL。

`draft` 表示尚未完整登记；所有文件可由授权成员获取并校验后才标记 `available`；通过约定评估后标记 `verified`。示例的空文件列表仅用于填写，不表示模型可用。

## 本地文件校验

单文件可使用 `sha256sum`（Linux）。完整清单使用：

```bash
python3 tools/verify_model_files.py models/manifests/your-model.json --root /srv/world-model/models
```

`path` 是相对 `--root` 的文件路径。工具验证存在性、大小和哈希，不访问网络，也不反序列化模型。下载方式由存储方确定并记录在模型卡片中。

## Git LFS 可选路线

如团队决定使用 Git LFS，先确认账户额度、单文件限制和访问方式，再按明确路径配置。例如：

```bash
git lfs install
git lfs track 'models/lfs/approved-model/*.safetensors'
git add .gitattributes
git add -f models/lfs/approved-model/model.safetensors
git lfs status
```

示例不是现有模型。`git add -f` 仅用于已经确认受 LFS 管理且有权上传的特定文件。提交前确认 `git show :models/lfs/approved-model/model.safetensors` 显示 LFS 指针，不能是权重二进制。普通成员仅做代码工作时，可使用 `GIT_LFS_SKIP_SMUDGE=1 git clone ...` 跳过权重下载。

官方限制以 [GitHub LFS 文档](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) 为准。仓库检查允许有效的 LFS 指针，但不代替资产授权、存储额度和实际上传验证。
