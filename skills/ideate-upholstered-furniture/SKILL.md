---
name: ideate-upholstered-furniture
description: "Prepare furniture concepts and pre-model front, side and top input drawings with shared coordinates, sections and source-backed design assumptions for Blender construction."
metadata:
  version: "2.2.0-imagen-input"
---

# 家具设计与参考约束

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). A dated live evaluation of the image model used for input views is pending.

先区分新设计与按图复刻。新设计可使用宿主 `image_gen`，遵循 imagegen 技能；已有图以保留款式为先。无需外部三维生成服务。

## 固定的 imagen 输入与展示要求

按图重建先调用宿主 imagegen，以原图生成同款正/侧/俯视线稿；这是本套件固定工作方式。读 imagegen skill，保存生成文件、提示词和原图引用，再对照原图解决直曲、尺度、视图冲突，最后描摹轮廓和截面坐标。禁止以代码投影图代替这一输入；代码可用于后续标注和坐标验证。用户提供的真实工程图优先，或用户明确指定其他方法时按其指示。不得把生成图冒称测量图。

## 先建立建模输入

按图建模时先读 [输入三视图协议](references/input-views.md)。交接必须包含可执行的输入坐标与输入线稿，不以模型自渲染图代替。

## 先建立可验证的参考

读取 [参考与比例协议](references/reference-contract.md)。必要时使用 [共享项目协议](../manage-furniture-dossier/references/project-contract.md) 建档。

1. 按部件区分木壳、靠垫、坐垫、布料、皮带、框架和五金，标出可见边界、材料分界、接触点及未知结构。不要凭颜色将同一几何误拆或把不同部件误合。
2. 用户明确特征（如“靠背上窄下宽”）写成该产品的硬约束；不要将某一把椅子的特征写成所有家具的默认规则。
3. 对正面/侧面/背面/透视图核对部件数量、相对比例、轮廓转折、开口、接缝和朝向。按图构造采用正、侧、俯视；其他视图按遮挡需要补。纯概念任务不强制此交接。
4. 真实图像、生成补图、模型自渲染三种来源分开。生成补图只能补充设计假设；模型自渲染不能充当证明还原准确的独立参考。Imagegen 的“正交视图”提示不能保证真实正投影。
5. 先在原图坐标标注部件轮廓、多处关键点以及遮挡区域，保存为规格 JSON；展示标注确认 Agent 没有认错边界。硬数值来自测量/用户，图片推断要有不确定性。
6. 视图冲突先定位冲突来源。不要平均几张不同款图，不通过改模型迎合互相矛盾的参考，不通过重新生成参考图迁就失败模型。

## 交接

输出原始参考及哈希、`input-views-r01.json`、预先审阅的输入线稿、`construction.json`、`spec.json` 与标注预览。主体形状以 construction 为唯一输入；params 只保留有来源的截面细分/厚度/材质等设置。所有尺寸说明 `measured` / `user_target` / `design_assumed`。具体字段见参考协议与几何规格。先用 `project.py lock` 固定规格；后续变化用有理由的新版本，不覆盖阈值。

交给 [建模](../develop-furniture-geometry/SKILL.md)。自动可撤销选择无需固定审批；不可辨别的款式矛盾只问决定性问题。
