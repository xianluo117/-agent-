"""独立的模板适配与显式交付；导入不读取配置或执行 I/O。"""

from .adapter import (
    AutoexcelClient, AutoexcelSettings, Candidate, ProductContext, Requirements,
    Selection, model_selector, parse_selection, select_template,
)

from .delivery import AutoexcelDeliveryClient, DeliveryReceipt, ReceiptStore

__all__ = ['AutoexcelDeliveryClient', 'DeliveryReceipt', 'ReceiptStore', 'AutoexcelClient', 'AutoexcelSettings', 'Candidate', 'ProductContext',
           'Requirements', 'Selection', 'model_selector', 'parse_selection', 'select_template']
