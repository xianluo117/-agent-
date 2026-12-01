from pathlib import Path
from datetime import date
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

root = Path(__file__).resolve().parent
out = root / '服务器资源与分配表.xlsx'
wb = Workbook()
ws = wb.active
ws.title = '服务器清单'
headers = ['服务器ID','状态','类型','CPU配置','CPU颗数','核心数（整机）','逻辑线程数（整机）','内存GB（约）','内存类型','磁盘配置','原始磁盘容量TB','网络端口','流量说明','位置','币种','计费方式','报价金额','折合月均租金','全年租金','信息确认与备注']
ws.append(headers)
rows = [
['S01','已有','远程服务器/实例','AMD EPYC 9275F；实例可见6个逻辑处理器',None,6,6,24,'待确认','/分区295.1GB；整盘及介质待确认',None,'待确认','待确认','待确认','CNY','年付（待确认）',600,50,600,'年费约600元，待账单确认；系统内存总量23.5GB。面板6核/6线程为系统呈现，非完整24核CPU，独享/共享情况待确认。'],
['S02','持有状态待确认','本地整机','Intel Core i5-13400',1,10,16,24,'待确认','待确认',None,'本地网络，待确认','待确认','本地，位置待确认','CNY','一次性购机（预算）',None,None,None,'6P+4E。购机粗预算3000–3500元，非核实成交价；电费及网络费用另计。'],
['S03','持有状态待确认','本地整机','Xeon E5-2696 v3（暂按单颗）',1,18,36,32,'DDR3（用户提供）','待确认',None,'本地网络，待确认','待确认','本地，位置待确认','CNY','一次性购机',1800,None,None,'1800元为用户提供整机报价；CPU数量、DDR3主板平台、硬盘及保修待确认；电费另计。'],
['S04','候选','租赁服务器','1× Xeon E5-2670 v3',1,12,24,64,'DDR4','1TB SSD',1,'1Gbps','流量额度待确认','待确认','USD','月付',60,60,720,'按最初截图记录；独享带宽、税费及安装费待确认。'],
['S05','候选','租赁服务器','1× Xeon E5-2699 v3',1,18,36,64,'DDR4','1TB SSD',1,'1Gbps','流量额度待确认','待确认','USD','月付',70,70,840,'按最初截图记录；独享带宽、税费及安装费待确认。'],
['S06','候选','租赁服务器','2× Xeon E5-2667 v4',2,16,32,128,'未注明','4×960GB SSD',3.84,'1Gbps','25TB IN+OUT；统计周期待确认','待确认','EUR','月付',90,90,1080,'双路，核心/线程已合计；磁盘为RAID前原始容量。'],
['S07','候选','租赁服务器','2× Xeon E5-2699 v3',2,36,72,128,'未注明','4×960GB SSD',3.84,'1Gbps','25TB IN+OUT；统计周期待确认','待确认','EUR','月付',110,110,1320,'双路，核心/线程已合计；磁盘为RAID前原始容量。'],
['S08','候选','租赁服务器','2× Xeon Platinum 8269CY',2,52,104,128,'未注明','4×960GB SSD',3.84,'1Gbps','25TB IN+OUT；统计周期待确认','待确认','EUR','月付',140,140,1680,'双路，核心/线程已合计；实例实测性能、供货配置待确认。'],
['S09','候选','租赁服务器','2× Xeon E5-2620 v3',2,12,24,32,'未注明','2×960GB SSD',1.92,'1Gbps','Unmetered*；公平使用及限速条款待确认','加拿大蒙特利尔','EUR','年付',260,round(260/12,2),260,'年付不是月付；磁盘为RAID前原始容量。'],
['S10','候选','租赁服务器','2× Xeon E5-2650 v3',2,20,40,32,'未注明','12×2TB SATA；介质待确认',24,'1Gbps','Unmetered*；公平使用及限速条款待确认','加拿大蒙特利尔','EUR','年付',312,26,312,'SATA仅为接口类型，未确认HDD/SSD；磁盘为RAID前原始容量。'],
['S11','候选','租赁服务器','2× Xeon E5-2620 v3',2,12,24,32,'未注明','4×8TB SATA；介质待确认',32,'1Gbps','Unmetered*；公平使用及限速条款待确认','加拿大蒙特利尔','EUR','年付',360,30,360,'SATA仅为接口类型，未确认HDD/SSD；磁盘为RAID前原始容量。'],
['S12','候选','租赁服务器','2× Xeon E5-2650 v3',2,20,40,32,'未注明','12×4TB SATA；介质待确认',48,'1Gbps','Unmetered*；公平使用及限速条款待确认','加拿大蒙特利尔','EUR','年付',540,45,540,'SATA仅为接口类型，未确认HDD/SSD；磁盘为RAID前原始容量。'],
]
for row in rows:
    ws.append(row)
for row in ws.iter_rows(min_row=2):
    for col in (11,17,18,19):
        row[col-1].number_format = '#,##0.00'

alloc = wb.create_sheet('服务分配待填写')
alloc.append(['服务器ID','资源状态','当前服务/项目','计划分配服务/用途','CPU预算（逻辑处理器）','内存预算GB','磁盘预算GB','部署状态','系统/运行环境','网络/公网访问要求','负责人/Agent','备份及容灾要求','连接信息引用（勿填秘密）','备注'])
for row in rows:
    alloc.append([row[0],row[1],None,None,None,None,None,'未登记',None,None,None,None,None,'仅为规划占位，非已授权部署。'])
