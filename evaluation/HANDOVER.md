# 模块接入记录

## 基本信息

| 项目 | 填写内容 |
| --- | --- |
| 模块及负责人 | evaluation，GitHub 用户 Ashter-coder |
| 来源仓库/服务器目录 | 指标汇总来自飞书文档 `JmGawXYoGihDuykHGxMcPvkpngg`。原始测量在服务器 `data_temp/fid_real21`、`data_temp/fid_real21_rife` 和各任务的 `metrics_fvd16_ds21`、`metrics_fvd16_ds21_skip1`。计算脚本在 `cosmos3.local/scripts`，本次未入库。 |
| 来源版本或提交 | 去畸变后微调 EMA 900 步；等权插帧 EMA 1200 步；弱监督 fast_d recovery EMA 800 步。三组步数不同。 |
| 已完成能力 | china_val 64 条、六视角的视频 FID 与 FVD 实测已汇总到 `reports/china_val_61f30_baselines.json`。 |
| 未实现或受限能力 | 点云几何一致性、时序一致性以外的下游任务评估、达标阈值和模块内可安装入口尚未提供。评估脚本仍留在服务器。 |
| 第三方组件与授权 | FID 使用 torchmetrics `FrechetInceptionDistance`（Inception，2048 维）。FVD 使用 cdfvd 的 I3D，权重文件 `i3d_pretrained_400.pt`。两者保留各自上游许可。 |

## 运行环境

测量在 CPU 上完成。FID 为 Inception-2048，`normalize=True`。FVD 为 I3D。本记录不包含显卡型号、驱动或完整依赖锁文件；这些随评估脚本入库时再补。

## 安装与启动

当前目录没有可直接安装的评估入口。服务器上的对应命令是：

- FID：`cosmos3.local/scripts/compute_fid_real21.py`
- T2V FVD：`cosmos3.local/scripts/watch_china61_fvd16_ds21.py`
- I2V FVD：`cosmos3.local/scripts/compute_fvd16_ds21_skip1.py`

工作目录和输入路径由这些脚本的任务配置决定。不要把访问令牌写入仓库。

## 输入与输出

输入是 china_val 64 条六视角视频，61 帧、30 fps、720p。输出是六视角均值，越低越好。T2V 与 I2V 分开记录。样例视频和特征缓存留在服务器，不纳入 Git。

## 模型与数据依赖

本记录比较三个已有权重的生成结果，不新登记权重文件。

- 去畸变后微调 900 步：EMA `iter_000000900`，FID 真值为 `rgb_10fps_720p` 的 21 张实拍。
- 等权插帧微调 1200 步：equal-weight EMA step 1200，FID 真值为 `rgb_30fps_rife_pre720p` 的同索引帧。
- 弱监督微调 800 步：fast_d recovery EMA iter 800，FID 真值与等权 1200 步相同。

预测帧索引都是 `0,3,…,60`。权重本体、tokenizer、VAE 和配置未随本次提交。

## 复现与验证

数据集 china_val，样本数 64，六视角取均值。FID 协方差使用 N−1（ddof=1）。FVD 使用 ddof=0。

FID：生成帧 `0,3,…,60`。720p900 对照 `rgb_10fps_720p` 全部 21 帧；eqw1200 与 recovery800 对照 `rgb_30fps_rife_pre720p` 的同索引。

T2V FVD16_ds21：预测 `0,3,…,45`，对照 10 fps 前 16 帧。

I2V FVD16_ds21_skip1：去掉条件首帧，预测 `3,6,…,48`，对照 10 fps 第 2–17 帧。T2V 与 I2V 的 FVD 只在各自任务内比较。

n=64 六视角均值：

| 基线 | T2V FID | I2V FID | T2V FVD | I2V FVD |
| --- | ---: | ---: | ---: | ---: |
| 去畸变后微调 900 步 | 57.71 | 19.36 | 686.35 | 240.78 |
| 等权插帧微调 1200 步 | 65.89 | 16.51 | 683.93 | 313.18 |
| 弱监督微调 800 步 | 66.54 | 17.19 | 799.26 | 299.32 |

这些是实测值。达标目标值尚未定义，不能据此声称通过验收。

## 集成状态与待办

状态为 `importing`。结果可以独立阅读，评估程序尚未接入仓库，也未与任务调度或数据出口联调。下一步是把计算脚本、依赖锁和启动方式放进 `evaluation/`，并在约定达标阈值后再考虑把状态改为 `reproducible` 或 `verified`。
