---
name: engineer-upholstery-patterns
description: "Build cloth covers from shared furniture part surfaces and drawing-defined boundaries; inspect real UV correspondence and distortion, keeping visual cloth separate from production patterns."
metadata:
  version: "2.2.0-imagen-input"
---

# 家具布料、面套与展开

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). A dated live evaluation of the image model used for input views is pending.

接收稳定 part IDs、模型、材料分区与参考约束。读取 [布料用途与展开](references/cloth-contract.md)。共享 [项目协议](../manage-furniture-dossier/references/project-contract.md)。视觉或 UV 任务无需先取得旧 Gate S；生产纸样另行满足专业输入。

## 固定的 imagen 输入与展示要求

展示包区分组装状态、真实部件的布料拆分图和实际 UV 展开。拆分图通过移动现有 cover 对象生成，保留原文件；UV 岛不是可裁剪纸样。布料随 imagen 输入图确定的母表面和接缝定义更新，不能只修展示图片。

## 先选择用途

| 用途 | 实际工作 | 可以声称 |
|---|---|---|
| VISUAL_CLOTH | 贴合面套、厚度、接缝、褶皱，或本地布料模拟与碰撞检查 | 视觉布料模型；模拟材料/参数若为假设要注明 |
| TEXTURE_UV_ONLY | 真实 cover surface 标缝、Blender 展开、3D↔2D 对应和几何失真 | UV 诊断，不是可裁剪纸样 |
| PRODUCTION_PATTERN | 具备批准表面、缝合图、材料测试数据及实际纸样求解器后求解/验证 | 仅在实际工程/纸样审核后描述生产可用性 |

## 输入图与母表面

按图建模交接时读取 construction 的稳定 part IDs、表面截面和图中的 seam IDs。靠垫厚度、座背交界和布料分界在建模前定义；不得用加厚软包掩盖扶手高度或壳体轮廓错误。布料新增轮廓时将其写回新版输入定义，保留原始参考。只改 UV 不要求重做三视图。

## 操作

1. 布料必须对应模型实际表面。将面套与泡棉体区分；先检查选择的是可见外皮还是整个闭合垫体。
2. 记录面片边界、seam IDs、底面/侧围是否包含。只展开正面时明确范围；不能把两个面片叫完整面套。
3. 对既有 UV 做检查用 `diagnose_uv.py`；用户要求真正重新展开时加 `--unwrap --out-blend ...`，它输出实际 UV 结果。不要用几何网格上没有的示意岛。
4. 检查缺 UV、零面积面、重叠、翻转、边长及面积失真；工具没计算的项目保留 `NOT_CHECKED`。几何失真不是材料应变。
5. 多个 UV 岛若独立归一化，不能比较它们的毫米尺寸。生产纸样禁止从归一化 UV 直接读取裁剪长度、添加任意缝份后假装可生产。
6. 布料几何更改后，形状和接触检查回到 [建模](../develop-furniture-geometry/SKILL.md)。只改 UV 则重做 UV 检查并更新版本证据。

```bash
blender --background model.blend --python scripts/diagnose_uv.py -- --objects 'SeatCover' 'BackCover' --spec spec.json --out uv-report.json
blender --background model.blend --python scripts/diagnose_uv.py -- --objects 'SeatCover' --spec spec.json --unwrap --out-blend unwrapped.blend --out uv-report.json
```

需要截图时从输出模型的真实 UV Editor 或生成带实际三角索引和 UV 坐标的图。报告附源模型、对象、面片及快照哈希。
