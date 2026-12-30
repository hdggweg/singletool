<p align="center">
  <img src="assets/app-icon.png" alt="singletool logo" width="96" height="96" />
</p>

<h1 align="center">singletool</h1>

<p align="center">
  <strong>简体中文</strong> &nbsp;|&nbsp; <a href="README.en.md">English</a>
</p>

<p align="center">
  <strong>一款清爽、开箱即用的 Windows / Linux 本地桌面效率工具合集</strong><br />
  <sub>Python 3.13 + PyWebView2 · 单文件免安装 Python · 5 大分类 / 11 项实用工具 · 7 套主题 · 9 种语言</sub>
</p>

<p align="center">
  <a href="https://github.com/hdggweg/singletool/releases/latest">
    <img src="https://img.shields.io/github/v/release/hdggweg/singletool?style=flat-square&label=Release&color=0062cc" alt="Latest Release" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20%7C%20Linux-0078D4?style=flat-square" alt="Windows & Linux" />
  <img src="https://img.shields.io/badge/Stack-Python%203.13%20%2B%20WebView2-1f4638?style=flat-square" alt="Python + WebView2" />
  <img src="https://img.shields.io/badge/Tests-115%20passed-177a63?style=flat-square" alt="Tests" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-5c7369?style=flat-square" alt="MIT License" />
  </a>
  <a href="CHANGELOG.md">
    <img src="https://img.shields.io/badge/Changelog-View-5c7369?style=flat-square" alt="Changelog" />
  </a>
</p>

---

## 界面预览

| 性能负载 · 玻璃磨砂 | 时间工具 · 毫秒级动态时钟 |
| :---: | :---: |
| ![性能负载 - 玻璃磨砂](docs/screenshots/perf-glass.png) | ![时间工具 - 毫秒级动态时钟](docs/screenshots/clock-ms.png) |

| 随机抽奖 · 轮盘模式 | 暗夜磨砂主题 |
| :---: | :---: |
| ![随机抽奖 - 轮盘模式](docs/screenshots/lottery-wheel.png) | ![性能负载 - 暗夜磨砂](docs/screenshots/dark-glass.png) |

---

## 核心亮点

- **开箱即用，无需安装 Python**：Release 提供 PyInstaller 单文件独立包 `singletool.exe`，内置 Python 运行时与全部依赖（Windows 11 默认自带 WebView2 运行时）。
- **统一视觉与 7 套主题**：默认 **玻璃磨砂**，支持 `暗夜磨砂`、`极简白`、`暖米白`、`青瓷绿`、`雾霭蓝`、`静谧黑` 一键切换，并同步 Windows 11 深/浅色标题栏。
- **9 种界面语言即时切换**：内置简体中文、繁體中文、한국어、日本語、English、Français、Español、Deutsch、Português，自动保存偏好无需重启。
- **全时间模块精确到毫秒**：动态指针时钟、世界时钟、秒表、倒计时、番茄钟均统一为 `HH:MM:SS.mmm`，配合 `tabular-nums` 等宽数字与窗口不可见自动暂停。
- **跨设备通用三级校时**：
  1. 国内外多源 **SNTP（UDP 123）**：阿里云 / 腾讯 / Cloudflare / Windows / NTP Pool 并发查询，选取**最低 RTT** 节点。
  2. **HTTPS `Date` 响应头只读回退**：屏蔽 UDP 123 的公司/校园网也能自动校准。
  3. **本机电脑时间安全回退**：完全离线或休眠唤醒后无感降级并在 1 分钟后重试。
- **安全与细节**：Hosts 写入仅对独立助手提权（自动备份 + ACL 保留 + 失败恢复）；任务进行中或有未保存编辑时自动触发退出保护；工具搜索与快捷键支持**中文 / 拼音 / 首字母 / 模糊匹配**。

---

## 功能一览（5 大分类 / 11 个工具）

