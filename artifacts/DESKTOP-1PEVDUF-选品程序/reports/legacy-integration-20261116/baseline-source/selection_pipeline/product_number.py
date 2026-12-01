"""本地持久货号分配，不修改远端商品身份。"""
import re
import secrets
import sqlite3
import string
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path


BEIJING = timezone(timedelta(hours=8))


def category_initials(category):
    from pypinyin import Style, lazy_pinyin

    leaf = category.split('>')[-1].strip()
    if not leaf:
        raise ValueError('最终末级类目不能为空')
    prefix = ''.join(lazy_pinyin(leaf, style=Style.FIRST_LETTER)).lower()
    if not re.fullmatch('[a-z]+', prefix):
        raise ValueError('末级类目不能转换为小写拼音首字母')
    return leaf, prefix


def price_text(value):
    price = Decimal(str(value))
    if not price.is_finite() or price <= 0:
        raise ValueError('采购价必须为有限正数')
    return format(price.normalize(), 'f')


class ProductNumberStore:
    def __init__(self, path):
        self.path = Path(path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('''CREATE TABLE IF NOT EXISTS product_numbers (
                source_key TEXT PRIMARY KEY, old_spu TEXT NOT NULL,
                category_leaf TEXT NOT NULL, category_prefix TEXT NOT NULL,
                max_purchase_price TEXT NOT NULL,
                number TEXT NOT NULL UNIQUE, assigned_at TEXT NOT NULL,
                export_date TEXT NOT NULL
            )''')

    def allocate(self, source_key, old_spu, category, max_purchase_price, *, now=None, suffix_factory=None):
        leaf, prefix = category_initials(category)
        price = price_text(max_purchase_price)
        now = (now or datetime.now(BEIJING)).astimezone(BEIJING)
        alphabet = string.ascii_uppercase + string.digits
        factory = suffix_factory or (lambda: ''.join(secrets.choice(alphabet) for _ in range(5)))
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            db.row_factory = sqlite3.Row
            db.execute('BEGIN IMMEDIATE')
            existing = db.execute('SELECT * FROM product_numbers WHERE source_key=?', (source_key,)).fetchone()
            if existing:
                if (existing['old_spu'], existing['category_leaf'], existing['max_purchase_price']) != (old_spu, leaf, price):
                    raise ValueError('既有编号证据与本次类目或价格不一致，禁止重新编号')
                return dict(existing)
            for _ in range(1000):
                suffix = factory()
                if not re.fullmatch('[A-Z0-9]{5}', suffix):
                    raise ValueError('随机后缀必须为5位大写字母数字')
                number = f'{prefix}{price}-Y{now:%Y%m%d}{suffix}'
                if db.execute('SELECT 1 FROM product_numbers WHERE number=?', (number,)).fetchone():
                    continue
                db.execute('INSERT INTO product_numbers VALUES (?,?,?,?,?,?,?,?)',
                           (source_key, old_spu, leaf, prefix, price, number, now.isoformat(), now.date().isoformat()))
                return dict(db.execute('SELECT * FROM product_numbers WHERE source_key=?', (source_key,)).fetchone())
            raise RuntimeError('货号碰撞重试次数耗尽')
