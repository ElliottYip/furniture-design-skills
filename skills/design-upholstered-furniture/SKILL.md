---
name: design-upholstered-furniture
description: "Coordinate reference-based furniture design through input orthographic drawings, drawing-driven Blender geometry and upholstery delivery across five linked skills. No external 3D model services."
metadata:
  version: "2.2.0-imagen-input"
---

# 家具设计与 Blender 直接建模总控

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). A dated live evaluation of the image model used for input views is pending.

本包版本 `2.2.0-imagen-input`。五个 skill 共用 [项目协议](../manage-furniture-dossier/references/project-contract.md)。首次需要制作或继续文件时读取该协议；纯讨论无需建档。旧 M0–M6 云任务和审批状态机不适用于本包，不调用外部三维生成、拆件或重拓扑模型。

## 固定的 imagen 输入与展示要求

按图建模的输入三视图固定先用宿主 imagegen，读取 imagegen skill，保留同款原图。随后统一生成视图的比例并提取可执行坐标；代码线稿只用于标注/坐标预览，不能取代 imagen 输入图。只有修改既有材质/UV 等不涉及形状的任务可复用有效输入；用户明确指定真实工程三视图或其他方法时遵从用户。imagegen 不可用时说明阻塞，不悄悄换成代码示意图。

## 路由

| 用户目标 | 加载的专业 skill | 结束条件 |
|---|---|---|
| 概念图 / 准备参考 | [设计与参考](../ideate-upholstered-furniture/SKILL.md) | 所需图像及来源、同款一致性、关键形状约束 |
| 按图建模 / 修改比例 | [直接建模](../develop-furniture-geometry/SKILL.md) | 关键形状检查、尺寸、真实几何及对应截图 |
| 布料遮盖 / 展开 | [布料](../engineer-upholstery-patterns/SKILL.md) | 视觉布料或 UV 诊断；生产纸样按其独立条件交接 |
| 恢复 / 交付 / 版本核对 | [档案](../manage-furniture-dossier/SKILL.md) | 当前文件与检查证据哈希相符 |

这是同一任务内的能力分工，不要求创建新任务、委派 Agent 或逐步让用户点确认。已获授权的可撤销制作和修正继续执行。仅对会改变款式的矛盾、不可推断的关键数据或用户明确要求的决策提问；可独立完成的部分继续做。

## 三步工作方式

对按图重建默认采用输入三视图；纯概念图、已有模型的材质/UV 修改不强制重新制图。

1. **建模依据**：参考模块先完成同尺度正/侧/俯视输入线稿、关键截面、尺寸来源和结构特征表，按 [输入三视图协议](../ideate-upholstered-furniture/references/input-views.md) 转成有同名点的坐标输入。先解决视图冲突、直曲性质和关键高度；原图与输入线稿由 Agent 对照审阅并记录依据，不新增逐阶段用户审批。
2. **从图构造**：几何模块读取上一步的端点、轮廓、截面生成主体。直杆用直杆构造，曲面读截面网格；禁止绕过输入图另写一套凭印象的主体参数。先保存白模与构造来源，再在同一主体上细化。
3. **完成交付**：材料与布料沿用稳定部件、表面和缝线，输出实际模型、三角网格和所需展开截图。保留必要的最终检查，失败如实说明；三步是减少返工的流程目标，不保证任意单图三次内精准复原。

检查不是主要造型手段。首次形状不符时先查原图→输入图→构造的哪一段丢失信息，不堆叠评分项或靠反复调参取代前置定义。用户只要截图时内部仍保存真实模型和输入来源。

## 完成标准

- “参考图一致”需要逐部件的形状约束和同视角对比证据；只有单图或推断背面时说明范围。
- 每个 PASS 必须绑定现有模型、参考与规格文件。缺少某项检查标 `NOT_CHECKED` / `INCOMPLETE`，不能把脚本执行成功当作全部通过。
- 连续三轮比例修改没有改善：保存最佳候选，说明哪个轮廓、视图或参数发生冲突；不无限重试或自动放宽阈值。可询问决定性缺口，保留其余成果。
- 软件单位与实际长度、形状还原与工程可靠性分别陈述。几何检查不证明承重或可生产。
- 交付用简洁中文：结果、关键偏差/限制、用户要看的证据。不要输出固定的大段阶段回执。
