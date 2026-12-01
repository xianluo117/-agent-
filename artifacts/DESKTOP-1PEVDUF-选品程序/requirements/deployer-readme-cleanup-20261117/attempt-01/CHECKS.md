# CHECKS — attempt-01

**离线测试通过；真实联调未执行**：仅指 43 项通过的目标单测、迁移等价性和通过的文档/配置检查，不表示含旧错误的大范围回归全绿。

## 测试发现、运行数与逐例对照

| 口径 | 服务依赖解释器 before → after | 系统 py3 before → after |
| --- | --- | --- |
| discovery 正常条目 | 564 → 564 | 556 → 556 |
| discovery loader errors | 6 → 6 | 9 → 9 |
| discovery 正常唯一 ID | 531 → 531 | 523 → 523 |
| runner testsRun | 570 → 570 | 565 → 565 |
| runner 结果 | errors=31 → 31；exit 1 → 1 | errors=50, skipped=54 → 相同；exit 1 → 1 |
| 结构化唯一记录 | 537 = 506 ok + 31 ERROR | 541 = 437 ok + 50 ERROR + 54 SKIP |
| 规范化逐例状态变化 | 0 | 0 |

差异说明：原 `test_continuous_delivery` 导入 `RunnerTests`，导致 discovery 原有 33 个 RunnerTests ID 重复（本次未通过改测试结构消除）；testsRun 包括重复执行及 loader placeholder。结构化字典按 ID 去重，并记录失败 subtest：服务集 pg_read 的父用例以 1 个失败 revision subtest 记录替代父成功记录；py3 另有 9 个版本 subtest 错误记录。因此 570/565 不能直接与 537/541 相减推算通过数。规范化只移除 `tests.<group>.`（包括 loader 嵌入模块名），不移除类名、方法名或 subtest 参数。

大范围回归不是全绿：错误全部在迁移前存在。服务环境主要为子进程守卫 14、pypinyin 缺失、Pillow/Jinja2 缺失及 loader errors；系统 py3 另缺 SQLAlchemy/FastAPI 等。原 skip 保留，未新增 skip。完整状态对照见本文后表；原始错误文本留在仓库外证据目录，未修业务逻辑掩盖错误。

### 目标命令（前轮已执行，本轮不重复大范围测试）

| 实际命令（服务解释器，加 `-B`） | 退出码 | 结果 |
| --- | --- | --- |
| `-m unittest tests.harness.test_service_pg_live_harness tests.catalog.test_temu_service` | 0 | 31/31 |
| `-m unittest tests.catalog.test_catalog_import` | 0 | 12/12 |
| `tools/run_isolated_tests.py tests.delivery.test_image_smoke tests.pg.test_pg_read tests.pg.test_pg_delivery_receipt tests.pg.test_pg_backup_receipt tests.harness.test_task_tmp_acl_plan` | 1 | 40；1 个旧错误 |
| `tools/run_isolated_tests.py tests.selection.test_candidate tests.selection.test_reassess tests.delivery.test_delivery_manifest tests.delivery.test_continuous_delivery tests.delivery.test_image_delivery` | 1 | 173；1 个旧错误 |
| `-m unittest tests.pg.test_pg_read.OfflineMigrationTests`（当前）/ `-m unittest test_pg_read.OfflineMigrationTests`（HEAD 导出） | 各 1 | 各 2；各 1 个相同旧错误 |

pathfixed 的旧错误为 pg_read 离线迁移；无守卫旧新均为 `NoInspectionAvailable: ... MockConnection`，均已找到 migrations/env.py，不是路径回归。crossimport 的旧错误为 continuous_delivery 的真实执行器重试 fixture（服务解释器缺 PIL）；全量逐例对照亦相同。早期报告对类级/traceback 关键词的粗分类不作为正式计数，本表以 unittest summary 和结构化唯一 ID 为准。

## 收口 CLI / 配置检查

全部使用服务解释器；环境只保留 OS 必要键，样例/配置检查在新临时目录，未读取真实 .env、创建 engine 或连接服务。

| 检查 | 实际退出码 | 判定 |
| --- | --- | --- |
| `help-selection_pipeline` | 0 | 通过 |
| `help-catalog_service_runtime` | 0 | 通过 |
| `help-catalog_import` | 0 | 通过 |
| `help-catalog_storage_cli` | 0 | 通过 |
| `help-autoexcel` | 0 | 通过 |
| `help-image_smoke` | 0 | 通过 |
| `help-continuous_delivery` | 0 | 通过 |
| `help-delivery_runner` | 0 | 通过 |
| `help-flow-sync` | 0 | 通过 |
| `help-flow-run` | 0 | 通过 |
| `help-flow-recover` | 0 | 通过 |
| `help-flow-retry` | 0 | 通过 |
| `help-web-demo` | 1 | 已知缺依赖，未通过 |
| `missing-config` | 2 | 符合预期的拒绝 |
| `bad-port` | 2 | 符合预期的拒绝 |
| `preview` | 0 | 通过 |
| `check-config` | 0 | 通过 |
| `storage-missing` | 2 | 符合预期的拒绝 |
| `configuration-contract` | 0 | 通过 |

`help-web-demo` 实际失败原因：`ModuleNotFoundError: No module named jinja2`；只核对源码 parser，不称实际 help 成功。其 expected=1 是记录已知失败，不是将失败转为通过。

## README 技能质量与硬对照清单

