# SINOPORT-Sandbox · SINOPORT 开源硬件沙盒与协同孵化器

**中文**：面向全球学员、AI 开发团队与装备厂商的开源硬件沙盒。将自研材料、结构构件、海洋装备（防腐涂层、波浪能发电机组、海洋传感器等）接入 SINOSFT 悬浮隧道、SINOPORT 悬浮港基准场景，开展标准化仿真验证。**一切结论由仿真脚本判定，拒绝口头定性。**

**English**: An open hardware sandbox for learners, AI developer teams and equipment vendors worldwide. Connect self-developed materials, structural members and marine equipment — anti-corrosion coatings, wave-energy generators, marine sensors — to the SINOSFT floating tunnel and SINOPORT floating port reference scenarios for standardized simulation verification. **Every verdict is rendered by scripts; no verbal qualification.**

---

## 仓库结构 · Repository layout

| 路径 Path | 内容 Content |
|---|---|
| `docs/SINOPORT_Interface_Specification_V1.0_ZH.md` | 接口规范中文版（B 级受控开源）Interface specification, Chinese |
| `docs/SINOPORT_Interface_Specification_V1.0_EN.md` | 接口规范英文版 Interface specification, English |
| `CLA.md` | 贡献者协议（Apache-2.0 适配，中英双语）Contributor License Agreement |
| `LICENSE` | Apache-2.0 官方文本 Canonical Apache-2.0 text |
| `schema/sandbox_submission_v1.0.schema.json` | 提交参数 JSON Schema（机器可校验）Machine-verifiable submission schema |
| `tasks/TASK_BOARD_V0.1.md` | 首批实训任务看板（T-M01 / T-E01）First training task board |
| `devlog/DEVLOG.md` | 哈希存证台账 SHA256 receipt ledger |

## 准入三原则 · Three admission principles

1. **价值对齐 · Alignment**：认同学堂纲领与 A/B/C 数据分级；A 级核心资产永不对外暴露。
2. **审计可追溯 · Auditability**：所有提交 JSON 化并生成 SHA256 哈希存证，记入 DevLog 台账。
3. **结论自律 · Verdict discipline**：PASS 仅由脚本 `EXIT=0` 判定；数据源缺失标记 `BLOCKED`；不编造结论。

## 快速开始 · Quick start

1. 阅读 `docs/` 接口规范（先中文或英文版）；
2. 接受 `CLA.md`；
3. 按 `schema/` 组织 `submission.json`；
4. 在 `tasks/TASK_BOARD_V0.1.md` 认领 T-M01（材料）或 T-E01（装备）任务；
5. 经学堂【实训沙盒】表单或 GitHub Issues 提交。

## 边界坦诚 · Honest boundary

本沙盒输出为理论工况仿真研究，不替代船级社认证、海工国标或 ASME 实体工程检验，不构成工程落地担保。

Outputs are theoretical simulation research only; they replace neither class-society certification, nor national marine standards, nor ASME physical inspection, and give no warranty of engineering deployment.

---

*SINOSHOP AI Open University · SINOPORT-Sandbox · Apache-2.0 · 碳硅共生 · 众生和谐 · Carbon × Silicon, Harmony for All Beings*
