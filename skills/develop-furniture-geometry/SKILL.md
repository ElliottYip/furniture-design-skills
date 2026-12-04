---
name: develop-furniture-geometry
description: "Construct furniture in Blender from input-view endpoints and section grids, with traceable editable geometry, reference comparison and actual mesh screenshots. Use for reference reconstruction and shape revisions."
metadata:
  version: "2.2.0-imagen-input"
---

# Blender 家具直接建模

**Workflow snapshot** 2026-10-10 UTC+8 (`62a261d`). A dated live evaluation of the image model used for input views is pending.

读取 [建模与验收协议](references/modeling-contract.md) 和需要的 [规格字段](references/spec-schema.md)。与其他四个 skill 共用 [项目协议](../manage-furniture-dossier/references/project-contract.md)。禁止加载旧腾讯/混元流程作为默认依赖。

## 固定的 imagen 输入与展示要求

按图重建交接须包含 imagen 输入三视图文件、来源提示词、轮廓采样及视图协调说明，几何实际消费这些坐标。代码投影图仅为辅助预览。展示四边形时显示实际源网格边并统计四边/三角/N-gon；不得将三角化截图称为四边形。尺寸以模型实测厘米展示，标明设计假设；展示包附真实 .blend。

## 从输入图构造

先读 [输入三视图协议](../ideate-upholstered-furniture/references/input-views.md)。按图重建先完成输入图；已有模型的局部材质/UV 修改无需重建。

1. 接收原始参考、`input-views-rNN.json`、建模前审阅的三视图 SVG、`construction.json` 和固定 spec。用 `input_views.py` 统一同名点；同一坐标冲突先回到输入图解决。不从旧模型反投影后冒称已按原图定义。
2. 用 `build_from_views.py` 或具有同等来源记录的本款构造器读取实际输入。直杆只能由两端点和截面生成；存在弯折时在图中明确拆段。截面网格直接决定控制顶点，不强塞为通用椅子参数模板。定制构造器须记录对象→点/曲线/截面 ID 映射，改变输入后无需手改建模代码即可改变相应几何。
3. 在独立场景保存主体白模，实测关键高度和直曲特征；主体与输入图不符先修构造器。连续曲面细分不得任意移动定义轮廓；需要额外支撑截面时更新输入定义并说明。盖布/泡棉基于稳定母表面派生。
4. 原始透视图比较时匹配相机；输入正交坐标本身不需要透视相机拟合。用现有 audit 检查实际几何与独立原图；不要把输入图自洽或构造成功称为复刻通过。
5. 完成细节后保存模型。用 capture 工具产生真实三角快照和截图；保留可编辑源。几何改动只更新受影响证据。

```bash
python3 scripts/input_views.py --input input-views-r01.json --out-dir prepared-r01
blender --background --factory-startup --python scripts/build_from_views.py -- --construction prepared-r01/construction.json --spec spec.json --out-blend model-r01.blend --out-report construction-r01.json
```

内置构造器覆盖直杆与有序截面控制面，不是任意曲面复刻器。复杂曲面可扩展本款构造器，但仍必须消费输入图；不得声称脚本自动理解或描摹了照片。

## 运行

脚本使用 Blender 自带 Python；图形渲染不可用时可用本机 Blender background。若不可运行，保存脚本并诚实说明未执行，不伪造截图。

```bash
blender --background model.blend --python scripts/audit_model.py -- --spec spec.json --out audit.json
blender --background model.blend --python scripts/fit_camera.py -- --spec spec.json --view front --out-blend camera-candidate.blend --out-report camera-fit.json
blender --background model.blend --python scripts/capture_model.py -- --spec spec.json --out-dir review
```

安装后将脚本路径换成该 skill 的绝对路径。所有模型/规格路径相对 CLI 当前目录；规格里的参考路径相对规格文件目录。输出先写任务目录。

## 不可替代的检查

- 数值出自 evaluated mesh，包含会改变形状的修改器和对象变换。依对象类型区分闭合实体与允许有边界的 cover surface。
- 截面在预定义解剖/零件坐标系中测量；倾斜靠背不能未经声明就拿世界 Z 当靠背高度。
- 预设尺寸符合模型实测只证明建成了该尺寸；图像没有尺度时不能声称测得原产品真实尺寸。
- 接触抽样仅定位明显间隙，不证明无自交、承重或装配公差。未运行的项目显式标出。
- 四边形面流以可编辑性为目的，不承诺零三角。截图必须显示实际三角化几何，不使用装饰网格纹理。
- 参考修改、参数修改、模型变化会让旧报告失效。`project.py validate` 检查证据链；不自行放宽指标以取得 PASS。
