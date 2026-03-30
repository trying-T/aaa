# 个人代办事项管理系统

基于 PRD 搭建的首版工程，包含：

- `backend/`：Django + DRF + SQLite
- `frontend/`：Vue 3 + Vite + Pinia + Vue Router + Element Plus
- `react-widgets/`：React 统计组件开发模块
- `scripts/`：一键安装与启动脚本

## 推荐给别人使用的方式

把整个项目文件夹直接发给对方即可。

第一次使用：

```powershell
双击 setup_and_run.bat
```

后续启动：

```powershell
双击 run_app.bat
```

如果只想先安装环境，不立即启动：

```powershell
双击 install_project.bat
```

启动后访问：

- `http://127.0.0.1:8000`

## 一键脚本做了什么

`setup_and_run.bat` 会自动：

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
- 第一次运行时间会稍长，后续直接双击 `run_app.bat` 即可

## 当前单机运行方式

系统现在是单端口运行：

- 前端构建后由 Django 直接托管
- 不需要额外启动 Vue 或 React 开发服务器
- React 统计模块已经编译进前端页面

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

## 当前已实现

- 注册、登录、退出、获取当前用户
- 分类增删改查
- 任务增删改查、完成、恢复
- 关键字搜索、分类/状态/优先级筛选、排序
- 逾期判断与仪表盘统计
- React 统计组件嵌入 Vue 仪表盘
