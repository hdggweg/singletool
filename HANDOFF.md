# singletool 项目交接说明

更新时间：2026-12-29。当前代码版本：**`v2.2.4`**（见 `backend_api.py`）。

这是一个已能运行和打包的 Windows 本地桌面工具合集，当前架构为 **Python + PyWebView2（Edge Chromium）**。请在现有项目上继续维护，保留已完成的功能、用户指定图标和统一简约/磨砂风格。

## 1 接手入口与当前状态

- 项目根目录：`C:\Gminiai\tools`
- 主程序源码：`app.py`，入口为 `Workbench().mainloop()`（启动 PyWebView2 窗口加载 `ui/index.html`，绑定 `backend_api.WorkbenchApi`）。
- 前端界面：`ui/index.html`、`ui/app.js`、`ui/styles.css`。
- 当前交付程序：`dist/singletool.exe`（原名 `lzk的大作.exe`）。
- 主 EXE 的 SHA256：`38D73A935F68180B13E61275A59262344AEE11EB9FB0E897DCC5BF5903837A06`。
- 最新测试结果：`python -m unittest -q`：**113 项测试全部通过**。
- 注：仓库根目录仍保留部分旧版 CustomTkinter 时代的 UI 脚本、`preview-*.png` 和旧 `.spec` 文件，当前主入口 `app.py` 不再引用它们；`README.md` 部分内容仍为旧版说明，以本说明和当前代码为准。

**Git 状态注意：**不要执行会清除未跟踪文件的清理操作；如需清理旧版遗留文件，先与用户确认。

## 2 产品要求与约定

1. 软件名字固定为 **singletool**，窗口和 EXE 使用用户提供的史迪仔照片图标（`assets/app-icon.ico`）。
2. 界面支持 7 套统一风格主题，默认 **玻璃磨砂**，偏好保存在 `theme.json`：
   - `玻璃磨砂`、`暗夜磨砂`、`极简白`、`暖米白`、`青瓷绿`、`雾霭蓝`、`静谧黑`
3. 标题直接使用功能名称，避免无意义宣传标语。
4. 功能按 5 大类别组织；时间功能统一在“时间工具”内部切换。
5. 小窗口（最小 `480×380`）和不同 DPI 下可用，窗口标题栏随深/浅色主题同步 Windows 11 DWM。
6. 工具搜索、快捷键查询支持中文、拼音、首字母及模糊查找。侧栏顶部保留“最近访问”。
7. 应适用于其他 Windows 电脑，不绑定开发设备、固定 IP 或本机网络环境。国内服务与国外备用服务兼顾，失败明确回退。

## 3 已实现的工具（5 大分类 / 11 个页面）

| 分类 | 工具 | 页面 ID | 当前行为 |
| --- | --- | --- | --- |
| 系统工具 | 定时关机 | `shutdown_page` | 指定本地时刻或倒计时，精确到秒；预览并确认目标时间，支持取消。交给 Windows 执行，退出软件后计划仍有效。 |
| 系统工具 | 性能负载 | `perf_page` | 实时监控 CPU 总/分核负载与频率、内存与交换分区及硬件规格（类型/频率/插槽）、GPU 负载/显存/温度（兼容 Intel/AMD/NVIDIA）、温度传感器聚合、磁盘空间与读写速率、网络实时收发速率、进程列表（支持排序）、系统信息与电池状态、汇总文本。 |
| 系统工具 | 快捷键查询 | `shortcuts_page` | 内置 73 条 Windows 11 常用默认快捷键，支持分类、模糊搜索、拼音及复制；不会执行快捷键。 |
| 网络工具 | Hosts 管理 | `hosts_page` | 读取、编辑、恢复默认模板、保存前校验、清空、备份恢复、选择备份目录/文件。仅 `--hosts-worker` 提权；主界面普通权限运行。 |
| 网络工具 | 网络测速 | `speed_page` | 有流量上限的下载、上传及 HTTP 延迟测试（多档位），后台线程执行，支持取消与进度轮询。 |
| 网络工具 | 网络信息 | `network_info_page` | 公网 IPv4/IPv6、归属地、本地网卡地址、网关、DNS、MAC、DHCP、链路速率等；支持复制。 |
| 网络工具 | 网络诊断 | `diagnostic_page` | 对指定域名或 IP 执行 Ping、DNS 解析、TCP 端口连通性测试；后台执行，有超时和输入校验。 |
| 图片工具 | 图片工具箱 | `image_tools_page` | 批量 JPEG/PNG/WebP/ICO 转换、压缩和保持比例缩小，保留源文件，重名自动编号，默认输出至 `Pictures\singletool`。 |
| 图片工具 | 二维码工具 | `qr_page` | 本地生成中文文字/链接二维码并保存 PNG；选择图片识别二维码内容。 |
| 时间工具 | 时间工具 | `time_page` | 统一包含：动态指针时钟（支持切换城市）、世界时钟、秒表（分段）、倒计时（带提醒）、番茄钟；支持 SNTP 网络校时并回退电脑时间。 |
| 日常工具 | 随机抽奖 | `lottery_page` | 支持 **名单抽奖**（文本/CSV 导入）、**数字摇号**（稀疏抽样，可选补零）、**轮盘转盘**（支持带权重批量解析）；支持奖项预设、滚动预览与减速揭晓、排除已中奖开关、提示音、全屏舞台、跨模式历史记录汇总与导出。 |

