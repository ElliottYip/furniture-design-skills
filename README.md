# 家具设计与 Blender 建模

**工作流基线** 2026-10-10 UTC+8（`62a261d`）。**工程验证** 2026-12-03（洛杉矶），覆盖输入三视图及几何约束的 CPU 回归。可在仓库根目录运行 `make verify`。生成三视图所用图像模型的实测日期待记录。

将家具参考图转化为明确的设计依据，再推进到 Blender 几何、布料检查与文件交付。五个 Skills 共用项目记录，让输入图、构造参数和最终模型保持对应。

**中文** · [English](README.en.md)

由叶轶伦在实际项目中持续迭代，整理当前可分享的工作流、辅助脚本与参考资料。保留已有来源和许可，具体说明见 [NOTICE](NOTICE.md)。

## 可以做什么

- 整理同尺度三视图、关键尺寸、截面与设计假设。
- 用输入点、轮廓与截面驱动几何，保存实际 Blender 文件。
- 检查布料边界、UV 对应和变形。
- 追踪参考图、模型版本与审核结果之间的依赖。

## 工作流程

参考与设计 → 输入三视图 → Blender 构造 → 布料检查 → 模型与证据交付

## 开始使用

先安装下方依赖，再复制 Skills。已有同名版本时请先备份；套件中的目录保持同级。

```bash
git clone https://github.com/ElliottYip/furniture-design-skills.git
cd furniture-design-skills
mkdir -p ~/.codex/skills
cp -R skills/* ~/.codex/skills/
```

在新会话中调用：

```text
使用 $design-upholstered-furniture，根据参考图和已知尺寸重建这把椅子。先整理输入三视图与不确定项，再用 Blender 构造，交付可编辑模型、同视角对比和尺寸检查结果。
```

## 运行要求

五个 Skills 一起安装。建模需要 Blender 及其 Python 环境；纯输入检查使用 Python 3.10+。按图重建通常需要宿主图像工具，已有有效工程三视图时按用户要求使用。部分检查使用 NumPy。

[详细配置与检查命令](docs/USAGE.md)

## 模块导航

- [design-upholstered-furniture](skills/design-upholstered-furniture/SKILL.md)
- [ideate-upholstered-furniture](skills/ideate-upholstered-furniture/SKILL.md)
- [develop-furniture-geometry](skills/develop-furniture-geometry/SKILL.md)
- [engineer-upholstery-patterns](skills/engineer-upholstery-patterns/SKILL.md)
- [manage-furniture-dossier](skills/manage-furniture-dossier/SKILL.md)

examples/ 提供可改写的任务简报；docs/ 记录配置、检查与版本来源。

## 当前版本

当前总控为 2.2.0-imagen-input，采用五模块分工和输入图驱动的 Blender 构造流程。2026-07-27 的单体备份不作为本次发布入口。

[迭代说明](CHANGELOG.md) · [验证记录](docs/VERIFICATION.md)

## 使用范围

几何相似、尺寸检查和布料预览不能证明结构安全或可直接投产。单图无法确定的部分应记录为设计假设，生产纸样需要单独验证。
