# 五技能共享协议 · 2.2.0-imagen-input

五个目录必须作为同版本套件部署；保留现有名字，不与旧云流程混用。`project.py` 相对位置为 `manage-furniture-dossier/scripts/project.py`。用户要求优先于 skill 的默认流程。

## 输入图依赖

`input-views-rNN.json` 保存三视图坐标、点来源和结构关系；`prepared-rNN/input-views.svg` 是建模前输入图，`construction.json` 是其坐标编译结果。原始输入登记为 parameters，SVG 登记为 image，construction 登记为 parameters，并用 depends 连接；构造报告登记为 report，依赖 construction 和 model；构造 CLI 使用 --spec 绑定当前锁定规格，避免有模型证据却缺少规格版本。报告 inputs 可以使用 input_views/input_drawing/construction 角色（现有工具按路径和哈希核验）。自洽编译状态与外观验收分开。

## 项目文件

- `project.json`：schema=2，版本、身份、规格锁定历史、artifacts。
- `spec-r01.json`：不可变参考、objects、形状约束、相机及比较标注。路径相对该规格目录。规范见 [几何规格](../../develop-furniture-geometry/references/spec-schema.md)。
- `params-r01.json` / 建模脚本：可编辑构造参数，每次被接受的修改保存新版本。
- `model-r01.blend`：可编辑源；视图、曲线、坐标系和对象名与规格一致。
- `audit-r01.json`：实际度量和未做项。
- `review-r01/`：保存后重开的三角化模型、对应截图及 capture.json。
- `uv-r01/`：按需要保存展开模型、诊断与面片截图。

只创建本次需要的文件。源文件与已登记版本不覆盖。临时试验可在 work/ 中反复编辑，不注册为已交付证据。

## 规格与证据依赖

参考模块先写 spec；`lock --spec ... --reason ...` 检查每个原图哈希并保留规格快照。规格变更必须新建 spec 文件、记录原因和新锁；不要改旧规格使失败候选通过。换相机后重新检查相关视图；换形状后重新检查维度、形状和受影响的 cloth；只换材质时重新截图并绑定新模型。

`record` 将文件登记到当前规格版本。报告使用 `inputs:[{path,sha256,role}]` 绑定实际输入；role 为 model/spec/reference。路径推荐绝对路径，输出里的哈希绑定文件也会验证。报告状态与输入完整性分离，DIAGNOSTIC_ONLY/CAPTURED 不能称为质量 PASS。

`validate` 检查当前规格和当前版本 artifacts 及其依赖。旧版本作为 historical 保留；当前报告若依赖旧规格下的结果仍会失败。需要复用同样几何时，登记新的 artifact ID 并用当前规格复测，不能转抄旧 PASS。

没有旧式云任务 claim、固定四个人工门或签名宿主才能继续的要求。不能因此伪造工程批准：制造相关条件按布料/工程用途另行满足。

## 迁移

本次迁移替换五个活动目录中的旧文档与脚本；旧版以完整 zip 备份保存在技能发现目录之外。旧的单体备份不属于本次五目录范围。接收旧产品档案时新建 native 项目并显式引用旧原件，不转换旧 workflow-state。
