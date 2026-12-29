# 更新日志（Changelog）

本项目遵循语义化版本规范，记录 **singletool**（原名 `lzk的大作`）的主要变更。

## [v2.2.5] - 2026-12-29

### 变更
- **品牌更名**：软件正式更名为 **singletool**（窗口标题、侧栏品牌、面包屑、默认图片输出目录 `Pictures\singletool`、版本信息与安装包 `singletool.exe`）。
- **项目展示升级**：重写图文并茂的 `README.md`、新增 `CHANGELOG.md`，补充实机界面截图（`docs/screenshots/`）。
- **打包脚本整理**：新增 `singletool.spec` 并更新 `build.bat` 指向现行 PyWebView2 构建配置。

---

## [v2.2.4] - 2026-12-29

### 新增与优化
- **全时间模块精确到毫秒**：动态指针时钟、世界时钟、秒表、倒计时、番茄钟全部统一为 `HH:MM:SS.mmm` 格式，配合 55ms 平滑刷新与 `tabular-nums` 等宽数字显示，避免跳动抖动，窗口不可见时自动暂停节省资源。
- **跨设备通用三级校时**：
  1. 国内外多源 SNTP 授时池（`ntp.aliyun.com`、`ntp.tencent.com`、`time.cloudflare.com`、`time.windows.com`、`pool.ntp.org`），并发 IPv4/IPv6 查询并在短宽限窗口内选取最低 RTT 节点。
  2. HTTPS `Date` 响应头只读回退（`www.cloudflare.com`、`www.baidu.com`、`www.microsoft.com`），兼容屏蔽 UDP 123 端口的受限网络。
  3. 本机电脑时间安全回退与自动重试。
- 状态栏新增校时往返延迟（`延迟 xx ms`）与回退精度提示。

### 修复
- 移除 `backend_api.py` 中重复定义的 `_ensure_sys_monitor` 与 `perf_snapshot`。
- 修复 `lottery_save_presets` 缺少入参类型/数值校验导致的 `AttributeError` / `ValueError` 问题。
- 修复 `app.py` 窗口关闭竞态下后台线程调用 `evaluate_js` 可能抛出 `ObjectDisposedException` 的问题。
- 补充对应单元测试，总测试数增至 **113 项全部通过**。

---

## [v2.0.0 - v2.2.3] - 2026-12

### 架构升级与新功能
- 前端从 CustomTkinter 全面升级为 **PyWebView2（Edge Chromium）**，保留完整 Python 线程安全后端桥接。
- 新增 **7 套主题色板**，默认 **玻璃磨砂**，并支持 `暗夜磨砂`、`极简白`、`暖米白`、`青瓷绿`、`雾霭蓝`、`静谧黑`，同步 Windows 11 DWM 深浅色标题栏。
- 新增 **性能负载** 模块：实时采集 CPU 总/分核负载与频率、内存规格（类型/频率/插槽）、Intel/AMD/NVIDIA GPU 负载/显存/温度、温区传感器、磁盘空间与读写速率、网络实时收发速率、进程排序与电池信息。
- **随机抽奖** 升级：新增带权重 **轮盘转盘** 模式、奖项预设、跨模式历史记录导出与全屏舞台体验。

---

## [v1.x] - 2026-11 ~ 2026-12

- 初始 Windows 本地效率工具合集（CustomTkinter）：定时关机、快捷键查询、Hosts 安全管理（UAC 独立写入助手）、网络测速、网络信息、网络诊断、图片工具箱（高精度灰度/ICO）、二维码工具、时间工具（时钟/世界时钟/秒表/倒计时/番茄钟）、随机抽奖（名单/数字）。
