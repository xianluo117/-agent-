# SQLite read-only acceptance probe

- Attempt: `sqlite-readonly-probe-20261117T0300Z`
- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Source: `D:\TemuData\manual-backup\temu-analytics.sqlite`
- Temporary copy: `artifacts\temp-sqlite-probe-20261117\temu-analytics.sqlite`
- Scope: database-only temporary copy; no image files copied
- Production, credentials, source, ACL/profile/configuration, server start, commit, push, merge, and deploy: not performed

## Commands and lifecycle

1. Source pre-copy command: `Get-Item` and `Get-FileHash -Algorithm SHA256` on the exact source file — **exit 0**.
2. Copy command: `Copy-Item -LiteralPath D:\TemuData\manual-backup\temu-analytics.sqlite -Destination artifacts\temp-sqlite-probe-20261117\temu-analytics.sqlite` — **exit 0**.
3. Copy verification: `Get-Item` and `Get-FileHash -Algorithm SHA256` on the copy — **exit 0**, exact byte/hash match.
4. Python command: `py -3.12 -` with Python standard-library `sqlite3`, URI `file:///.../temu-analytics.sqlite?mode=ro`, `PRAGMA query_only=ON`, `PRAGMA integrity_check`, `PRAGMA foreign_key_check`, `sqlite_master` names, per-table `COUNT(*)`, and `schema_migrations` version selection — **exit 0**.
5. Post-query source/copy `Get-Item` and `Get-FileHash` — **exit 0**, exact byte/hash match.
6. Temporary database deletion — **exit 0**; `Test-Path` returned `False`.
7. Temporary sidecar cleanup — **exit 0**. SQLite created `temu-analytics.sqlite-shm` (32768 bytes) and `temu-analytics.sqlite-wal` (0 bytes) beside the temporary copy during the read-only URI operation; both were deleted. The temporary directory was then deleted and `Test-Path` returned `False`.

The SQLite connection used URI read-only mode and `PRAGMA query_only=ON`. No business rows, order values, credentials, images, or BLOB contents were selected or emitted. Only table/index names, counts, integrity status, and schema migration versions were retained below.

## Hash/byte preservation

| Object | Before | After | Result |
|---|---:|---:|---|
| Source bytes | `2449166336` | `2449166336` | unchanged |
| Source SHA256 | `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69` | same | unchanged |
| Copy bytes | `2449166336` | `2449166336` | unchanged during queries |
| Copy SHA256 | `92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69` | same | unchanged during queries |
| Source last write UTC | `2026-11-16T14:58:34.5579539Z` | `2026-11-16T14:58:34.5579539Z` | unchanged |

The source remained unchanged. The temporary database copy and its SQLite sidecars were removed after verification; no temporary probe files remain.

## Actual SQLite results

- `query_only`: `1`
- `integrity_check`: `ok`
- `foreign_key_check` violations: `0`
- First structural foreign-key errors: none
- Public table count: `91`
- Public index count: `112`
- `schema_migrations` columns: `version`, `applied_at`
- `schema_migrations` versions: `2026091601`, `2026110401`

### Public tables and counts

```text
alibaba1688_agent_task_notifications=0
alibaba1688_agent_tasks=345
alibaba1688_binding_activations=241
alibaba1688_binding_revisions=9909
alibaba1688_binding_submissions=149
alibaba1688_product_links=233
alibaba1688_purchase_order_batches=189
alibaba1688_purchase_order_group_items=2589
alibaba1688_purchase_order_groups=990
alibaba1688_purchase_preparation_batches=264
alibaba1688_purchase_preparation_items=4044
alibaba1688_purchase_preparation_sources=5045
alibaba1688_sku_bindings=4691
alibaba1688_sku_candidates=12650
alibaba1688_sku_catalog=7279
bitable_attachments=4019
bitable_batch_members=59362
bitable_batches=1176
bitable_fields=566
bitable_jobs=70952
bitable_leases=1
bitable_purchase_erp_stores=3
bitable_records=53156
bitable_state=70
bitable_tables=26
bitable_upload_usage=13
daily_metrics=11884
dingtalk_purchase_jobs=15
dingtalk_purchase_sheets=0
feishu_purchase_jobs=89
feishu_purchase_sheets=2
feishu_purchase_worker_lock=0
global_operation_audit=0
global_operation_records=0
image_assets=7368
image_download_targets=89936
image_download_tasks=7142
import_batches=1
import_replaced_metrics=15111
product_management_bindings=35373
product_management_purchase_links=235
product_management_records=2081
product_management_spu_links=2309
product_operation_audit=2
product_operation_records=2
products=2373
remote_image_tasks=137
schema_migrations=2
sessions=56
shop_settings=2
system_settings=18
temu_browser_events=4667
temu_declaring_approval_ledger=2888
temu_declaring_approval_tasks=16
temu_declaring_seen=928
temu_declaring_sku_prices=72407
temu_lifecycle_declaring_skc_current=1813
temu_lifecycle_declaring_sku_current=8792
temu_lifecycle_declaring_spu_current=486
temu_lifecycle_raw_responses=814
temu_lifecycle_skc_current=5045
temu_lifecycle_sku_current=22441
temu_lifecycle_spu_current=2163
temu_lifecycle_sync_batches=830
temu_shop_profiles=4
temu_shop_user_grants=31
temu_spu_limit_history=0
temu_spu_limit_state=585
traffic_raw_responses=956
traffic_sync_batches=204
user_settings=5
users=10
y2_inventory_cells=1360
y2_inventory_change_logs=6
y2_inventory_colors=268
y2_inventory_note_images=0
y2_inventory_product_codes=120
y2_inventory_product_spu_specs=1230
y2_inventory_product_spus=87
y2_inventory_products=112
zhihou_erp_accounts=1
zhihou_inbound_batches=14
zhihou_inbound_order_bindings=158
zhihou_inbound_rows=204
zhihou_inventory_adjustment_logs=0
zhihou_new_order_items=27013
zhihou_new_orders=25504
zhihou_order_sync_batches=439
zhihou_size_conversion_options=1
zhihou_stock_deduction_ledger=729
zhihou_stock_deduction_state=771
zhihou_stock_order_item_snapshots=1816
zhihou_stock_order_snapshots=1659
zhihou_stock_pick_allocations=0
zhihou_stock_pick_batches=0
zhihou_stock_pick_items=0
zhihou_sync_logs=1602
zhihou_sync_snapshot=1
```