- [x] 3 秒：首屏说明选品、来源与 HTTP 生成记录；明确源码应用。
- [x] Copy-paste 静态核对：依赖文件、模块、参数、PowerShell here-string 和变量作用域正确；另一终端需重设 batchId。
- [x] Solo：提供无网络 dry-run 首次成功；API 路径明确需要 owner 基线/凭据/迁移授权，不承诺零配置上线。
- [x] Scan：七个部署段落顺序符合要求；不含 venv 创建/激活、虚构 Docker/systemd/launcher。
- [x] Accuracy / public surface：以真实 `python -m` 入口为主；内部迁移 import 明确为维护片段，不冒充发布包 API。
- [x] Configuration parity：.env.example 的 9 个键及值一致；额外筛选键标为可选功能补充，指向 config.py/handlers.py；服务 JSON 与 docs/catalog-service.md 相同。
- [x] Distribution / freshness：无发布包、CI 或生产上线暗示；环境版本与依赖要求分别呈现。
- [x] Links / assets：4 份相关 Markdown 共 23 个本地链接及显式锚点有效，无忽略产物链接。
- [x] Evidence / scope：历史验收分流；不把合成测试、skip、缺依赖或旧错误当真实联调。
- [x] Hard compare：README 对照 3 份 requirements、CLI parser、样例 JSON、.env.example 和实际引用文档。
- [ ] 尚未真实执行：pip 安装、授权迁移、服务启动、Web 页面、真实 GET 和外部流水线（本任务有意不执行）。

## 后续建议（不在本任务执行）
1. 依赖齐备的获批隔离环境维护离线 CI，并单列子进程保护不兼容项。
2. 先设计生产 Web 认证/repository 工厂，再补正式 Web 运维入口。
3. owner 审查数据库 baseline runbook，明确备份、权限与回滚责任。
4. 真实跨服务投递及供应商验收分别留证，更新支持矩阵而非复用合成截图。

## 未执行项（与旧失败分列）

真实 PG 启动/迁移、生产数据操作、API 进程及真实 HTTP GET、Web 演示启动/浏览器、外部 1688/模型/飞书/R2/COS/图床/Temu、生图跨服务投递、pip 安装、压测及边界专项均未执行。缺少真实服务或供应商不阻塞本次文档整理，但不得据此声明生产可用。

## 完整规范化逐例对照

— 表示该解释器未发现该记录（可能模块加载失败），不是新增 skip；ERROR 包含 loader/subtest。重复 ID 依既有 wrapper 覆盖为唯一状态。

