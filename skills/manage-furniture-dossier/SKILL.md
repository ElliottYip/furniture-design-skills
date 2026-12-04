---
name: manage-furniture-dossier
description: "Track dependencies from furniture reference images and input drawings through construction parameters, Blender models and evidence; detect stale files across five linked skills."
metadata:
  version: "2.2.0-imagen-input"
---

# 家具项目版本与证据

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). A dated live evaluation of the image model used for input views is pending.

本包共享版本 `2.2.0-imagen-input`。读 [项目协议](references/project-contract.md)。一个项目只使用一个 `project.json`；此工具不编排旧 M0–M6 阶段、不提交外部三维任务、不模拟人工工程批准。

## 固定的 imagen 输入与展示要求

记录原始参考→imagen 输入图及提示词→协调后的坐标/截面→模型→真实截图。分享包中的相对链接必须离线可用；展示输入三视图与模型输出三视图时分别标注。保留已知偏差，不以漂亮包装把失败测试写成精准复刻通过。

## 输入三视图的来源链

按图重建记录：原图/设计依据 → 输入坐标 JSON → 建模前线稿 SVG 与 construction JSON → 构造脚本/模型 → 截图和报告。定义见 [输入三视图协议](../ideate-upholstered-furniture/references/input-views.md)。用现有 artifact depends 保存依赖，不另建审批状态机。建模前记录线稿审阅范围及推定部位；输入图自洽不等于原图复刻通过。

## 最少记录

- 项目身份、用户目标和版本。
- 固定参考、规格与规格变更理由。
- 原始参考、参数、Blender 源、三角化快照、渲染、报告的路径和哈希。
- 报告实际输入与来源，未做的检查、假设、问题和下一个动作。

## 使用

```bash
python3 scripts/project.py init --project-dir PROJECT --id chair-01
python3 scripts/project.py lock --project-dir PROJECT --spec PROJECT/spec.json --reason 'Initial agreed reference and design assumptions'
python3 scripts/project.py record --project-dir PROJECT --id model-r01 --path PROJECT/model-r01.blend --kind model
python3 scripts/project.py record --project-dir PROJECT --id audit-r01 --path PROJECT/audit-r01.json --kind report --depends model-r01
python3 scripts/project.py validate --project-dir PROJECT
```

路径为实际路径；记录相对项目目录保存。规格变化调用 `lock` 新建锁定历史，必须说明变化理由；工具不会修改旧规格。修改模型存新文件、新 artifact ID。重复同一 ID 仅字节相同时可复用；不覆盖已登记版本。

验证在接收旧项目、准备使用报告、交付前运行。输入没变时复用有效结果。修改后仅重做受影响工作；不把整个项目丢弃。报告必须声明文件输入哈希，验证同时核对直接依赖和递归依赖。

工具返回有效哈希不等于几何质量合格；还需查看报告的 `status`、失败项和覆盖范围。收到旧云流程 dossier 时保留原件，显式新建 native 项目并引用旧模型/资料，不把旧审批转换成新 PASS。