## 4 核心模块地图

| 文件 | 职责 |
| --- | --- |
| `app.py` | 主入口：加载主题、创建 PyWebView2 窗口、Win32 DWM 深浅色标题栏与图标、退出保护桥接。 |
| `backend_api.py` | `WorkbenchApi`：`TOOLS` 注册表（11 项）、全功能线程安全后端接口、任务轮询、状态管理与文件/弹窗调用。 |
| `ui/index.html`、`ui/app.js`、`ui/styles.css` | WebView2 前端界面、交互状态机、主题变量与磨砂玻璃样式、全屏抽奖舞台。 |
| `theme.py` | 7 套主题色板与 `theme.json` 读写。 |
| `core.py` | Windows 关机命令、Hosts 校验与安全写入、备份目录设置、UAC 写入助手。 |
| `system_monitor.py` | 跨硬件 Windows 性能/温度/GPU/内存规格/磁盘/进程遥测采集。 |
| `search_utils.py`、`shortcuts.py` | 模糊搜索、拼音匹配、Windows 11 快捷键数据。 |
| `recent_tools.py` | 最近访问最多 5 项，去重置顶、清空和本地保存。 |
| `timing.py`、`pomodoro.py`、`network_clock.py` | 计时状态机、番茄钟状态机、只读 SNTP 校时与回退。 |
| `network_info.py`、`network_speed.py` | 网卡/公网 IP/归属地解析、后台 HTTP 测速。 |
| `utility_ops.py` | 网络诊断、图片处理（含高精度灰度/ICO 处理）和二维码生成/识别。 |
| `lottery.py` | 名单抽样、稀疏数字抽样、轮盘权重解析与 `RollingDraw` 状态机。 |
| `test_*.py` | 核心逻辑与后端接口单元测试，共 106 项。 |
| `assets/` | 图标资源（`app-icon.ico`、`app-icon.png` 等）。 |

## 5 启动与测试

在 PowerShell 中执行：

```powershell
Set-Location -LiteralPath 'C:\Gminiai\tools'
python app.py
python -m unittest -q
```

- 源码开发直接运行 `python app.py`。`启动lzk的大作.bat` 会优先打开 `dist/lzk的大作.exe`，修改源码后双击启动脚本可能仍看到旧 EXE。
- `python -m unittest -q` 当前 106 项全部通过（使用临时文件与模拟命令，不修改真实 Hosts 或安排真实关机）。

## 6 数据与外部服务

本地配置目录固定为 `%LOCALAPPDATA%\UtilityWorkbench`（历史兼容名称，不要随意更换）：

- `theme.json`：当前主题名称。
- `settings.json`：Hosts 备份目录（`backup_directory`）。
- `backups/`：默认 Hosts 原始字节备份。
- `recent-tools.json`：最近访问的工具标识。
- `hosts-*`：Hosts 写入助手的请求与结果暂存。

外部服务（保留校验与回退）：
- 网络时钟：`ntp.aliyun.com`、`ntp.tencent.com`、`time.cloudflare.com`（UDP 123）。
- 公网 IPv4 / IPv6 / 归属地：IPIP、`ip.3322.net`、`ddns.oray.com`、ipify、`6.ident.me`、`ipv6.icanhazip.com`、IP.SB、FreeIPAPI。
- 测速：`https://speed.cloudflare.com`。

## 7 关键不可回退细节

- **Hosts**：只有 `--hosts-worker <job>` 通过 UAC 提权；请求/结果/备份由普通用户预先创建；写入前校验原始字节并先备份；保留 ACL；失败自动尝试恢复并校验。
- **时钟与计时**：动态时钟和世界时钟共用同一 SNTP 来源，失败立即回退本机时间；秒表/倒计时/番茄钟使用单调时钟；仅校准软件显示，不修改 Windows 时间。
- **图片**：排他创建输出、不覆盖源文件、重名自动编号；16 位灰度 PNG/TIFF 保留精度，避免直接截断到 8 位；拒绝不支持的高位深格式。
- **退出保护**：Hosts 写入、网络诊断、图片处理、二维码任务进行中阻止退出；未保存 Hosts 或运行中计时器弹出确认。