### Public index names

```text
bitable_jobs_ready
idx_1688_submission_scope
idx_alibaba1688_bindings_active_sku
idx_alibaba1688_bindings_confirmed_temusku
idx_alibaba1688_bindings_global_record
idx_alibaba1688_bindings_lookup
idx_alibaba1688_bindings_supplier
idx_alibaba1688_bindings_temusku
idx_alibaba1688_candidates_sku
idx_alibaba1688_candidates_task
idx_alibaba1688_links_global_url
idx_alibaba1688_links_normalized_url
idx_alibaba1688_links_record
idx_alibaba1688_links_shop_status
idx_alibaba1688_order_items_source
idx_alibaba1688_protocol_queue
idx_alibaba1688_purchase_batches_shop
idx_alibaba1688_purchase_items_batch
idx_alibaba1688_purchase_order_batches_preparation
idx_alibaba1688_purchase_order_batches_shop_status
idx_alibaba1688_purchase_order_group_items_group
idx_alibaba1688_purchase_order_group_items_record
idx_alibaba1688_purchase_order_group_items_sku
idx_alibaba1688_purchase_order_groups_batch_status
idx_alibaba1688_purchase_order_groups_order_id
idx_alibaba1688_purchase_sources_batch
idx_alibaba1688_revisions_binding
idx_alibaba1688_sku_catalog_lookup
idx_alibaba1688_task_notifications_pending
idx_alibaba1688_task_notifications_task
idx_alibaba1688_tasks_fingerprint
idx_alibaba1688_tasks_global_status
idx_alibaba1688_tasks_link
idx_alibaba1688_tasks_status
idx_alibaba1688_tasks_supplier
idx_daily_metrics_date
idx_daily_metrics_impressions
idx_daily_metrics_orders
idx_daily_metrics_shop_date
idx_daily_metrics_shop_spu_date
idx_daily_metrics_spu_date
idx_declaring_approval_tasks_shop
idx_dingtalk_purchase_pending
idx_feishu_purchase_pending
idx_global_operations_date
idx_global_operations_shop_date
idx_image_download_targets_lookup
idx_image_download_targets_spu_lookup
idx_image_download_targets_task
idx_image_download_tasks_queue
idx_import_batches_date
idx_import_batches_shop_date
idx_product_management_bindings_link
idx_product_management_bindings_skc
idx_product_management_bindings_sku
idx_product_management_purchase_links_record
idx_product_management_records_shop_code
idx_product_management_records_shop_creator
idx_product_management_records_shop_updated
idx_product_management_spu_links_record
idx_product_management_spu_links_record_spu
idx_product_management_spu_links_spu
idx_product_operations_shop_spu_date
idx_product_operations_spu_date
idx_remote_image_tasks_batch
idx_remote_image_tasks_queue
idx_remote_image_tasks_shop_batch
idx_remote_image_tasks_spu_url
idx_replaced_metrics_batch
idx_sessions_expiry
idx_sessions_user
idx_temu_browser_events_shop_created
idx_temu_lifecycle_declaring_skc
idx_temu_lifecycle_declaring_sku
idx_temu_lifecycle_declaring_spu
idx_temu_lifecycle_skc_code
idx_temu_lifecycle_sku_code
idx_temu_lifecycle_spu_code
idx_temu_lifecycle_sync_shop_started
idx_temu_shop_user_grants_user
idx_temu_spu_limit_history
idx_traffic_sync_batches_shop_started
idx_y2_inventory_cells_sku
idx_y2_inventory_cells_sku_identity
idx_y2_inventory_colors_skc
idx_y2_inventory_logs_changed
idx_y2_inventory_note_images_product
idx_y2_inventory_product_code
idx_y2_inventory_product_codes_product
idx_y2_inventory_product_codes_value
idx_y2_inventory_product_record
idx_y2_inventory_product_spu_specs_cell
idx_y2_inventory_product_spu_specs_color
idx_y2_inventory_product_spus_product
idx_y2_inventory_product_spus_value
idx_zhihou_conversion_target
idx_zhihou_deduction_pick
idx_zhihou_inbound_rows_batch
idx_zhihou_inventory_adjustments_time
idx_zhihou_items_batch_sku
idx_zhihou_items_order
idx_zhihou_order_item_snapshot_target
idx_zhihou_orders_batch_order
idx_zhihou_pick_allocations_order_item
idx_zhihou_pick_items_inventory
idx_zhihou_pick_items_target
idx_zhihou_sync_logs_batch
idx_zhihou_sync_started
uq_alibaba1688_purchase_order_batches_prefix
uq_alibaba1688_sku_catalog_version
uq_alibaba1688_tasks_task_id
```

No index rows were queried.