| 分类 | 工具 | 说明 |
| --- | --- | --- |
| **系统工具** | 定时关机 | 指定本地时刻或倒计时精确到秒，预览确认并支持取消，交由 Windows 执行 |
| **系统工具** | 性能负载 | 实时监控 CPU 总/分核负载与频率、内存规格、Intel/AMD/NVIDIA GPU 负载/显存/温度、磁盘读写、网络收发、进程排序与电池状态 |
| **系统工具** | 快捷键查询 | 内置 73 条 Windows 11 常用默认快捷键，支持分类筛选、拼音搜索与一键复制 |
| **网络工具** | Hosts 管理 | 读取、编辑、恢复默认、校验、清空、备份目录设置与历史恢复，独立 UAC 写入助手保障安全 |
| **网络工具** | 网络测速 | 有流量上限的下载 / 上传 / HTTP 延迟测速，后台执行并支持取消与实时曲线 |
| **网络工具** | 网络信息 | 查看本地网卡（IPv4/IPv6、网关、DNS、MAC、DHCP）及多源回退的公网 IP 与归属地 |
| **网络工具** | 网络诊断 | 域名 / IP 的 Ping、DNS 解析与 TCP 端口连通性测试 |
| **图片工具** | 图片工具箱 | 批量 JPEG / PNG / WebP / ICO 转换、压缩与等比缩放，保留源文件与高精度灰度 |
| **图片工具** | 二维码工具 | 本地生成中文文字/链接二维码并保存 PNG；选择图片识别解码并复制内容 |
| **时间工具** | 时间工具 | 统一集成 **动态指针时钟**、**世界时钟**、**秒表（分段）**、**倒计时**、**番茄钟**，全部精确到毫秒 |
| **日常工具** | 随机抽奖 | 支持 **名单导入**、**数字摇号（大范围稀疏抽样）**、**带权重轮盘转盘**，含奖项预设、全屏舞台与历史导出 |

---

## 快速开始

### 方式一：直接下载使用（推荐）

前往 [Releases](https://github.com/hdggweg/singletool/releases/latest) 下载对应平台包：

- **Windows**：下载 **`singletool.exe`**，双击即可运行，**无需安装 Python**（Windows 11 默认自带 WebView2）。
  > 若首次运行弹出 SmartScreen 提示，右键文件 → **属性** → 勾选 **“解除锁定”**，或点击 **“更多信息 → 仍要运行”**。
- **Linux（x86_64）**：下载 **`singletool-linux-x86_64.tar.gz`**，解压后运行：
  ```bash
  tar -xzf singletool-linux-x86_64.tar.gz
  chmod +x singletool
  ./singletool
  ```
  > 需系统带有 GTK3 + WebKit2GTK（Ubuntu / Debian：`sudo apt install libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1`）。

### 方式二：源码运行（需先下载源码）

1. 下载源码：点击本页右上角 **`Code → Download ZIP`** 并解压，或在终端执行：

```powershell
git clone https://github.com/hdggweg/singletool.git
cd singletool
```

2. 安装依赖并启动（需要本机已安装 Python 3.13+）：

```powershell
python -m pip install -r requirements.txt
python app.py
```

### 运行单元测试

```powershell
python -m unittest -q
```

当前 **115 项**单元测试全部通过。

### 自行打包

```powershell
python -m PyInstaller --noconfirm --clean "singletool.spec"
```

输出产物位于 `dist/singletool.exe`。

---

## 配置与数据存储

本地配置固定存放于 `%LOCALAPPDATA%\UtilityWorkbench`（沿用历史目录名以兼容旧版本）：

| 文件 / 目录 | 用途 |
| --- | --- |
| `theme.json` | 当前选择的主题名称 |
| `settings.json` | Hosts 备份目录配置 |
| `backups/` | 默认 Hosts 原始字节备份 |
| `recent-tools.json` | 侧栏“最近访问”记录（最多 5 项） |

---

## 更新日志

完整版本记录请查看 [CHANGELOG.md](CHANGELOG.md)。

## 图标说明

软件图标来源与署名信息见 [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)。
