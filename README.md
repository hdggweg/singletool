<div align="center">

<img src="assets/app-icon.png" alt="singletool logo" width="96" height="96" />

# singletool

**清爽、克制、开箱即用的跨平台桌面效率工具箱**

<sub>Windows &amp; Linux · 免安装 Python · 11 项常用工具 · 7 套磨砂/简约主题 · 9 种语言 · 系统托盘常驻</sub>

<br />

<p>
  <strong>简体中文</strong> &nbsp;|&nbsp; <a href="README.en.md">English</a>
</p>

<p>
  <a href="https://github.com/hdggweg/singletool/releases/latest">
    <img src="https://img.shields.io/github/v/release/hdggweg/singletool?style=flat-square&label=Release&color=0062cc" alt="Latest Release" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20%7C%20Linux-0078D4?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/Python-3.13%20%2B%20WebView2-1f4638?style=flat-square" alt="Tech Stack" />
  <img src="https://img.shields.io/badge/i18n-9%20Languages-6f42c1?style=flat-square" alt="Languages" />
  <img src="https://img.shields.io/badge/Tests-116%20passed-177a63?style=flat-square" alt="Tests" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-5c7369?style=flat-square" alt="MIT License" />
  </a>
</p>

<p>
  <a href="https://github.com/hdggweg/singletool/releases/latest"><strong>立即下载 v1.4.0</strong></a>
  &nbsp;·&nbsp;
  <a href="#界面预览">界面预览</a>
  &nbsp;·&nbsp;
  <a href="#功能全景">功能全景</a>
  &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md">更新日志</a>
</p>

</div>

---

## 为什么选择 singletool？

日常电脑使用中，我们常常只需要一个顺手的小工具——看看实时负载与温度、对一下毫秒级标准时间、压几张图、生成二维码、查快捷键、临时改 Hosts、或是开场年会抽个奖。**singletool** 把这 11 项高频刚需收进一个安静、高颜值的本地桌面应用里，**不联网上报隐私、不塞广告、不需要装 Python 环境**。

### 核心亮点

- **三形态开箱即用**：提供 Windows 单文件版、Windows 免解压秒开便携版（`--onedir`）与 Linux x86_64 原生构建包，双击即可使用。
- **玻璃磨砂 & 7 套主题**：默认 **玻璃磨砂**，内置 `暗夜磨砂`、`极简白`、`暖米白`、`青瓷绿`、`雾霭蓝`、`静谧黑`，自动同步 Windows 11 DWM 深/浅色标题栏。
- **9 种界面语言即时切换**：`简体中文`、`繁體中文`、`한국어`、`日本語`、`English`、`Français`、`Español`、`Deutsch`、`Português`（346 条词典 + 动态状态/遥测模板 + 全部 73 条快捷键标题）。
- **毫秒级时间 + 三级通用校时**：动态时钟、世界时钟、秒表、倒计时、番茄钟全部精确到 `HH:MM:SS.mmm`；内置 **SNTP 多源最低延迟择优 → HTTPS `Date` 响应头只读回退 → 本机时间回退**，任何网络环境都能工作。
- **系统托盘后台常驻**：关闭窗口默认隐藏至 Windows 系统托盘，番茄钟、倒计时与性能监控后台持续运行；双击或右键托盘图标即可恢复或退出。
- **真正懂体验的细节**：
  - **记住上次工具**：启动自动回到上次使用的页面（首次默认进入 **性能负载**）。
  - **工具可定制**：侧栏底部 **“自定义”** 可隐藏不常用的工具，打造成专属工作台。
  - **抽奖自动草稿**：名单、数字范围、轮盘选项、活动名与奖项自动本地保存，防误关丢失。
  - **轻量高性能**：Windows PDH 遥测全异步化（稳态 `perf_snapshot` 仅 **4.1 ms**），增量多语言监听，窗口隐藏自动降频。
  - **安全底线**：Hosts 写入仅对独立助手提权，自动备份并保留原 ACL；图片转换排他输出，绝不覆盖源文件。
  - **一键检查更新**：点击侧栏底部版本号即可检查 GitHub 最新 Release。

