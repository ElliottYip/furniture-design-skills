# spec.json · schema 2

路径相对规格文件目录；尺寸为毫米，Blender local_point 为 Blender 局部坐标单位，世界实测乘 scene.unit_settings.scale_length 转成米。规格在比较前固定；示例阈值仅为合成测试值，不是家具通用公差。

```json
{
  "schema": 2,
  "purpose": "reference_reconstruction",
  "required_checks": ["references", "dimensions", "relations", "views", "topology"],
  "references": [{"id":"front-ref","path":"reference.png","sha256":"REPLACE_WITH_FILE_SHA256","source_kind":"observed","consistency":"accepted"}],
  "objects": {"back":{"object":"BackShell","solid":true}, "cover":{"object":"BackCover","solid":false}},
  "dimensions": [{"id":"back-height","parts":["back"],"axis":"z","target_mm":500,"tolerance_mm":5,"basis":"design_assumed"}],
  "relations": [{"id":"back-tapers-up","part":"back","frame":"BackFrame","height_axis":"z","width_axis":"x","numerator_fraction":0.8,"denominator_fraction":0.2,"operator":"lt","max_ratio":0.9}],
  "contacts": [],
  "views": [{
    "id":"front","reference":"front-ref","camera":"FrontCamera","camera_review":"accepted","image_size":[1000,1000],
    "silhouettes":[{"part":"back","polygons":[[[300,200],[700,200],[800,800],[200,800]]],"thresholds":{"min_iou":0.95,"max_boundary_p95_norm":0.02}}],
    "landmarks":[{"id":"corner","part":"back","local_point":[0.2,0,0.5],"pixel":[700,200],"max_error_norm":0.02}]
  }]
}
```

## 必需及条件字段

- schema=2；required_checks 为非空列表，只允许 references/dimensions/relations/contacts/views/topology。按用户任务声明覆盖范围。参考重建应包含 references、views、relations、dimensions、topology；存在支撑装配时增加 contacts。
- objects 非空，键为稳定 part_id；每件 object 名唯一、solid 显式布尔。装饰灯地面不得作为家具对象。
- references：每张独立来源必须验证哈希和尺寸。self_render 不能用于 views 的复刻验收。unknown/conflicting 不能当 accepted。生成参考始终保留 generated 身份。
- dimensions：parts 为 part_id 列表；axis x/y/z；basis measured/user_target/design_assumed。target_mm>0，tolerance_mm>=0。整体包络用多个 parts；坐高可用单独 datum 对象/截面测量补充报告，不能把整体高度当坐高。
- relations：在 frame 对象局部坐标测截面宽度；该 frame 必须仅平移旋转、单位尺度。明确需要世界坐标时使用 frame_basis=world_declared。fraction 在 (0,1)，不要取圆角端点。operator lt/gt 表示 numerator/denominator 与 1 比较，range 需要 min_ratio/max_ratio。可加范围约束，原理是实际三角形与截面相交后的横向跨度。
- contacts：id/a/b/max_gap_mm，a/b 为 part IDs。用于已声明的预期接触对；不能要求所有零件互相接触。max_gap_mm>=0。
- views：每个独立图片单独的相机、原图大小。至少 silhouettes 或 landmarks 之一。silhouettes 的 polygons 可多块；holes 为孔；visible_region 为允许比较的原图像素多边形列表。全部按左上原点标注。
- thresholds 仅 min_iou(0..1)、max_boundary_p95_norm(>=0)。参考不清楚时别设置无法分辨的阈值。
- landmarks：part/local_point/pixel/max_error_norm。camera candidate 至少六个分散且最好非共面的对应点。fit_zoom_range 可限制透视焦距毫米或正交 ortho_scale；拟合需要合理初值，失败不证明几何错。

接收规格时先核对以上语义。工具拒绝缺字段和不支持值；对于来源真假、标注是否识别了正确部件、阈值合理性仍需 Agent 看图，不由数字自动担保。
