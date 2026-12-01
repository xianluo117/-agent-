import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from selection_pipeline.product_number import ProductNumberStore, category_initials, price_text


class ProductNumberTests(unittest.TestCase):
    def test_category_and_price(self):
        self.assertEqual(category_initials('女装>女式牛仔长裤'), ('女式牛仔长裤', 'nsnzck'))
        self.assertEqual(category_initials('女式牛仔短裤')[1], 'nsnzdk')
        self.assertEqual(price_text('28.00'), '28')
        self.assertEqual(price_text('27.90'), '27.9')
        for value in ['NaN', 'Infinity', '-1', '0']:
            with self.assertRaises(ValueError):
                price_text(value)

    def test_persistent_retry_and_beijing_date(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'numbers.sqlite3'
            store = ProductNumberStore(path)
            instant = datetime(2026, 11, 13, 18, tzinfo=timezone.utc)
            first = store.allocate('1688:a', 'old-a', '女式牛仔长裤', '28', now=instant, suffix_factory=lambda: 'AB123')
            self.assertEqual(first['number'], 'nsnzck28-Y20261114AB123')
            retry = ProductNumberStore(path).allocate('1688:a', 'old-a', '女式牛仔长裤', '28.0', now=instant + timedelta(days=2), suffix_factory=lambda: self.fail('重试不应生成随机串'))
            self.assertEqual(first, retry)
            with self.assertRaises(ValueError):
                store.allocate('1688:a', 'old-a', '女式牛仔长裤', '29')

    def test_collision_retries(self):
        with tempfile.TemporaryDirectory() as directory:
            store = ProductNumberStore(Path(directory) / 'numbers.sqlite3')
            instant = datetime(2026, 11, 13, tzinfo=timezone.utc)
            store.allocate('a', 'a', '女式牛仔长裤', '28', now=instant, suffix_factory=lambda: 'AAAAA')
            suffixes = iter(['AAAAA', 'BBBBB'])
            second = store.allocate('b', 'b', '女式牛仔长裤', '28', now=instant, suffix_factory=lambda: next(suffixes))
            self.assertTrue(second['number'].endswith('BBBBB'))


if __name__ == '__main__':
    unittest.main()
