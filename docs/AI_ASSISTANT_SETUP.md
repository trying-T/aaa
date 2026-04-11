# AI 助手接入说明

## 1. 功能概述

本项目在 `v2.0` 中新增了 AI 助手能力，支持：

- 基于当前用户待办数据生成总结
- 基于待办上下文进行问答
- 在受控模式下辅助创建、更新、完成、恢复待办

前端入口：

- 页面地址：`/assistant`

后端接口：

- `POST /api/assistant/chat/`

## 2. 配置方式

项目后端会从 `backend/.env` 读取硅基流动相关配置。  
如果你需要修改模型或更换接口参数，可参考 `backend/.env.example`。

推荐配置如下：

```env
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_MODEL=Qwen/Qwen3-8B
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_TIMEOUT=60
```

字段说明：

- `SILICONFLOW_API_KEY`：硅基流动接口密钥
- `SILICONFLOW_MODEL`：默认模型名称
- `SILICONFLOW_BASE_URL`：接口基础地址
- `SILICONFLOW_TIMEOUT`：请求超时时间，单位为秒

## 3. 当前实现内容

目前项目中的 AI 助手已完成以下能力：

- 后端独立 Assistant 模块
- 待办上下文快照构建
- 硅基流动 `chat/completions` 接入
- 可选的工具调用模式
- 前端独立 AI 助手页面
- 工具执行结果回显

当前已接入的工具包括：

- `list_todos`
- `list_categories`
- `create_category`
- `create_todo`
- `update_todo`
- `complete_todo`
- `restore_todo`

## 4. 请求示例

### 只做总结 / 问答

```json
{
  "message": "先总结一下我当前的待办情况",
  "history": [],
  "allow_actions": false
}
```

### 允许 AI 辅助操作待办

```json
{
  "message": "帮我创建一个高优先级任务，标题是准备答辩 PPT，明天下午 3 点截止，分类放到学习",
  "history": [],
  "allow_actions": true
}
```

## 5. 安全设计

当前 AI 助手并不会直接访问数据库，而是通过后端定义好的受控工具执行操作。

这意味着：

- AI 只能在当前登录用户自己的数据范围内工作
- 所有写操作仍然经过后端模型和序列化校验
- 后续是否开放更多工具由后端控制
- 当用户表达不明确时，更适合继续确认，而不是盲目执行

## 6. 推荐使用方式

建议按以下顺序体验 AI 功能：

1. 先让 AI 总结当前待办
2. 再询问“今天最应该先做什么”
3. 再打开执行模式，让 AI 创建或完成任务
4. 最后回到任务列表确认数据是否同步变化

## 7. 后续可扩展方向

当前版本还可以继续往这些方向演进：

1. 为高风险操作增加二次确认
2. 持久化保存多轮对话历史
3. 增加删除待办工具并配套确认机制
4. 增加每日/每周自动总结
5. 支持更复杂的知识上下文与检索能力