| 规范化 test ID | svc before | svc after | py3 before | py3 after | 比较 |
| --- | --- | --- | --- | --- | --- |
| `test_autoexcel.AutoexcelTests.test_adapt_query_failure_is_not_product_rejection` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_async_concurrency_in_worker_threads` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_concurrency_limit` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_empty_and_malformed_candidates_are_not_ready` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_get_retry_success_and_invalid_response` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_id_encoding_and_no_redirect_transport` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_independent_executor_and_close` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_malformed_model_status_is_not_ready` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_model_cannot_choose_incompatible_or_duplicate_candidate` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_model_client_bridge_offline_and_parser` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_no_silent_size_truncation_or_cross_profile_union` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_query_contract_and_evidence` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_real_query_encoding_and_detail_unavailability` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_selection_is_injected_and_allowlisted` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_selection_rechecks_mutated_candidate_details` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_selector_separates_ask_and_selection_parse_without_sensitive_text` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_semantic_hard_checks_and_explicit_shop` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_semantic_no_match_unknown_id_and_mutation_are_not_rejection` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_semantic_selection_sees_product_and_dynamic_categories` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_shop_category_status_and_fingerprint_fail_closed` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.AutoexcelTests.test_transport_errors_redacted_and_retries_bounded` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.ChatResponseDiagnosticTests.test_chat_text_and_text_parts` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.ChatResponseDiagnosticTests.test_empty_array_and_missing_protocol_are_parse_failures` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.ChatResponseDiagnosticTests.test_refusal_is_not_a_transport_failure` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_cancelled_post_persists_unknown_intent` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_delivery_contract_and_repeated_operation_is_local` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_export_nonempty_progress_validation_and_download` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_hard_exit_after_products_receipt_recovers_waiting_without_post` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_http_failures_are_redacted_and_never_automatically_retried` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_invalid_success_response_and_crash_intent_remain_unknown` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_receipt_store_refuses_business_database` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_reconcile_fails_closed_for_each_remote_identity_field` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_reconcile_rejects_wrong_identity_and_nonempty_batch` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_reconcile_unknown_batch_uses_only_get_and_retains_history` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_rejected_replay_preserves_intent_and_application_diagnostic` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_submission_rejects_unmatched_stale_sizes_and_color_collision` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.DeliveryTests.test_timeout_unknown_persisted_no_blind_retry_and_explicit_replay` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.IsolationTests.test_cli_is_offline_and_main_thread_output` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.IsolationTests.test_config_repr_and_validation` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.IsolationTests.test_import_no_io` | ok | ok | ok | ok | 相同 |
| `test_autoexcel.SizeAliasTests.test_alias_mapping_one_group_and_no_collision` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_default_xls_chain_and_reuse` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_download_timeout_retries_only_same_artifact` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_each_stage_terminal_failure_blocks` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_each_stage_ticket_resumes_without_creation` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_each_stage_unknown_without_ticket_blocks` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_eight_xls_sources_are_serial_and_unchanged` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_error_envelope_and_malformed_output_do_not_recreate` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_export_success_without_ready` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_original_file_is_reused_without_key_collision` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_process_interruption_after_write_intent_blocks` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_query_timeout_keeps_ticket_and_does_not_recreate` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_source_and_artifact_changes_block` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_storage_unknown_status_in_memory` | ok | ok | ok | ok | 相同 |
| `test_backup.BackupTests.test_xlsx_csv_direct_import` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_auth_risk_and_terminal_gets_are_never_retried` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_cancel_post_drains_and_saves_remote_id` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_cli_stop_exit_code_and_safe_output` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_flow_stop_waits_for_inflight_post_receipt` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_http_diagnostics_preserve_unknown_submit_and_redact_body` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_legacy_executor_does_not_swallow_stop` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_network_diagnostics_are_safe_and_preserve_remote_state` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_old_stop_resumes_with_latest_normal_get` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_old_terminal_failure_does_not_stop_batch` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_ordinary_failure_does_not_stop_batch` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_original_get_retries_once_and_keeps_attempt_evidence` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_scheduler_normal_and_ambiguous_signals_do_not_stop` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_scheduler_state_preserves_existing_risk_signal_priority` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_sku_stop_on_submit_and_get_even_when_failed` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_stop_preserves_success_pending_and_checkpoints` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_stop_without_remote_id_blocks_without_post` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_success_snapshot_reused_despite_historical_stop` | ok | ok | ok | ok | 相同 |
| `test_batch_stop.BatchStopTests.test_unsupported_encoding_success_snapshot_is_ordinary_failure` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_capacity_boundary_and_batch` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_category_change_and_non_candidate_invalidation` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_flow_ack_waits_for_candidate` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_idempotent_manual_and_route_isolation` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_readback_failure_and_missing_reference` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_title_fallback_does_not_mutate_summary` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_unknown_record_result_recovered_without_duplicate` | ok | ok | ok | ok | 相同 |
| `test_candidate.CandidateTests.test_unknown_table_find_by_name_and_no_recreate` | ok | ok | ok | ok | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_changed_draft_same_identity_conflicts` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_conflicting_existing_receipt_is_not_overwritten` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_consumed_result_is_revalidated_on_replay` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_corrupt_result_never_writes_success` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_external_process_failure_becomes_value_error` | ok | ok | ok | ok | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_freeze_identical_is_idempotent` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_incorrect_explicit_image_hash_rejected` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_malformed_source_json_is_rejected` | ok | ok | ok | ok | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_missing_image_rejected_without_registry` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_real_freeze_registry_and_consume_roundtrip` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_registry_product_tamper_is_rejected_without_receipt` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_registry_storage_failure_does_not_record_success` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_source_change_conflicts_without_overwriting_registry` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_source_fields_required_and_hash_is_lowercase_sha256` | ok | ok | ok | ok | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_source_symlink_is_rejected` | ok | ok | ok | ok | 相同 |
| `test_catalog_assets.CatalogAssetsTests.test_wrong_expected_request_never_writes_success` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_bounds` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_cli` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_csv_preserves_formula_as_inert_text` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_deterministic_scope_hash_and_raw_bytes` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_identity_storage_bound_is_row_rejection_with_raw_evidence` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_malformed` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_missing_bad_duplicate_partial` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_no_effects` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_nonregular_and_file_byte_limit` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_repository_error_is_redacted` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_scope_mapping` | ok | ok | ok | ok | 相同 |
| `test_catalog_import.CatalogPreviewTests.test_valid_and_reuse` | ok | ok | ok | ok | 相同 |
| `test_catalog_pg.CatalogPgTests.test_atomic_partial_insert` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_batch_and_product_queries_scoped_bounded` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_candidate_schema_scoped_constraints` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_constructor_no_io_and_reject_sqlite` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_corrupt_existing_evidence_rejected` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_explicit_cli_injection` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_file_preview_scope_mismatch_before_connection` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_oversized_query_identity_rejected_without_connection` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_retry_returns_existing_without_row_insert` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg.CatalogPgTests.test_row_failure_rolls_back_transaction` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_pg_live_harness.CatalogLiveHarnessTests.test_bootstrap_failure_records_blocker_without_server_start` | ok | ok | ok | ok | 相同 |
| `test_catalog_pg_live_harness.CatalogLiveHarnessTests.test_default_no_execution` | ok | ok | ok | ok | 相同 |
| `test_catalog_pg_live_harness.CatalogLiveHarnessTests.test_existing_cluster_refused` | ok | ok | ok | ok | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_cli_opens_and_disposes_explicit_repository` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_configuration_contract` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_errors_redacted_and_owned_engine_disposed` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_explicit_name_and_scope` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_explicit_schema_command` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_identity_mismatch_fails_before_schema` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_no_ambient_libpq_or_unbounded_targets` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_preview_never_reads_configuration` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_schema_is_explicit_and_refuses_nonempty_database` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_runtime.CatalogRuntimeTests.test_user_schema_pgcustom_is_not_a_system_schema` | ok | ok | SKIP | SKIP | 相同 |
| `test_catalog_storage.StorageTests.test_auth_parameter_hash_and_missing_reads_never_fallback` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_bad_upload_hash_and_unsupported_condition_fail_closed` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_boto_factory_uses_env_credentials_and_disables_retries` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_conditional_race_reads_winner` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_config_env_fields_and_fallback_validation` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_cos_factory_and_session_token` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_endpoint_validation` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_existing_same_hash_is_idempotent_and_different_is_conflict` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_explicit_transient_reads_use_same_bucket_key_fallback` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_key_and_hash_validation_happens_before_network` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_lost_write_response_is_verified_without_fallback` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_missing_credentials_is_safe_and_injection_bypasses_lookup` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_only_object_not_found_authorizes_write` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_primary_roundtrips_and_conditional_arguments` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage.StorageTests.test_successful_upload_still_requires_readback` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_cli_failure_writes_no_success_receipt` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_draft_path_traversal_rejected_before_download` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_duplicate_locator_rejected` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_existing_materialization_directory_not_overwritten` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_invalid_png_real_sidecar_rejects_without_registry` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_paths_reserved_and_windows_aliases` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_sdk_download_real_hash_and_real_sidecar_freeze` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_wrong_bucket_rejected_before_download` | ok | ok | ok | ok | 相同 |
| `test_catalog_storage_bridge.BridgeTests.test_wrong_hash_never_publishes` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_candidate_filter_rejects_wrong_generation_and_proof` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_cli_rejects_delivery_combinations` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_isolation_includes_old_and_current_calls` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_parent_proof_is_read_only_and_rejects_changed_intents` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_scope_binds_manifest_and_parent` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_template_selection_keeps_image_isolated_members` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_authorized_timeout_never_retries_and_records_parent_proof` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_configured_template_timeout_applies_to_initial_and_retry` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_crash_after_group_freeze_reuses_same_ready_members` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_discover_waits_for_reader_and_writer_locks_without_replaying_work` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_drain_resumes_waiting_without_resubmitting` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_every_fifty_across_templates_and_new_candidates` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_existing_initial_intent_does_not_spend_retry_and_reports_reconciliation` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_existing_sixty_and_unknown_are_never_resubmitted` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_explicit_reconciliation_preserves_frozen_history_and_attempt` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_failed_template_cache_keeps_disk_evidence_without_memory_contracts` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_immutable_generation_and_source_evidence` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_inherited_configuration_uses_original_prompt_identity` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_invalid_selector_response_is_not_retried` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_legacy_template_skipped_migrates_once_to_queue_or_exhausted` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_multivalue_price_report_skipped_without_network` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_one_retry_then_skip_does_not_block_other_products` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_receipt_commit_failure_never_triggers_paid_retry` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_receipt_reader_keeps_unknown_and_success_excludes_rejected` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_restart_preserves_members_and_retry_budget` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_retry_intent_without_cache_never_issues_new_initial_call` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_retry_uses_explicit_identity_and_preserves_old_intent` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_scoped_discover_does_not_change_historical_queued_products` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_shared_batch_template_gets_and_selector_intent_are_deduplicated` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_stop_without_drain_does_not_discover` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_template_cache_empty_watch_and_restart_zero_extra_llm` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_template_error_retries_once_and_restart_shared_budget` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_template_failure_then_success_preserves_first_unknown` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_waiting_batch_does_not_block_next_business_batch` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.ContinuousTests.test_waiting_get_failure_preserves_original_receipt` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_batches_hundred_and_template_isolation` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_cached_exact_colors_do_not_call_color_model` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_color_unknown_not_repeated` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_continuous_queue_calls_real_retry_entry_and_submits_once` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_cross_product_color_concurrency_uses_executor_limits_and_dependencies` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_default_cli_read_only` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_downstream_diagnostic_does_not_expose_exception_message` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_downstream_generated_titles_and_sizes_not_required` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_empty_export_never_completed` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_cross_day_retry_reuses_original_date_without_rewrite` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_date_conflict_not_hidden_by_matching_root_file` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_different_content_never_overwritten` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_legacy_root_file_reused_without_migration` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_only_reuses_valid_calendar_date_directories` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_rejects_symlink_paths` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_export_uses_beijing_first_save_date_and_preserves_bytes` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_frozen_ready_members_reused_without_prepare` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_hard_exit_successful_products_rebuilds_waiting_without_resubmission` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_independent_rule_keeps_old_unknown_and_skips_model` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_legacy_unknown_receipt_never_resubmitted_with_new_scope` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_logical_batch_limit_before_prepare` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_missing_business_field_no_network` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_missing_slot_no_submit` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_omitted_whole_source_color_blocked` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_partial_image_failure_never_submits` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_price_from_existing_spu_contract_not_fabricated` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_product_failure_drains_other_product_tasks` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_product_success_progress_failure_retains_original_waiting_identity` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_real_executor_retry_sends_exactly_one_new_post_after_restart` | ERROR | ERROR | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_reconcile_missing_intent_never_prepares_images` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_retry_interface_preserves_unknown_reuses_success_and_is_idempotent` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_retry_known_remote_id_resumes_before_derivation` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_retry_rejects_changed_provenance_and_second_authorization` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_trimmed_size_or_missing_measurement_blocked` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_two_colors_three_images_full_flow` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_unknown_only_resume` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_unready_template_no_paid_actions` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_upload_unknown_not_found_retries_upload_without_generation` | ok | ok | ok | ok | 相同 |
| `test_continuous_delivery.RetryInterfaceTests.test_waiting_resume_only_polls_and_exports_without_products_post` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_conflicting_evidence_blocks_default` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_default_is_idempotent` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_explicit_values_not_overwritten` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_invalid_values_are_audited_not_explicit` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_missing_defaults_not_supplier_proof` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_only_elasticity_fabric_is_changed` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ElasticityTests.test_source_evidence_precedes_default` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_all_retained_cny_quotes_map_without_picking_wholesale_or_dropship` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_automatic_manifest_to_runner_two_colors_three_slots` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_decimal_quotes_and_equal_max_identity_are_exact` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_default_cli_never_loads_env_or_connects` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_elasticity_manifest_and_prepare_chain` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_empty_data_blocker_does_not_inherit_configuration_blocker` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_entries_export_blocks_without_fake_selection` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_explicit_shop_id_restricts_template_evidence` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_frozen_config_reported_not_repaired_or_reselected` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_internal_spu_is_traceable_stable_and_not_price_encoded` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_missing_range_generic_and_conflicting_price_block` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_missing_spu_never_derived_from_1688_id_or_price` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_missing_template_blocks_without_paid_actions` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_nested_source_fields_keep_prices_without_choosing_purchase_policy` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_omitted_whole_source_color_or_slot_blocks` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_parallel_adaptation_gate_stable_order_and_failure_isolation` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_parallel_static_missing_price_or_images_never_adapts` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_prepare_old_manifest_applies_default` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_read_injected_palette_and_price_spu_conflict` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_retained_max_keeps_lower_quotes_and_ignores_filtered_high_prices` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_retained_max_overrides_old_spu_summaries_and_encoded_price` | ok | ok | ok | ok | 相同 |
| `test_delivery_manifest.ManifestTests.test_retained_price_invalid_missing_currency_and_identity_block` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.ExactColorTests.test_only_explicit_non_color_metadata_is_removed` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.IncrementalTests.test_submitted_and_unknown_spus_are_excluded` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.OperationIdentityTests.test_server_and_shop_isolation` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_batches_hundred_and_template_isolation` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_cached_exact_colors_do_not_call_color_model` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_color_unknown_not_repeated` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_cross_product_color_concurrency_uses_executor_limits_and_dependencies` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_default_cli_read_only` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_downstream_diagnostic_does_not_expose_exception_message` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_downstream_generated_titles_and_sizes_not_required` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_empty_export_never_completed` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_cross_day_retry_reuses_original_date_without_rewrite` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_date_conflict_not_hidden_by_matching_root_file` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_different_content_never_overwritten` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_legacy_root_file_reused_without_migration` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_only_reuses_valid_calendar_date_directories` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_rejects_symlink_paths` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_export_uses_beijing_first_save_date_and_preserves_bytes` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_frozen_ready_members_reused_without_prepare` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_hard_exit_successful_products_rebuilds_waiting_without_resubmission` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_independent_rule_keeps_old_unknown_and_skips_model` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_legacy_unknown_receipt_never_resubmitted_with_new_scope` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_logical_batch_limit_before_prepare` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_missing_business_field_no_network` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_missing_slot_no_submit` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_omitted_whole_source_color_blocked` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_partial_image_failure_never_submits` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_price_from_existing_spu_contract_not_fabricated` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_product_failure_drains_other_product_tasks` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_product_success_progress_failure_retains_original_waiting_identity` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_reconcile_missing_intent_never_prepares_images` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_trimmed_size_or_missing_measurement_blocked` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_two_colors_three_images_full_flow` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_unknown_only_resume` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_unready_template_no_paid_actions` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.RunnerTests.test_waiting_resume_only_polls_and_exports_without_products_post` | ok | ok | ok | ok | 相同 |
| `test_delivery_runner.SourceColorRuleTests.test_explicit_aliases_without_inventing_dark_blue` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_bounded_merge_and_concurrent_ack` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_broken_association_does_not_fall_back_to_api_summary` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_budget_defaults_and_shard_validation` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_capacity_and_shards_fail_closed` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_capacity_shards_persist_and_update_original_table` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_cli_watch_uses_sync_lock_without_analysis` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_drain_scopes_batch_finishes_products_then_history` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_event_readback_failure_and_unknown_dedupe` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_events_cross_shard_unknown_create_deduplicates` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_existing_database_route_schema_migration` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_explicit_shards_and_readback_failure_keep_outbox` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_failure_keeps_queue_and_unknown_create_deduplicates` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_legacy_routes_migrate_without_replacement` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_manual_fields_unchanged_on_update` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_missing_size_evidence_preserves_existing_columns_and_generation` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_multibatch_readback_and_capacity_boundaries` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_old_batch_sync_uses_current_product_snapshot` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_raw_size_evidence_joins_skus_without_normalizing_or_filtering` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_readback_async_visibility_and_field_union` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_readback_missing_empty_field_is_not_acknowledged` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_readback_rejects_invalid_schema_and_preserves_text` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_real_readback_rejects_mismatch` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_receipt_budget_blocks_ndjson_reserve_before_remote_call` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_receipt_budget_counts_all_formats_across_instances` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_receipt_budget_excludes_and_retains_database_backups` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_receipts_retained_unique_and_never_unlinked` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_retry_cannot_read_retained_old_output` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_size_backfill_dry_run_scoped_and_idempotent` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_size_schema_additive_and_unknown_result_not_repeated` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_terminal_priority_and_oldest_fairness` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_unknown_invisible_table_not_created_again_after_restart` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_unknown_table_creation_recovers_by_name` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_wal_and_independent_lock` | ok | ok | ok | ok | 相同 |
| `test_feishu_incremental.IncrementalTests.test_watch_full_and_tail_timer` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.GuardTests.test_failure_limit_stops_claims_and_success_resets` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.GuardTests.test_non_sku_failure_does_not_change_guard` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_deferred_tasks_do_not_block_safe_pending` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_missing_id_blocks_without_network` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_nonterminal_failure_preserves_running` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_original_remote_id_gets_terminal_failure_no_post` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_risk_stops_before_pending_execution` | ok | ok | ok | ok | 相同 |
| `test_guarded_resume.ReconcileTests.test_temporary_failure_continues_other_original_ids` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_cli_default_summary_and_explicit_verbose` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_configuration_can_unblock_without_new_paid_identity` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_frozen_retained_colors_identity_read_only_and_batches` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_missing_color_image_never_falls_back_to_main_image` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_missing_configuration_and_no_false_success` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_prompt_version_changes_identity` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_require_rule_version_rejects_old_candidates` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_retry_derivatives_do_not_pollute_original_manifest` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_reuse_existing_noncanonical_slots_and_filter_fifty` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_reuse_preserves_unknown_and_rejects_missing_slot_sku_or_dependency_changes` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_reuse_rejects_changed_sizes_or_duplicate_source_slot` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_reuse_scans_existing_slots_once_before_writes_for_multiple_colors` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_source_cannot_be_state_database` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_unknown_generation_and_upload_are_independent` | ok | ok | ok | ok | 相同 |
| `test_image_delivery.ImageDeliveryTests.test_v4_filtered_skus_sizes_flow_to_freeze_and_manifest` | ok | ok | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_async_202_not_claimed_supported` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_color_http_protocol_and_conflict_blocking` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_color_mapping_blocked_instead_of_merging` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_color_uses_existing_vision_chat_config_without_image_key` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_concurrent_same_task_submits_once` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_configuration_no_fixed_concurrency_cap` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_content_and_pixel_limits` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_download_failure_preserves_submitted_receipt` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_explicit_imagehost_sku_preserves_frozen_product_identity` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_gemini_protocol` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_generation_resume_after_restart_has_zero_post` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_generation_write_confirmation_is_persistent_without_probe_deletion` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_invalid_explicit_imagehost_sku_blocks_before_network` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_invalid_image_before_submission` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_missing_request_id_stays_unknown` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_parent_dependency_uses_generated_image` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_preexisting_artifact_blocks_before_unknown` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_real_host_contract_success` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_receipt_refuses_different_overwrite` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_reconcile_missing_upload_uses_list_and_original_id_only` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_resume_upload_auth_failure_does_not_upload_or_retry` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_resume_upload_login_me_once_for_concurrent_tasks` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_success_and_no_regeneration` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_timeout_unknown_and_redacted_no_resend` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_unknown_without_receipt_cannot_resume` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_upload_failure_does_not_regenerate_or_resubmit` | — | — | ok | ok | 相同 |
| `test_image_executor.ExecutorTests.test_upload_resume_after_restart_has_zero_post` | — | — | ok | ok | 相同 |
| `test_image_executor.TransportHeaderTests.test_real_transport_sets_application_user_agent_without_mutating_headers` | — | — | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_blocked_source_not_bypassed` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_cli_defaults_to_project_env_without_global_config` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_env_duplicate_last_value_preserves_system_empty_and_comments` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_prepare_keeps_provenance_and_only_one_task` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_project_env_does_not_overwrite_existing_environment` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_runtime_rejects_invalid_host_addresses` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_runtime_rejects_missing_host_configuration` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_runtime_uses_project_configuration_without_reading_files` | ok | ok | ok | ok | 相同 |
| `test_image_smoke.SmokeTests.test_single_post_and_response_whitelist` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_all_26_exact_and_order_independent` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_cli_preserves_inputs_refuses_output_overwrite` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_duplicates_missing_column_floats_rejected` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_every_table_payload_or_unknown_change_fails` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_frozen_body_whitespace_not_normalized` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_instance_inventory_and_empty_table_preserved` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_inventory_version_multinstance_and_compound_keys` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_rollback_never_authorizes_production_and_detects_lost_delta` | ok | ok | ok | ok | 相同 |
| `test_migration_audit.MigrationAuditTests.test_same_count_different_ids_and_types_detected` | ok | ok | ok | ok | 相同 |
| `test_number_snapshot.NumberSnapshotTests.test_duplicate_and_missing_field_rejected` | ok | ok | — | — | 相同 |
| `test_number_snapshot.NumberSnapshotTests.test_exact_raw_fields_reorder_and_changed_number` | ok | ok | — | — | 相同 |
| `test_number_snapshot.NumberSnapshotTests.test_reorder_and_cli_errors` | ok | ok | — | — | 相同 |
| `test_password_file_preflight.PasswordAclTests.test_missing_or_malformed_evidence_fails_closed` | ok | ok | ok | ok | 相同 |
| `test_password_file_preflight.PasswordAclTests.test_observed_child_generic_read_acls_refuse` | ok | ok | ok | ok | 相同 |
| `test_password_file_preflight.PasswordAclTests.test_trusted_metadata_is_not_execution_authorization` | ok | ok | ok | ok | 相同 |
| `test_password_file_preflight.PasswordAclTests.test_unknown_owner_reparse_marker_fail_closed` | ok | ok | ok | ok | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_finish_status_precedence_and_missing_noop` | ok | ok | — | — | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_instance_scope_covers_get_insert_update` | ok | ok | — | — | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_json_start_strict_finish_legacy_nan_and_invalid_input` | ok | ok | — | — | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_lazy_bounded_engine_and_transaction_settings` | ok | ok | — | — | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_migration_offline_separate_schema_no_cascade` | ok | ok | — | — | 相同 |
| `test_pg_backup_receipt.BackupReceiptTests.test_start_raw_decoded_duplicate_contract` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_cas_rejects_each_concurrent_change` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_engine_is_lazy_bounded_and_transactions_have_timeouts` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_finish_legacy_unconditional_semantics` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_migration_is_separate_and_reversible_offline` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_reconcile_equivalence_with_null_and_nonnull_evidence` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_reserve_equivalence_and_identity` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_unknown_reserve_is_not_new_intent_or_retry` | ok | ok | — | — | 相同 |
| `test_pg_delivery_receipt.ReceiptTests.test_validation_before_transaction` | ok | ok | — | — | 相同 |
| `test_pg_live_gate.LiveGateTests.test_absence_rejects_existing_schema_or_version` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_ambient_guard_precedes_injected_provider` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_ambient_pg_names_rejected_before_prompt_or_engine` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_cleanup_guard_requires_exact_marker_and_owner` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_cleanup_rejects_unowned_business_revision` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_default_and_explicit_plan_do_not_import_connect_or_prompt` | ok | ok | ok | ok | 相同 |
| `test_pg_live_gate.LiveGateTests.test_direct_execute_unapproved_does_not_connect` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_each_missing_or_wrong_authorization_field_blocks_execution` | ok | ok | ok | ok | 相同 |
| `test_pg_live_gate.LiveGateTests.test_execute_only_passes_exact_gate_and_redacts_driver_error` | ok | ok | ok | ok | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_rejects_privileged_roles_and_wrong_database` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (accepted_version='160000')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (accepted_version='160006')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (accepted_version='180000')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (accepted_version='180007')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (rejected_version='150999')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (rejected_version='170000')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (rejected_version='170007')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (rejected_version='190000')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp (rejected_version='190007')` | — | — | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_migration_uses_existing_online_script_and_injected_config` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_password_is_secure_prompt_only_and_empty_rejected` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_plan_never_requests_injected_credentials` | ok | ok | ok | ok | 相同 |
| `test_pg_live_gate.LiveGateTests.test_provider_exceptions_are_redacted_for_direct_and_cli_callers` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_provider_is_not_called_until_every_authorization_field_passes` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_provider_receives_exact_roles_without_prompt_or_persistence` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_provider_rejects_invalid_roles_and_passwords_without_repr` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_live_gate.LiveGateTests.test_unknown_arguments_and_conflicting_modes_are_redacted` | ok | ok | ok | ok | 相同 |
| `test_pg_live_gate.LiveGateTests.test_url_validation_rejects_arbitrary_target_and_settings` | ok | ok | ERROR | ERROR | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_actual_migration_upgrade_downgrade_offline` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_allocate_beijing_legacy_output_and_no_update` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_changed_evidence_rolls_back` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_collision_retry_and_exhaustion` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_constructor_no_io_scope_required_and_bounded_pool` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_distinct_scope_used_for_same_source_and_number` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_import_conflict_rolls_back_all_prior_inserts` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_import_preserves_raw_text_and_export_omits_scope` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_invalid_snapshot_and_duplicate_preflight_no_io` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_invalid_suffix_rolls_back` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_lock_hash_stable_and_scope_separated` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_same_evidence_returns_frozen_row_without_suffix` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_scoped_text_schema` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_snapshot_bounds_fail_closed` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_store_timeout_rejects_non_integer_without_io` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_timeout_rejects_non_integer_before_engine_creation` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_write_budgets_and_identity_validation` | ERROR | ERROR | SKIP | SKIP | 相同 |
| `test_pg_product_number.PgProductNumberTests.test_writer_engine_lazy_explicit_configuration` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.OfflineMigrationTests.test_missing_explicit_url_fails_closed` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.OfflineMigrationTests.test_offline_revision_emits_pg_sql_without_connection` | — | — | SKIP | SKIP | 相同 |
| `test_pg_read.OfflineMigrationTests.test_offline_revision_emits_pg_sql_without_connection (revision='head')` | ERROR | ERROR | — | — | 相同 |
| `test_pg_read.PgCompileTests.test_all_batches_does_not_remove_tenant_scope` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_batch_counts_frozen_tasks_not_current_product_generation` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_batch_permission_denied_without_connection` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_deny_empty_scope_and_empty_batches` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_detail_is_scoped_and_ambiguous_ids_fail_closed` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_exact_tuple_and_batch_scope` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_export_enforces_permission_limit_and_snapshot` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_filter_values_bound_and_wildcards_escaped` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_list_count_rows_share_snapshot_and_predicate` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_reject_non_pg_and_bad_pool_bounds_before_driver_load` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_repository_timeout_rejects_non_integer_without_io` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_schema_is_pg_ddl_and_has_composite_foreign_keys` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_snapshot_sets_read_only_and_timeout` | ok | ok | SKIP | SKIP | 相同 |
| `test_pg_read.PgCompileTests.test_timeout_rejects_non_integer_before_engine_creation` | ok | ok | SKIP | SKIP | 相同 |
| `test_product_number.ProductNumberTests.test_category_and_price` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_product_number.ProductNumberTests.test_collision_retries` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_product_number.ProductNumberTests.test_persistent_retry_and_beijing_date` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `test_reassess.ReassessTests.test_authorized_exact_members_cross_batches_are_atomic_and_idempotent` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_authorized_members_reject_drift_exclusions_and_missing_evidence_atomically` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_authorized_members_require_explicit_identity_and_unique_members` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_authorized_replay_after_local_execution_never_creates_another_generation` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_candidate_explicit_current_source_and_immutable_success` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_candidate_without_successful_sku_is_not_reassessed` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_failed_business_only_not_failed_sku` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_local_execution_requires_reassessment_batch` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_local_execution_reuses_valid_title_category_without_model` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_local_v4_filters_reused_sku_without_changing_original_evidence` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_reassessment_never_submits_sku` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_recover_scoped` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_rejects_unbounded_or_terminal_states` | ok | ok | ok | ok | 相同 |
| `test_reassess.ReassessTests.test_reuses_immutable_success_and_provenance` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_exact_allowlist_preserves_history_checkpoint_and_attempts` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_invalid_inputs_and_mismatches_leave_everything_unchanged` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_later_allowlist_mismatch_rolls_back_entire_request` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_lock_conflict_is_not_bypassed` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_mid_transaction_error_rolls_back_tasks_products_events_and_outbox` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_rejects_old_generation_missing_checkpoint_and_nonconnection` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_resumed_handler_gets_same_remote_id_and_never_posts` | ok | ok | ok | ok | 相同 |
| `test_recovery.RecoveryTests.test_successful_original_task_is_immutable` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_ambient_pg_settings_are_refused_without_commands` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_canonical_digest_matches_contract_and_ignores_old_digest` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_default_is_noop` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_existing_cluster_is_refused_without_commands` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_existing_output_is_preserved` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_existing_result_is_preserved` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_fresh_port_never_accepts_5432_or_reserved_peer` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_http_result_roundtrip` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_http_uses_loopback_and_never_echoes_token` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_principals_explicit_and_tenant_scoped` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_worker_rejects_default_port_and_foreign_directory` | ok | ok | ok | ok | 相同 |
| `test_service_pg_live_harness.HarnessSafetyTests.test_wrong_interpreter_is_refused` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_default_never_shifts_and_preserves_source_aliases` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_explicit_shift_mapping_and_provenance` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_inconsistent_colors_rejected_without_intersection` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_invalid_policy_and_missing_colors` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_real_upstream_sequences` | ok | ok | ok | ok | 相同 |
| `test_size_mapping.SizeMappingTests.test_rejects_unknown_nonstandard_and_many_to_one` | ok | ok | ok | ok | 相同 |
| `test_task_pg_cluster.TaskClusterGateTests.test_known_unsupported_bootstrap_stops_before_any_side_effect` | ok | ok | ok | ok | 相同 |
| `test_task_tmp_acl_plan.TmpAclPlanTests.test_single_scoped_mutation_preserves_host_entries_by_construction` | ok | ok | ok | ok | 相同 |
| `test_temu_service.TemuContractTests.test_actual_metadata_is_opaque_and_unicode_preserved` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_original_catalog_result_contract_remains_valid` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_receipt_is_not_platform_identity` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_reordered_json_has_same_canonical_form` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_schema_preserves_original_activation_foreign_key` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_snapshot_roundtrip_with_float_metadata_and_optional_source` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_source_generation_is_positive_integer` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_temu_import_does_not_pollute_legacy_metadata` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuContractTests.test_unknown_platform_status_is_not_a_generated_snapshot` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_ambient_pg_configuration_refused` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_cli_dispatches_only_explicit_modes` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_cross_occupied_port_refused_without_files_or_processes` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_cross_window_is_bounded` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_default_does_not_execute` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_existing_cluster_or_output_refused_before_mutation` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_principals_do_not_mutate_old_harness_configuration` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_run_paths_are_disjoint_and_cannot_escape` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_url_is_explicit_loopback_nondefault_without_discovery` | ok | ok | — | — | 相同 |
| `test_temu_service.TemuHarnessSafetyTests.test_wrong_interpreter_refused` | ok | ok | — | — | 相同 |
| `test_text_business_rules.SizeTests.test_categories` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.SizeTests.test_letter_remarks` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.SizeTests.test_unsupported_sizes` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.SizeTests.test_warm_matrix` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_all_fleece_excluded` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_category_never_blank_even_excluded` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_category_uses_title_after_warm_filter` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_color_size_normalization_and_mismatch` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_exact_dimension_names_without_roles` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_full_evidence_persists_and_summary_stays_light` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_incomplete_spec_fallback` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_invalid_model_response_fallback` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_original_unsupported_not_erased_by_warm_filter` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_size_decisions` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_spec_text_and_raw_preservation` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_title_fallback_no_images` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_unresolved_sizes_have_distinct_reason` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_unverifiable_color_and_associations_excluded` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_v4_boundary_and_no_shift` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_warm_and_outside_have_both_trace_reasons` | ok | ok | ok | ok | 相同 |
| `test_text_business_rules.StageTests.test_warm_filter_changes_actual_color_sizes` | ok | ok | ok | ok | 相同 |
| `unittest.loader._FailedTest.test_frontend_redesign` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_image_executor` | ERROR | ERROR | — | — | 相同 |
| `unittest.loader._FailedTest.test_number_snapshot` | — | — | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_pg_backup_receipt` | — | — | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_pg_delivery_receipt` | — | — | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_read_bridge` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_read_form` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_read_http` | ERROR | ERROR | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_temu_service` | — | — | ERROR | ERROR | 相同 |
| `unittest.loader._FailedTest.test_web_read` | ERROR | ERROR | ERROR | ERROR | 相同 |
