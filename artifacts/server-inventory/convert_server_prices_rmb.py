from pathlib import Path
from copy import copy
from decimal import Decimal, ROUND_HALF_UP
from openpyxl import load_workbook
from openpyxl.worksheet.table import TableColumn
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

root = Path(__file__).resolve().parent
source = root / '服务器资源与分配表.xlsx'
out = root / '服务器资源与分配表_人民币版.xlsx'
wb = load_workbook(source)
ws = wb['服务器清单']
original_rows = list(ws.values)
original_other_sheets = {s.title:list(s.values) for s in wb if s.title != ws.title}
original_count = ws.max_column
cols = {c.value:c.column for c in ws[1]}
rates = {'CNY':Decimal('1'), 'USD':Decimal('6.6667'), 'EUR':Decimal('7.328')}
new_headers = ['换算汇率（RMB/原币）','报价金额（RMB）','折合月均租金（RMB）','全年租金（RMB）','汇率日期']
for offset, text in enumerate(new_headers,1):
    cell = ws.cell(1, original_count+offset, text)
    cell._style = copy(ws.cell(1,cols['报价金额'])._style)
    ws.column_dimensions[cell.column_letter].width = 25

def money(value):
    return float(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

expected = {}
for row in range(2,ws.max_row+1):
    currency = ws.cell(row,cols['币种']).value
    rate = rates[currency]
    quote = ws.cell(row,cols['报价金额']).value
    mode = ws.cell(row,cols['计费方式']).value
    yearly = ws.cell(row,cols['全年租金']).value
    monthly = ws.cell(row,cols['折合月均租金']).value
    quote_rmb = money(Decimal(str(quote))*rate) if quote is not None else None
    annual_rmb = money(Decimal(str(yearly))*rate) if yearly is not None else None
    if mode.startswith('年付') and quote is not None:
        monthly_rmb = money(Decimal(str(quote))*rate/Decimal('12'))
    else:
        monthly_rmb = money(Decimal(str(monthly))*rate) if monthly is not None else None
    values = [float(rate),quote_rmb,monthly_rmb,annual_rmb,'2026-11-19' if currency != 'CNY' else '无需换汇']
    expected[row] = values
    for offset,value in enumerate(values,1):
        cell = ws.cell(row,original_count+offset,value)
        cell._style = copy(ws.cell(row,cols['报价金额'])._style)
        cell.alignment = Alignment(vertical='top',wrap_text=True)
        cell.number_format = '0.0000' if offset == 1 else ('"¥"#,##0.00' if offset in (2,3,4) else 'General')

table = ws.tables['ServerInventory']
table.ref = f'A1:{get_column_letter(ws.max_column)}{ws.max_row}'
for idx,text in enumerate(new_headers,original_count+1):
    table.tableColumns.append(TableColumn(id=idx,name=text))
if table.autoFilter:
    table.autoFilter.ref = table.ref
ws.print_area = ws.dimensions
notes = wb['口径与现有负载']
for row in notes.iter_rows(min_row=2):
    if row[1].value == '币种':
        row[2].value = '保留CNY人民币、USD美元、EUR欧元原报价；人民币换算见清单新增列。参考汇率日期2026-11-19：1 USD=6.6667 CNY；1 EUR=7.328 CNY。不是支付结算价。'
    elif row[1].value == '本地购机':
        row[2].value = '保留当前源表的S02预算报价3500元、S03整机报价1800元；购机金额仅计入人民币报价列，不记入月租或全年租金。均不含长期电费/网络/维修。'
notes.append(['换算口径','人民币精度','人民币金额按小数点后2位四舍五入；年付月均按原始年费×汇率÷12计算，避免使用已舍入的原币月均。原表信息及服务分配内容保留。'])
for c in notes[notes.max_row]:
    c._style = copy(notes.cell(notes.max_row-1,c.column)._style)
notes.row_dimensions[notes.max_row].height = 46
notes.tables['InventoryNotes'].ref = notes.dimensions
if notes.tables['InventoryNotes'].autoFilter:
    notes.tables['InventoryNotes'].autoFilter.ref = notes.dimensions
notes.print_area = notes.dimensions
fx = wb.create_sheet('汇率说明')
for row in [
    ['币种','1单位原币折人民币','汇率日期','来源/说明'],
    ['CNY',1,'无需换汇','人民币原价，未换算'],
    ['USD',6.6667,'2026-11-19','https://api.frankfurter.dev/v1/latest?base=USD&symbols=CNY'],
    ['EUR',7.328,'2026-11-19','https://api.frankfurter.dev/v1/latest?base=EUR&symbols=CNY,USD'],
    ['查询日期','2026-11-20','Asia/Shanghai','Frankfurter提供的ECB参考汇率；返回最新可用日期为2026-11-19。'],
    ['使用限制','预算参考，非结算价',None,'未计银行卡/支付平台汇差、手续费、税费；不自动更新。'],
    ['保留原表','不覆盖原文件',None,'原币报价、用户补充的机房位置、硬盘及价格、服务分配内容均保留。'],
]:
    fx.append(row)
fx.freeze_panes = 'A2'
fx.auto_filter.ref = 'A1:D4'
for col,width in zip('ABCD',[20,30,22,105]): fx.column_dimensions[col].width = width
for row in fx:
    for c in row:
        c.font = Font(name='Microsoft YaHei',size=10)
        c.alignment = Alignment(vertical='top',wrap_text=True)
    fx.row_dimensions[row[0].row].height = 44
for c in fx[1]:
    c.font = Font(name='Microsoft YaHei',bold=True,color='FFFFFF')
    c.fill = PatternFill('solid',fgColor='17365D')
for r in (2,3,4): fx.cell(r,2).number_format = '0.0000'
wb.save(out)
check = load_workbook(out)
s = check['服务器清单']
for r,orig in enumerate(original_rows,1):
    assert tuple(s.cell(r,c).value for c in range(1,original_count+1)) == orig
for r,values in expected.items():
    assert [s.cell(r,original_count+i).value for i in range(1,6)] == values
for title,values in original_other_sheets.items():
    if title != '口径与现有负载': assert list(check[title].values) == values
assert s['V5'].value == 400.00
assert s['V10'].value == 158.77
assert s['W10'].value == 1905.28
assert s['U3'].value == 3500
assert s.max_row == 13 and s.max_column == 24
assert len(s.tables['ServerInventory'].tableColumns) == 24
assert s.tables['ServerInventory'].ref == 'A1:X13'
print('PASS: 12 rows converted; original values and allocation sheet preserved; rates and RMB amounts verified.')
print(out.name.encode('unicode_escape').decode())
for r in range(2,14): print(s.cell(r,1).value, expected[r][1:4])
