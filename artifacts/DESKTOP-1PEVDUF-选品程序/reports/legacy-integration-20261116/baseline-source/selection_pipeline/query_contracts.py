"""Version 1 read-only ports. No environment, database or remote I/O on import."""
from dataclasses import dataclass, field
from typing import Protocol

PUBLIC_FIELDS = frozenset({'id', 'title', 'category', 'status', 'generation', 'updated_at'})


@dataclass(frozen=True)
class Principal:
    subject: str
    scopes: frozenset[tuple[str, str]] = field(default_factory=frozenset)
    fields: frozenset[str] = field(default_factory=frozenset)
    can_export: bool = False
    # None means all batches in the granted org/shop pairs; empty means none.
    batches: frozenset[str] | None = field(default_factory=frozenset)


@dataclass(frozen=True)
class Product:
    id: str
    org_id: str
    shop_id: str
    title: str
    category: str
    status: str
    generation: int
    updated_at: str


@dataclass(frozen=True)
class ProductQuery:
    q: str = ''
    category: str = ''
    status: str = ''
    batch_id: str = ''
    page: int = 1
    page_size: int = 25
    sort: str = 'id'

    def __post_init__(self):
        if not 1 <= self.page <= 1000 or not 1 <= self.page_size <= 100:
            raise ValueError('invalid pagination')
        if self.sort not in ('id', 'title', 'updated_at'):
            raise ValueError('invalid sort')
        if any(len(x) > 120 for x in (self.q, self.category, self.status, self.batch_id)):
            raise ValueError('filter too long')


@dataclass(frozen=True)
class ProductPage:
    items: tuple[Product, ...]
    total: int


@dataclass(frozen=True)
class BatchProgress:
    batch_id: str
    products: int
    tasks: int
    states: dict[str, int]
    basis: str = 'frozen_batch_generations_v1'


class ReadRepository(Protocol):
    def list_products(self, principal: Principal, query: ProductQuery) -> ProductPage: ...
    def get_product(self, principal: Principal, product_id: str) -> Product | None: ...
    def batch_progress(self, principal: Principal, batch_id: str) -> BatchProgress | None: ...
    def export_products(self, principal: Principal, query: ProductQuery, limit: int) -> tuple[Product, ...]:
        """Single snapshot; return at most limit+1 rows so caller can reject overflow."""
        ...


def visible_product(product: Product, principal: Principal) -> dict:
    return {key: getattr(product, key) for key in sorted(principal.fields & PUBLIC_FIELDS)}
