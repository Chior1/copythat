# 执行计划

本文件记录 CopyThat 项目的分阶段开发计划。每个阶段独立执行，完成并验证后再进入下一阶段。

---

## 阶段 1：项目初始化 ✅ 已完成

**完成日期**：2026-05-25

**交付物**：
- [x] 创建项目目录结构
- [x] 创建 CLAUDE.md（AI 协作用指引）
- [x] 创建 CHANGELOG.md（每日开发日志）
- [x] 创建 docs/requirements.md（需求文档）
- [x] 创建 docs/tech-spec.md（技术方案）
- [x] 创建 docs/design-spec.md（设计规范）
- [x] 创建 docs/execution-plan.md（本文件）

---

## 阶段 2：后台服务开发

**目标**：搭建 Python 后台，实现剪贴板监听和数据存储。

**任务清单**：
1. 搭建 Python 项目骨架（`requirements.txt`、`main.py` 入口）
2. 实现数据库模块（SQLite 建表、CRUD 操作）
3. 实现剪贴板监听模块（文本 + 图片）
4. 实现自动清理任务（按天数 + 按条数）
5. 编写单元测试验证数据层正确性

**预计产出**：
- `src/main.py`
- `src/database.py`
- `src/clipboard_monitor.py`
- `src/data_manager.py`
- `src/cleaner.py`
- `requirements.txt`

**验证方式**：
- 运行监听脚本，复制文本和图片，确认数据写入数据库
- 调整系统时间，确认过期数据被自动清理

---

## 阶段 3：UI 界面开发

**目标**：使用 frontend-design 技能开发前端界面。

**任务清单**：
1. 设计主面板 HTML 结构
2. 编写 CSS 样式（严格遵循设计规范）
3. 实现 JS 交互逻辑（列表渲染、搜索、置顶、删除）
4. 实现设置面板
5. 与后端 API 对接的前端适配层

**预计产出**：
- `src/ui/index.html`
- `src/ui/style.css`
- `src/ui/app.js`

**验证方式**：
- 在浏览器中打开 index.html，用模拟数据测试所有交互
- 确认样式与设计规范一致

---

## 阶段 4：前后端集成 ✅ 已完成

**完成日期**：2026-05-25

## 阶段 5：打包与测试 ✅ 已完成

**完成日期**：2026-05-25

**交付物**：
- [x] `CopyThat.spec` — PyInstaller 打包配置
- [x] `dist/CopyThat.exe` — 最终可执行文件（23MB，双击运行）
- [x] `src/webview_app.py` — 兼容 frozen 模式路径解析

**运行方式**：双击 `dist/CopyThat.exe` 启动，系统托盘出现蓝色图标，Ctrl+Shift+V 呼出面板
