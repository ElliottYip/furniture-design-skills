# 使用与配置 · Usage

五个 Skills 一起安装。建模需要 Blender 及其 Python 环境；纯输入检查使用 Python 3.10+。按图重建通常需要宿主图像工具，已有有效工程三视图时按用户要求使用。部分检查使用 NumPy。

Install all five skills together. Modeling requires Blender and its Python environment; input-only checks use Python 3.10+. Reconstruction usually needs host image tools or valid engineering drawings. Some checks use NumPy.

## 检查入口 · Checks

从仓库根目录执行；替换命令中的示例文件路径。
Run from the repository root and replace example paths with your files.

```bash
python3 skills/develop-furniture-geometry/scripts/tests/test_input_views.py
```

## 工作目录 · Working directory

每个任务使用独立输出目录，保存原始资料、运行配置和审核结果。
Keep source assets, configuration and review records in a separate directory for each task.

[中文示例](../examples/brief.zh.md) · [English brief](../examples/brief.en.md)

## Blender 回归 · Blender regressions

使用本机 Blender 和空输出目录运行合成夹具。Run the fixture suite with a local Blender executable and an empty output directory.

```sh
make verify-blender BLENDER=blender OUT_DIR=/tmp/furniture-regression-example
```
