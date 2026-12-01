# C-linux 连接配置有限核实（2026-11-16）

- 用户提供Linux项目根：`/www/wwwroot/temuproductanlay`；未在服务器验证。
- 飞书“多机 Agent 机器与工作区登记”revision154：机器简表没有C-linux，工作区简表没有该Linux项目登记。
- 检查本机已知模板：`artifacts/C-linux-temu自店铺ERP系统/connection/C-linux.ssh-config.example`。HostName和User仍是占位符。
- 检查A机器实际OpenSSH配置：`C:\Users\EDlingdon\.ssh\config`。只输出Host/HostName/Port/User，未发现c-linux段。
- `ssh.exe -G c-linux`解析出hostname=c-linux/user=edlingdon/port=22，是无目标段的默认回退，不能据此认为服务器配置已生效。
- 未连接Linux、未扫描地址、未读取或输出密码/私钥/其他秘密。
- 需用户给出已编辑配置文件的准确路径及所在机器，或把Host段配置到实际发起连接机器的OpenSSH config；密码保留交互输入，不写入项目/飞书/聊天。
- SSH未建立；Linux进程未启动；Linux Harness未启动；生产业务未访问。

此目录的C-linux是用户指定逻辑名，真实hostname尚未知；核实后正式归档到实际主机项目镜像目录。