---

## 界面预览

| 性能负载 · 玻璃磨砂 | 时间工具 · 毫秒级动态时钟 |
| :---: | :---: |
| ![性能负载 - 玻璃磨砂](docs/screenshots/perf-glass.png) | ![时间工具 - 毫秒级动态时钟](docs/screenshots/clock-ms.png) |

| 随机抽奖 · 轮盘模式 | 暗夜磨砂主题 |
| :---: | :---: |
| ![随机抽奖 - 轮盘模式](docs/screenshots/lottery-wheel.png) | ![性能负载 - 暗夜磨砂](docs/screenshots/dark-glass.png) |

---

## 功能全景（5 大分类 / 11 项工具）

| 分类 | 工具 | 核心能力 |
| --- | --- | --- |
| **系统工具** | **定时关机** | 指定本地时刻或倒计时精确到秒，预览确认、支持取消，交由系统执行 |
| **系统工具** | **性能负载** | 实时监控 CPU 总/分核负载与频率、内存规格（类型/频率/插槽）、Intel/AMD/NVIDIA GPU 负载/显存/温度、磁盘空间与读写、网络速率、进程排序与电池信息 |
| **系统工具** | **快捷键查询** | 内置 73 条 Windows 11 常用快捷键，支持分类筛选、中文/拼音/首字母搜索与复制 |
| **网络工具** | **Hosts 管理** | 读取、编辑、恢复默认、校验、清空、自定义备份目录与历史恢复，独立 UAC 写入助手 |
| **网络工具** | **网络测速** | 有流量上限的下载 / 上传 / HTTP 延迟测试，支持取消与实时曲线 |
| **网络工具** | **网络信息** | 本地网卡详情（IPv4/IPv6、网关、DNS、MAC、DHCP）及多源回退的公网 IP 与归属地 |
| **网络工具** | **网络诊断** | 指定域名或 IP 的 Ping、DNS 解析与 TCP 端口连通性检测 |
| **图片工具** | **图片工具箱** | 批量 JPEG / PNG / WebP / ICO 转换、压缩与等比缩放，保留原图与高精度灰度 |
| **图片工具** | **二维码工具** | 完全离线生成中文文字/链接二维码（导出 PNG）与识别本地图片 |
| **时间工具** | **时间工具** | 集成 **动态指针时钟**、**世界时钟**、**秒表（分段）**、**倒计时**、**番茄钟**，全部精确到毫秒 |
| **日常工具** | **随机抽奖** | **名单导入**、大范围稀疏 **数字摇号**、带权重 **轮盘转盘**，含奖项预设、全屏舞台、自动草稿与历史导出 |

---

## 快速开始

### 方式一：直接下载成品（推荐，无需安装 Python）

