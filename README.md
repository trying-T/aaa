# 个人代办事项管理系统

当前版本：`v2.0`

一个基于 `Django + Vue 3 + React Widgets` 构建的前后端分离个人待办事项管理系统。  
在原有注册登录、分类管理、任务管理、筛选排序和统计仪表盘的基础上，`v2.0` 已新增 AI 助手能力，支持基于现有待办进行总结、问答，并在受控模式下辅助操作待办。

## 项目结构

- `backend/`：Django + DRF + SQLite，负责认证、分类、待办、统计和 AI 接口
- `frontend/`：Vue 3 + Vite + Pinia + Vue Router + Element Plus，负责主界面
- `react-widgets/`：React 统计组件模块，嵌入到 Vue 仪表盘中
- `scripts/`：Windows 一键安装、构建、同步和启动脚本
- `docs/`：补充说明文档
- `changelog/`：版本更新日志

## v2.0 重点更新

- 新增 AI 助手页面，可直接在系统内进行待办总结与问答
- 接入硅基流动中转接口，支持大模型调用
- 新增受控工具调用链路，AI 可辅助创建、更新、完成、恢复待办
- 新增 AI 接入说明文档与环境变量模板
- 优化 Windows 启动脚本，首次运行与后续启动流程更顺畅

详细版本说明见：[changelog/v2.0.md](changelog/v2.0.md)

## 快速开始

### 1. 推荐的使用方式

如果你只是想直接使用项目，推荐直接双击脚本：

第一次运行：

```powershell
双击 setup_and_run.bat
```

后续运行：

```powershell
双击 run_app.bat
```

如果你只想先安装环境，不立即启动：

```powershell
双击 install_project.bat
```

启动后访问：

- `http://127.0.0.1:8000`

### 2. AI 功能配置

如果要使用 AI 助手，请确认 `backend/.env` 中已经配置好硅基流动相关参数：

```env
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_MODEL=Qwen/Qwen3-8B
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_TIMEOUT=60
```

配置完成后，登录系统并进入 `/assistant` 页面即可使用 AI 助手。

AI 接入说明见：[docs/AI_ASSISTANT_SETUP.md](docs/AI_ASSISTANT_SETUP.md)

## 一键脚本会做什么

`setup_and_run.bat` 会自动完成以下流程：

1. 下载便携版 Python 到项目自己的 `.runtime/python`
2. 下载便携版 Node.js 到项目自己的 `.runtime/node`
3. 安装 Python 依赖
4. 安装前端依赖
5. 构建前端页面
6. 同步前端产物到 Django
7. 初始化数据库
8. 启动系统

说明：

- 不依赖电脑里提前装好 Python 或 Node
- 运行环境下载到项目目录内，不污染系统全局环境
- 需要 Windows、网络可用，并允许 PowerShell 执行脚本
- 第一次运行时间会稍长
- `run_app.bat` 在检测到运行时或前端构建产物缺失时，会自动转入完整初始化流程

## 当前运行方式

项目当前采用单端口运行方式：

- 前端构建完成后由 Django 直接托管
- 不需要额外启动 Vue 或 React 开发服务器
- React 统计模块已经编译进主前端页面

## 开发环境启动方式

### 1. 启动后端

```powershell
python backend\manage.py migrate
python backend\manage.py runserver
```

### 2. 启动前端开发模式

```powershell
cd frontend
npm install
npm run dev
```

### 3. 单独预览 React 统计模块

```powershell
cd react-widgets
npm install
npm run dev
```

## 当前已实现功能

- 注册、登录、退出、获取当前用户
- 分类增删改查
- 任务增删改查、完成、恢复
- 关键字搜索、分类/状态/优先级筛选、排序
- 逾期判断与仪表盘统计
- React 统计组件嵌入 Vue 仪表盘
- AI 待办总结与上下文问答
- AI 辅助创建分类、创建待办、更新待办、完成待办、恢复待办

## 相关文档

- [v2.0 更新日志](changelog/v2.0.md)
- [AI 助手接入说明](docs/AI_ASSISTANT_SETUP.md)
- [系统说明文档与用户手册](系统说明文档与用户手册.pdf)
- [详细设计文档](详细设计文档.pdf)
- [项目数据流图](项目数据流图.pdf)

## 当前版本边界

当前版本已经实现了 AI 总结与受控操作待办，但仍有一些能力尚未纳入正式版本：

- 删除待办等高风险 AI 操作
- 多轮对话历史服务端持久化
- 自动日报、周报和定时推送
- 附件、图片、长文档等复杂上下文检索
- 更细粒度的人机确认流程

这意味着 `v2.0` 已经完成了“AI 能理解并辅助处理待办”的第一阶段，但还没有演进到完整的智能事务代理形态。
