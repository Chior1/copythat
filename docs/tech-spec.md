# 技术方案

## 整体架构

```
┌─────────────────────────────────────────┐
│              CopyThat 桌面应用            │
│                                          │
│  ┌──────────────┐   ┌────────────────┐  │
│  │  pywebview    │   │  Python 后台    │  │
│  │  (桌面窗口)   │◄──┤  (主进程)      │  │
│  │              │   │                │  │
│  │  HTML/CSS/JS │   │  - 剪贴板监听   │  │
│  │  (前端 UI)   │   │  - 数据管理     │  │
│  │              │   │  - 系统托盘     │  │
│  └──────────────┘   │  - API 服务     │  │
│                      └───────┬────────┘  │
│                              │           │
│                      ┌───────▼────────┐  │
│                      │  存储层         │  │
│                      │  - SQLite DB   │  │
│                      │  - 图片文件     │  │
│                      └────────────────┘  │
└─────────────────────────────────────────┘
```

## 技术栈选型

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| UI 框架 | HTML/CSS/JS + pywebview | - | 前端技术灵活，UI 可单独开发调试；pywebview 轻量，打包体积小 |
| 后台语言 | Python | >= 3.9 | Windows 剪贴板 API 支持好，生态丰富 |
| 数据库 | SQLite | 内置 | 零配置，无需安装，适合本地单机应用 |
| 图片存储 | 本地文件系统 | - | 图片以 PNG 格式存于用户目录，数据库仅存路径 |
| 打包工具 | PyInstaller | - | 将 Python 应用打包为独立 exe |

## 模块划分

### 1. 剪贴板监听模块 (`clipboard_monitor.py`)
- 使用 `win32clipboard` API 或 `pyperclip` 轮询系统剪贴板
- 检测频率：每 500ms 检查一次
- 内容类型判断：文本 / 图片
- 去重逻辑：对比最新记录的哈希值

### 2. 数据管理模块 (`data_manager.py`)
- **数据库表设计**：
  - `records` 表：id, type(text/image), content(text)/image_path, hash, created_at, pinned
  - `settings` 表：key, value
- 提供 CRUD 接口：增、删、查、置顶/取消置顶
- 自动清理逻辑：按天数 + 按条数清理过期记录

### 3. API 服务模块 (`api_server.py`)
- 使用 Python 内置 `http.server` 或轻量框架
- 提供 RESTful 接口供前端调用
- 接口列表：
  - GET `/api/records` — 获取记录列表（支持搜索参数）
  - POST `/api/records/{id}/pin` — 切换置顶
  - DELETE `/api/records/{id}` — 删除记录
  - GET `/api/settings` — 获取设置
  - PUT `/api/settings` — 更新设置
  - POST `/api/paste/{id}` — 重新复制到剪贴板

### 4. 系统托盘模块 (`tray_manager.py`)
- 使用 `pystray` 库
- 托盘菜单：打开面板、设置、退出
- 全局快捷键注册：Ctrl+Shift+V 呼出面板

### 5. 前端 UI (`ui/`)
- 由 frontend-design 技能生成
- 文件结构：
  - `index.html` — 主面板
  - `style.css` — 样式
  - `app.js` — 交互逻辑
- 通过 pywebview 的 JS Bridge 与 Python 后端通信

## 数据存储路径

```
%USERPROFILE%/CopyThat/
├── copythat.db          # SQLite 数据库
└── images/              # 图片存储目录
    └── {hash}.png       # 以哈希值命名的图片文件
```

## 打包方案

```bash
pyinstaller --onefile --windowed --add-data "ui;ui" --name CopyThat main.py
```

打包后生成单个 `CopyThat.exe`，用户双击即可运行。
