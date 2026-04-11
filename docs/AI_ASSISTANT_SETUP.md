# AI Assistant Setup

## 1. Configure SiliconFlow

Copy `backend/.env.example` to `backend/.env`, then fill in your real SiliconFlow settings:

```env
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_MODEL=Qwen/Qwen3-8B
SILICONFLOW_BASE_URL=https://api.siliconflow.cn/v1
SILICONFLOW_TIMEOUT=60
```

Notes:

- `SILICONFLOW_MODEL` should point to a model that can answer general questions.
- If you want the assistant to reliably execute todo operations with tool calling, choose a tool-capable model from SiliconFlow's model catalog.
- The backend reads `backend/.env` automatically at startup.

## 2. What is implemented

The project now includes:

- `POST /api/assistant/chat/` for todo summary and question answering
- optional tool-based actions when `allow_actions=true`
- a frontend page at `/assistant`

Supported AI actions:

- list todos
- list categories
- create category
- create todo
- update todo
- complete todo
- restore todo

## 3. Request example

```json
{
  "message": "先总结一下我当前的待办情况",
  "history": [],
  "allow_actions": false
}
```

To let the model operate your todos:

```json
{
  "message": "帮我创建一个高优先级任务，标题是准备答辩 PPT，明天下午 3 点截止，分类放到学习",
  "history": [],
  "allow_actions": true
}
```

## 4. Safety model

The model does not get direct database access.

Instead, the backend exposes a small controlled toolset. This means:

- all operations stay inside the current logged-in user scope
- the model can only use actions you explicitly exposed
- you can keep expanding or shrinking the tool list in `backend/apps/assistant/services.py`

## 5. Recommended next steps

Good next upgrades for this AI layer:

1. add per-operation confirmation for risky actions
2. store conversation history server-side
3. add a dedicated `delete_todo` tool with confirmation tokens
4. add daily/weekly auto-summary jobs
5. add retrieval over long descriptions, notes, and future attachments