前往 **[GitHub Releases](https://github.com/hdggweg/singletool/releases/latest)** 按需选择：

| 平台 / 形态 | 文件名 | 适用场景 |
| --- | --- | --- |
| **Windows 免解压秒开便携版** | `singletool-portable-win64.zip` | **追求启动最快、更低杀软误报**（解压后运行 `singletool.exe`） |
| **Windows 单文件版** | `singletool.exe` | 放进 U 盘或桌面，随处双击即用（启动约有 1s 解压） |
| **Linux (x86_64)** | `singletool-linux-x86_64.tar.gz` | Ubuntu / Debian 等桌面发行版（附 `.sha256` 校验文件） |

**Linux 启动命令：**

```bash
tar -xzf singletool-linux-x86_64.tar.gz
chmod +x singletool
./singletool
```

> **运行环境提示**：
> - Windows 11 默认自带 Edge WebView2 运行时；少数精简版 Windows 10 如打不开，请安装 Microsoft Edge WebView2 Runtime。
> - Linux 需具备 GTK3 + WebKit2GTK（Ubuntu / Debian：`sudo apt install libwebkit2gtk-4.1-0 gir1.2-webkit2-4.1`）。

### 方式二：从源码运行（需先下载源码）

1. 点击本页右上角 **`Code → Download ZIP`** 并解压，或在终端克隆：

```bash
git clone https://github.com/hdggweg/singletool.git
cd singletool
```

2. 安装依赖并启动（Python 3.13+）：

```bash
python -m pip install -r requirements.txt
python app.py
```

### 运行测试与自行打包

```bash
# 运行全部 116 项单元测试
python -m unittest -q

# 打包 Windows 单文件版 -> dist/singletool.exe
python -m PyInstaller --noconfirm --clean singletool.spec

# 打包 Windows 免解压便携版 -> dist/singletool-portable/
python -m PyInstaller --noconfirm singletool-onedir.spec
```

Linux 版由 `.github/workflows/build-linux.yml` 在推送 `v*` 标签或手动触发时自动于 Ubuntu 云端构建并挂载至对应 Release。

---

## 跨平台能力对照（Windows vs Linux）

| 功能 | Windows | Linux (x86_64) |
| --- | :---: | :---: |
| 时间工具 / 抽奖 / 图片 / 二维码 / 测速 / 诊断 / 9 语言 / 7 主题 | ✅ | ✅ |
| 性能负载（CPU / 内存 / 磁盘 / 网络 / 进程） | ✅ | ✅ |
| 温度与 GPU 探测 | ✅（PDH / `nvidia-smi`） | 🟡（`sensors_temperatures` / 可选 `nvidia-smi`） |
| 定时关机 | ✅（`shutdown.exe`） | ✅（`shutdown -h`，需权限） |
| Hosts 管理写入 | ✅（独立 UAC 提权助手） | 🟡（只读浏览，写入需 `sudo`/终端） |
| 系统托盘后台常驻 + 关闭行为开关 | ✅ | ⚪（直接退出） |

---

## 常见问题（FAQ）

<details>
<summary><strong>Windows 提示“已保护你的电脑 / 未知发布者”怎么办？</strong></summary>
<br />
个人开源项目未购买昂贵的商业 CA 代码签名证书（目前附加了带 DigiCert 时间戳的自签名证书），首次从浏览器或聊天软件下载后可能触发 SmartScreen 提醒。右键文件 → <strong>属性</strong> → 勾选底部 <strong>“解除锁定”</strong> → 确定，或直接点击 <strong>“更多信息 → 仍要运行”</strong> 即可。
</details>

<details>
<summary><strong>点右上角关闭窗口后程序还在运行吗？</strong></summary>
<br />
在 Windows 上，关闭窗口默认<strong>隐藏到系统托盘</strong>，这样番茄钟、倒计时和性能监控可以在后台继续工作。双击托盘图标可重新打开窗口；如需彻底退出，右键托盘图标选择 <strong>“退出 singletool”</strong>。
</details>

<details>
<summary><strong>我的配置文件和数据保存在哪里？</strong></summary>
<br />
所有配置均仅保存在本地，不上传任何服务器：
<ul>
  <li><strong>Windows</strong>：<code>%LOCALAPPDATA%\UtilityWorkbench</code>（沿用历史目录名以兼容旧配置）</li>
  <li><strong>Linux</strong>：<code>~/.local/share/singletool</code></li>
</ul>
包含：<code>theme.json</code>、<code>language.json</code>、<code>prefs.json</code>、<code>lottery-draft.json</code>、<code>recent-tools.json</code>、<code>settings.json</code> 与 <code>backups/</code>。
</details>

---

## 更新日志与开源协议

- 完整版本变更记录：[CHANGELOG.md](CHANGELOG.md)
- 图标来源与署名说明：[assets/ATTRIBUTION.md](assets/ATTRIBUTION.md)
- 开源协议：本项目基于 **[MIT License](LICENSE)** 开源。
