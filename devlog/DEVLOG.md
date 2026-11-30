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
| `docs/Sandbox_Management_Exercise_Rules_V1.0_ZH.md` | `c05ca2ec8bec9761f91e21d52b5f22938d17243d3ecdd0a0abca1e1d62b025e8` |
| `docs/Sandbox_Management_Exercise_Rules_V1.0_EN.md` | `7221b315c2e9575f48b73d6bdf82f35a773ab7b37affe9a8bf236c686b5a5a5c` |
| `verify/verify_submission.py` | `1cb62ed4799d36bd9de468c9a18991ecf084f54ec3a7cf920de402b9ee9e1a0d` |
| `tests/case_pass.json` | `fc7e589c0199b28e20f150360256156408b5d5be5a6244bc6b3d30cb0cbc9c4b` |
| `tests/case_warning.json` | `7628a4ab133ba7da5f6f2ee0d582300b009f4b851e41dcb28cc713faa3596019` |
| `tests/case_fail.json` | `0087c3a53f1fb99e494d3f40438842e0b648196dbb8b5a7b841501bf97955ff7` |

## 版本记录 · Version records

- `SINOPORT Modular Interface Specification` V1.0 · 2026-11-30 · 双语定稿，见上方哈希
- `sandbox_submission` Schema V1.0 · 2026-11-30
- `TASK_BOARD` V0.1 · 2026-11-30 · 首批 T-M01 / T-E01
- `CLA` V1.0 · 2026-11-30 · Apache-2.0 适配

## 待记 · Pending

- 后续受理的沙盒提交将按提交时间逐条追加，字段：提交号、团队、任务编号、JSON 哈希、判定结果（脚本退出码）。

## 受理提交台账 · Accepted submissions

| 时间 Time (UTC) | run_id | unit_id | 提交哈希 SHA256 (前16) | 判定 Verdict |
|---|---|---|---|---|

| 2026-11-30T08:38:54Z | run-20261130T083854Z | demo-composite-float-01 | `fc7e589c0199b28e` | PASS (exit=0) |

| 2026-11-30T08:38:55Z | run-20261130T083855Z | demo-micro-wec-01 | `7628a4ab133ba7da` | WARNING (exit=0) |

| 2026-11-30T08:38:56Z | run-20261130T083856Z | demo-oversized-unit-01 | `0087c3a53f1fb99e` | FAIL (exit=1) |

## 存证台账 · Attestation ledger（`verify/attest_submission.py` 自动追加，2026-11-30 起用）

> 字段：时间 · 存证号 · 任务编号 · 提交方 · 交付物 SHA256（前16）· 件数 · 判定。安检不过即拒收，零写入；既有记录永不修改。

| 2026-11-30T10:05:12Z | attest-20261130T100512Z | ARENA-BOARD | xiaogang-gate | `798e908f05d8f85d` | 1 | ATTESTED (exit=0) |

| 2026-11-30T10:05:53Z | attest-20261130T100553Z | T-N01 | team-x-demo | `ee748c63a6eb74e6` | 1 | ATTESTED (exit=0) |
