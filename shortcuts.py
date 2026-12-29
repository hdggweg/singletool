"""Curated Windows 11 default shortcuts; factual summaries, not key bindings."""
SOURCE = 'https://support.microsoft.com/zh-cn/accessibility/windows/keyboard-shortcuts-in-windows'
ACCESSIBILITY_SOURCE = 'https://support.microsoft.com/zh-cn/accessibility/windows/windows-keyboard-shortcuts-for-accessibility'
CHECKED = '2026-11-04'

# Category | Keys | Function | Notes / search synonyms
DATA = '''系统与桌面|Win|开始菜单|打开或收起
系统与桌面|Win + I|系统设置|settings
系统与桌面|Win + E|文件管理器|资源管理器 explorer 文件夹
系统与桌面|Win + R|运行命令|run
系统与桌面|Win + S|系统搜索|search 查找
系统与桌面|Win + L|锁屏|锁定电脑 lock
系统与桌面|Win + D|显示桌面|再次按下还原窗口 desktop
系统与桌面|Win + X|系统快捷菜单|右键开始菜单
系统与桌面|Win + A|快速设置面板|Wi-Fi 蓝牙 音量
系统与桌面|Win + N|通知与日历|通知中心 日期
系统与桌面|Win + W|小组件面板|widgets
系统与桌面|Ctrl + Shift + Esc|任务管理器|task manager 进程
系统与桌面|Ctrl + Alt + Del|安全选项界面|锁屏 注销 切换用户
系统与桌面|Win + Ctrl + V|声音输出设置|音量混合器 输出设备；需支持此功能的 Windows 11 版本
系统与桌面|Win + C|Copilot / 系统搜索|随版本、地区、应用安装及用户设置变化
窗口与桌面|Alt + Tab|切换窗口|应用切换
窗口与桌面|Alt + F4|关闭当前窗口|桌面上使用可显示关机选项
窗口与桌面|Alt + Space|窗口操作菜单|移动 大小 最小化 关闭
窗口与桌面|Win + Tab|任务视图|查看窗口与虚拟桌面
窗口与桌面|Win + Z|窗口布局|贴靠 对齐布局
窗口与桌面|Win + Left|窗口靠左|左方向键 ← 分屏
窗口与桌面|Win + Right|窗口靠右|右方向键 → 分屏
窗口与桌面|Win + Up|窗口最大化|上方向键 ↑
窗口与桌面|Win + Down|窗口最小化|下方向键 ↓；可能先还原
窗口与桌面|Win + M|最小化全部窗口|收起窗口
窗口与桌面|Win + Shift + M|还原最小化窗口|恢复窗口
窗口与桌面|Win + Shift + Left|窗口移到左侧显示器|多显示器 ←
窗口与桌面|Win + Shift + Right|窗口移到右侧显示器|多显示器 →
窗口与桌面|Win + Ctrl + D|新建虚拟桌面|创建桌面
窗口与桌面|Win + Ctrl + Left|切到左侧虚拟桌面|←
窗口与桌面|Win + Ctrl + Right|切到右侧虚拟桌面|→
窗口与桌面|Win + Ctrl + F4|关闭当前虚拟桌面|窗口会移至其他桌面
截图与输入|Win + Shift + S|区域截图|截屏 截图工具 snip screenshot
截图与输入|Win + PrtScn|全屏截图并保存|图片目录 截图文件；部分键盘需配合 Fn
截图与输入|Alt + PrtScn|复制当前窗口截图|剪贴板；部分键盘需配合 Fn
截图与输入|Win + Shift + R|区域录屏|需支持录屏快捷方式的系统及截图工具版本
截图与输入|Win + V|剪贴板历史|首次使用需启用 clipboard
截图与输入|Win + .|表情与符号面板|emoji 表情包 颜文字
截图与输入|Win + H|语音输入|听写 麦克风 dictation；依赖语言与服务可用性
截图与输入|Win + Space|切换输入语言|输入法 键盘布局
截图与输入|Win + P|显示器投影模式|扩展屏 复制屏幕
截图与输入|Win + K|无线投屏|投放 连接无线显示器
文本编辑|Ctrl + C|复制|copy 选中内容
文本编辑|Ctrl + X|剪切|cut 选中内容
文本编辑|Ctrl + V|粘贴|paste 剪贴板
文本编辑|Ctrl + Shift + V|纯文本粘贴|粘贴不带格式；由当前应用支持情况决定
文本编辑|Ctrl + Z|撤销|undo
文本编辑|Ctrl + Y|重做|redo 恢复
文本编辑|Ctrl + A|全选|选择全部 select all
文本编辑|Ctrl + F|内容查找|find 搜索；由当前应用支持情况决定
文本编辑|Ctrl + H|内容替换|replace；由当前应用支持情况决定
文本编辑|Ctrl + Backspace|向左删除一个词|删除前一个单词
文本编辑|Ctrl + Home|跳到文档开头|首部
文本编辑|Ctrl + End|跳到文档末尾|尾部
文件管理|F2|重命名选中项|文件 文件夹 rename
文件管理|F5|刷新当前窗口|refresh
文件管理|Alt + Enter|查看选中项属性|properties
文件管理|Alt + Up|上一级文件夹|父目录 ↑
文件管理|Alt + Left|返回上个文件夹|后退 ←
文件管理|Alt + Right|前进到下个文件夹|→
文件管理|Ctrl + L|定位地址栏|路径
文件管理|Ctrl + Shift + N|创建文件夹|新建目录
文件管理|Ctrl + T|新建文件管理器标签页|需支持标签页的 Windows 11 版本
文件管理|Ctrl + W|关闭当前标签页|最后一页会关闭窗口
文件管理|Ctrl + Tab|下一个标签页|需支持标签页的 Windows 11 版本
文件管理|Shift + Delete|永久删除所选项|跳过回收站，小心使用
文件管理|Shift + F10|选中项右键菜单|上下文菜单
辅助功能|Win + U|辅助功能设置|无障碍 accessibility
辅助功能|Win + Ctrl + O|屏幕键盘|虚拟键盘
辅助功能|Win + Ctrl + C|颜色筛选开关|需先在设置中启用快捷方式
辅助功能|Win + Ctrl + N|讲述人设置|屏幕阅读
辅助功能|右 Shift 按住 8 秒|筛选键开关|辅助键盘
辅助功能|Shift 连按 5 次|粘滞键开关|辅助键盘 sticky keys'''

SHORTCUTS = []
for line in DATA.splitlines():
    category, keys, title, note = line.split('|')
    SHORTCUTS.append({'name': keys, 'title': title, 'description': title + ' ' + note,
                      'category': category, 'note': note, 'aliases': [title]})