validation = DataValidation(type='list', formula1='"未登记,规划中,待确认,已部署,停用"')
alloc.add_data_validation(validation)
validation.add('H2:H13')

notes = wb.create_sheet('口径与现有负载')
notes.append(['类别','项目','值/说明'])
for row in [
['资料口径','整理日期','2026-11-20；仅基于用户截图及对话，未连接或测试服务器。'],
['资源状态','已有与候选','仅S01明确已有；S02/S03持有状态待确认；S04–S12为候选，不能当作可用节点派发任务。'],
['费用口径','币种','CNY人民币、USD美元、EUR欧元；未做汇率换算，不跨币种直接求和。'],
['费用口径','折合月均与全年租金','仅用于租金比较，按报价静态换算、未计税费/安装费/附加费；年付月均不是可月付报价。'],
['费用口径','本地购机','S02预算未核实，报价金额留空；S03整机1800元，不含长期电费/网络/维修；购机金额不记入租金列。'],
['CPU口径','核心与线程','双路已汇总；混合架构核心不完全等价；线程不等于物理核心。未填写未经核实的双路跑分。'],
['CPU口径','S01虚拟化','型号中的24-Core为处理器型号信息，不能按整颗CPU可用资源分配。系统显示6核/6线程不证明独享6个物理核心。'],
['内存口径','S01容量','约24GB套餐口径；面板系统总量23.5GB，规划时以实际可用量和预留为准。'],
['磁盘口径','原始容量','TB按硬盘标称十进制容量记录，未扣除RAID、格式化及系统占用。S01仅知根分区，不填整盘容量。'],
['网络口径','端口与流量','1Gbps不等于独享或保证持续吞吐；25TB统计周期及Unmetered星号条款需确认。'],
['现有负载','S01 CPU使用率',0.07],
['现有负载','S01 内存已用GB',12.7],
['现有负载','S01 系统内存总量GB',23.5],
['现有负载','S01 /分区已用GB',155.3],
['现有负载','S01 /分区总量GB',295.1],
['现有负载','S01 快照限制','上述为单次截图，不代表高峰；不应把全部剩余量直接分配，需预留系统、缓存、备份和增长空间。'],
['分配要求','规划与执行','分配表为空白规划模板，不构成采购、远程执行、部署或服务变更授权。'],
['安全要求','凭据','不填写密码、私钥内容、Token或API Key；可填写SSH Alias、端口、账号、私钥路径或安全凭据引用。'],
['待补充','落地前确认','机器持有状态、CPU独享情况、系统、现有服务、峰值资源、SSH引用、网络连通、备份、RAID及保修。'],
]:
    notes.append(row)
notes['C12'].number_format = '0%'

for sheet, widths, name in [
    (ws,[14,20,18,47,12,18,22,17,25,40,21,23,48,24,12,25,16,20,18,78],'ServerInventory'),
    (alloc,[14,20,30,36,26,19,19,18,30,34,24,36,40,46],'AllocationPlan'),
    (notes,[20,28,110],'InventoryNotes')
]:
    sheet.freeze_panes = 'C2' if sheet != notes else 'B2'
    sheet.sheet_view.zoomScale = 85
    for i,width in enumerate(widths,1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    for cell in sheet[1]:
        cell.font = Font(name='Microsoft YaHei',bold=True,color='FFFFFF',size=11)
        cell.fill = PatternFill('solid',fgColor='17365D')
        cell.alignment = Alignment(vertical='center',wrap_text=True)
    sheet.row_dimensions[1].height = 34
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name='Microsoft YaHei',size=10)
            cell.alignment = Alignment(vertical='top',wrap_text=True)
        sheet.row_dimensions[row[0].row].height = 76 if sheet == ws else (52 if sheet == alloc else 46)
    tab = Table(displayName=name,ref=sheet.dimensions)
    tab.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2',showRowStripes=True)
    sheet.add_table(tab)
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.orientation = 'landscape'
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A3
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.print_title_rows = '1:1'
    sheet.print_options.horizontalCentered = True
    sheet.print_area = sheet.dimensions
ws['B2'].fill = PatternFill('solid',fgColor='C6EFCE')
wb.save(out)

check = load_workbook(out)
assert check.sheetnames == ['服务器清单','服务分配待填写','口径与现有负载']
s = check['服务器清单']
assert s.max_row == 13 and s.max_column == 20
assert [s.cell(r,1).value for r in range(2,14)] == [f'S{i:02}' for i in range(1,13)]
for ri, source in enumerate(rows,2):
    assert [s.cell(ri,ci).value for ci in range(1,21)] == source
assert s['R10'].value == 21.67
assert s['S2'].value == 600 and s['Q4'].value == 1800
assert s['G9'].value == 104
assert all(s.cell(r,c).data_type == 'n' for r,c in [(2,6),(2,8),(10,17)])
assert check['服务分配待填写'].max_row == 13
assert s.freeze_panes == 'C2' and len(s.tables) == 1
print(f'PASS: 12 servers, 3 sheets, values/types/filters/freeze panes checked.\n{out}')
