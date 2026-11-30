# SINOPORT-Sandbox DevLog · 哈希存证台账

> 规则：仓库内每份受控文件一经定稿即生成 SHA256 哈希并登记本台账；变更即新记录，旧记录永不删除，形成可信时间序列。判定总则：PASS 仅由脚本 EXIT=0 判定，数据源缺失标记 BLOCKED。
> Rule: every controlled file is hashed (SHA256) upon finalization and recorded here; changes append new rows and old rows are never removed. PASS is only determined by script EXIT=0; missing sources are marked BLOCKED.

## 2026-11-30 · V1.0 开仓定稿 · Sandbox opening baseline

| 文件 File | SHA256 |
|---|---|
| `README.md` | `d783405886739d8a9990f0b5b784b8bf7a821691900edc50cdf1048728f65ed6` |
| `LICENSE` | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `CLA.md` | `cb4654d50aef1f7efcec779cf7e49b2c0c92fc4483653384e0f8635b6d22bbfb` |
| `docs/SINOPORT_Interface_Specification_V1.0_ZH.md` | `fb21127e17bb2a60c495a73bdbb48f783b05901c0d2340038a9174c353e21b6e` |
| `docs/SINOPORT_Interface_Specification_V1.0_EN.md` | `777d28386639aba1734ea6f66d79f962cb673071fa588c8d96444cd6bcaac24d` |
| `schema/sandbox_submission_v1.0.schema.json` | `bdd51fcdab93152c22f7476617706a84f084f67538b81aac532e122ac06c3933` |
| `tasks/TASK_BOARD_V0.1.md` | `245b5dbd88f85df495e3ecc5286e86dc42d00bc8c096d4244a61e62ddbba2e1b` |

## 版本记录 · Version records

- `SINOPORT Modular Interface Specification` V1.0 · 2026-11-30 · 双语定稿，见上方哈希
- `sandbox_submission` Schema V1.0 · 2026-11-30
- `TASK_BOARD` V0.1 · 2026-11-30 · 首批 T-M01 / T-E01
- `CLA` V1.0 · 2026-11-30 · Apache-2.0 适配

## 待记 · Pending

- 后续受理的沙盒提交将按提交时间逐条追加，字段：提交号、团队、任务编号、JSON 哈希、判定结果（脚本退出码）。
