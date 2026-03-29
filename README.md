# 个人代办事项管理系统

基于 PRD 搭建的首版工程，包含：

- `backend/`：Django + DRF + SQLite
- `frontend/`：Vue 3 + Vite + Pinia + Vue Router + Element Plus
- `react-widgets/`：React 统计组件，可独立运行，也可嵌入 Vue 仪表盘

## 启动方式

### 1. 启动后端

```powershell
python backend\manage.py migrate
python backend\manage.py runserver
```

后端默认地址：`http://127.0.0.1:8000`

### 2. 启动 Vue 主应用

```powershell
cd frontend
npm install
npm run dev
```

前端默认地址：`http://127.0.0.1:5173`

### 3. 单独预览 React 统计模块

```powershell
cd react-widgets
npm install
npm run dev
```

React 模块默认地址：`http://127.0.0.1:5174`

## 当前已实现

- 注册、登录、退出、获取当前用户
- 分类增删改查
- 任务增删改查、完成、恢复
- 关键字搜索、分类/状态/优先级筛选、排序
- 逾期判断与仪表盘统计
- React 统计组件嵌入 Vue 仪表盘
