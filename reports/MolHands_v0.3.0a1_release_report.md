# MolHands 0.3.0a1 开发者预览

## 让 AI Agent 操作分子时，合法文本不再被当作完成证据

![MolHands release cover](../docs/assets/release/molhands-cover.png)

*封面为本地 Qwen-Image 生成的编辑概念图，不代表真实分子或实验结果。*

MolHands 是 Agent 与化学后端之间的可靠操作层。模型选择类型化操作，后端构造并验证结构；每个候选都有稳定 ID、parent lineage、实际 graph diff 与 operation provenance。

> **一句话结论：** 第一版最重要的结果不是 MolHands 在所有任务上全面胜过普通 RDKit 工具，而是它把“模型猜一个 SMILES”变成了可检查、可追溯、可拒绝的结构操作。环融合和四配位手性是目前最稳定的差异点。

## 当前证据

| 实验资产 | 题量 | 证据层级 |
| --- | ---: | --- |
| 真实功能分子本地编辑 | 28 | 3 模型 × 3 seed |
| 模板边环融合 | 12 | 3 模型 × 3 seed |
| 四配位手性 | 15 | 统一五模型矩阵 |
| 两步/三步编辑 | 15 | 统一五模型矩阵 |
| P0–P2 应用场景 | 12 | 3 模型、三臂、单 seed |
| 统一覆盖矩阵 | 70 | 5 模型 × 5 实验臂，seed 0 |

![Interface](release_assets/fig1_interface.png)

*图 1 模型只选择意图；候选、验证与来源由操作层生成。*

![Model matrix](release_assets/fig2_model_matrix.png)

*图 2 MolHands 的统一 70 题矩阵结果。差异集中在多步任务。*

## 为什么普通合法性检查不够

![Case studies](release_assets/fig3_case_studies.png)

*图 3 局部编辑、环融合和手性的结构级对照。*

## 三类应用场景

![Application scenarios](release_assets/fig4_application_scenarios.png)

*图 4 同题三臂应用对照。*

材料候选只证明结构构造、去重和 provenance，不证明光电器件性能或实验可合成性。

## 限制

- 普通本地编辑不构成相对成熟 RDKit MCP 的稳定优势。
- 多步上限仍受模型规划能力限制。
- CReM 尚未进入最终冻结矩阵；环融合也不是任意桥头拓扑的全集。
- 双键 E/Z、轴向和螺旋手性尚未实现。
- MOLCANO 上游许可证元数据仍需在重新分发前处理。

## 复现

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check src tests benchmarks examples scripts
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench audit-coverage
.\.venv\Scripts\python.exe -m benchmarks.molhands_bench.application_suite audit
.\.venv\Scripts\python.exe scripts\generate_release_figures.py
.\.venv\Scripts\python.exe scripts\build_release_report.py
```
