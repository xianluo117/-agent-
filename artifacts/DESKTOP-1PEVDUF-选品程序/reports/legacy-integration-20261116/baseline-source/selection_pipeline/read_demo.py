"""Synthetic fixtures only. Not a persistence adapter or production authentication."""
from .query_contracts import BatchProgress, Product, ProductPage


class DemoRepository:
    def __init__(self):
        self.products = tuple(Product(str(i), 'demo-org', 'demo-shop',
            '<script>alert(1)</script>' if i == 1 else ('=SUM(1,2)' if i == 2 else f'Synthetic {i}'),
            'jeans' if i % 2 else 'shirts', 'unknown' if i == 1 else 'succeeded',
            1, '2026-01-01T00:00:00+00:00') for i in range(1, 31)) + (
                Product('private', 'other-org', 'other-shop', 'Hidden', 'jeans', 'blocked', 2,
                        '2026-01-01T00:00:00+00:00'),)

    def _rows(self, principal, query=None):
        if principal.batches is not None and 'demo-batch' not in principal.batches:
            return []
        rows = [p for p in self.products if (p.org_id, p.shop_id) in principal.scopes]
        if query:
            if query.batch_id and query.batch_id != 'demo-batch':
                return []
            rows = [p for p in rows if (not query.q or query.q.lower() in p.title.lower())
                    and (not query.category or p.category == query.category)
                    and (not query.status or p.status == query.status)]
            rows.sort(key=lambda p: (getattr(p, query.sort), p.id))
        return rows

    def list_products(self, principal, query):
        rows = self._rows(principal, query)
        offset = (query.page - 1) * query.page_size
        return ProductPage(tuple(rows[offset:offset + query.page_size]), len(rows))

    def get_product(self, principal, product_id):
        return next((p for p in self._rows(principal) if p.id == product_id), None)

    def export_products(self, principal, query, limit):
        return tuple(self._rows(principal, query)[:limit + 1])

    def batch_progress(self, principal, batch_id):
        rows = self._rows(principal)
        if batch_id != 'demo-batch' or not rows:
            return None
        states = {}
        for p in rows:
            states[p.status] = states.get(p.status, 0) + 1
        return BatchProgress(batch_id, len(rows), len(rows), states)
