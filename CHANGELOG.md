# 开发日志

## 2026-05-25

### 今日完成
- 项目启动，确定软件名称为 CopyThat
- 完成需求沟通与确认（详见 docs/requirements.md）
- 确定技术方案（详见 docs/tech-spec.md）
- 确定 UI 设计规范（详见 docs/design-spec.md）
- 制定分阶段执行计划（详见 docs/execution-plan.md）
- 创建项目骨架文件（CLAUDE.md、CHANGELOG.md、docs/ 目录）
- **阶段 2 完成**：后台服务开发
  - `src/config.py` — 配置模块（路径常量、默认设置）
  - `src/database.py` — 数据库模块（SQLite 建表、CRUD、搜索、置顶）
  - `src/clipboard_monitor.py` — 剪贴板监听模块（文本/图片检测、去重）
  - `src/data_manager.py` — 数据管理模块（整合监听+存储的统一接口）
  - `src/cleaner.py` — 自动清理模块（按天数+按条数清理）
  - `src/main.py` — 主入口
  - `requirements.txt` — 项目依赖
- 安装依赖：pyperclip、Pillow、pystray、pywebview
- 通过数据层全功能测试（增删查改、置顶、搜索、清理）
- **阶段 3 完成**：前端 UI 界面开发
  - `src/ui/index.html` — 单文件完整界面（内联 CSS + JS）
  - 严格遵循设计规范：淡蓝色主题、380×520 面板、CSS 变量统一管理色彩
  - 卡片组件：圆角 8px、阴影、hover 上移、置顶暖黄标记线
  - 搜索框：胶囊形、实时过滤、清除按钮
  - 设置面板：右侧滑出、保留天数+最大条数下拉框
  - 空状态：无搜索结果时的友好提示
  - 交互动画：卡片入场/删除动画、Toast 提示
  - 预留 API 接口：window.pywebview.api 调用占位
- **阶段 4 完成**：前后端集成 + 系统托盘
  - `src/js_bridge.py` — JS Bridge 通信层（前端 ↔ Python 接口）
  - `src/tray_manager.py` — 系统托盘（淡蓝色图标 + 右键菜单）+ 全局快捷键 Ctrl+Shift+V
  - `src/webview_app.py` — pywebview 桌面窗口管理（加载 HTML 界面、显示/隐藏/切换）
  - `src/main.py` — 重写主入口（组装所有模块、多线程协调）
  - `requirements.txt` — 新增 keyboard 依赖
- 通过集成测试：Bridge API 方法、WebviewApp 实例化、HotkeyListener 启停
- **UI 与后端对接**：重写 index.html JS 逻辑，通过 API 适配层对接 Bridge
  - 自动检测 pywebview 环境，在 browser 中自动降级到模拟数据
  - 时间友好格式化（刚刚 / X分钟前 / X天前）
  - 粘贴后自动隐藏面板 + 点击面板外部关闭
  - Escape 快捷键关闭面板 / 设置面板
- **阶段 5 完成**：打包为 exe 安装文件
  - `CopyThat.spec` — PyInstaller 打包配置文件
  - 修复 `webview_app.py` 路径解析（兼容开发模式 + PyInstaller frozen 模式）
  - 成功生成 `dist/CopyThat.exe`（23MB，双击即可运行）
  - `--onefile --windowed` 单文件无控制台窗口模式

### 项目完成 🎉
CopyThat v1.0 已开发完成！双击 `dist/CopyThat.exe` 即可使用。
