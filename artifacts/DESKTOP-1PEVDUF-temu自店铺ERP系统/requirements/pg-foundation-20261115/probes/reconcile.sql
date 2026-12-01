-- Synthetic instance only. Never use default PG endpoint.
SELECT version(), current_database(), inet_server_addr(), inet_server_port();
SELECT b.organization_id,b.warehouse_id,b.item_id,b.on_hand,b.reserved,
 (SELECT coalesce(sum(delta_on_hand),0) FROM foundation.ledger l WHERE (l.organization_id,l.warehouse_id,l.item_id)=(b.organization_id,b.warehouse_id,b.item_id)) ledger_on_hand,
 (SELECT coalesce(sum(remaining),0) FROM foundation.reservation r WHERE (r.organization_id,r.warehouse_id,r.item_id)=(b.organization_id,b.warehouse_id,b.item_id)) active_reserved
FROM foundation.balance b ORDER BY item_id;
SELECT * FROM public.foundation_deployments;
SELECT status,count(*) FROM public.foundation_deployment_attempts GROUP BY status;
