# Frontend 模块说明

本目录是主前端应用，基于 `Vue 3 + Vite + Pinia + Vue Router + Element Plus`。

## 主要职责

- 用户登录、注册与权限路由
- 仪表盘展示
- 待办列表、详情、编辑与筛选
- 分类管理
- AI 助手页面

## 常用命令

安装依赖：

```powershell
npm install
```

启动开发模式：

```powershell
npm run dev
```

生产构建：

```powershell
npm run build
```

## 说明

- 生产构建后，前端产物会被同步到 `backend/webapp/`
- AI 助手页面通过 `/api/assistant/chat/` 与后端交互
- 项目正式使用时推荐通过仓库根目录下的 `.bat` 脚本启动
