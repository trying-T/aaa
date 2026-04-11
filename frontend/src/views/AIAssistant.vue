<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <div class="eyebrow">AI Assistant</div>
        <h1 class="section-title">让待办系统可以被问，也可以被驱动</h1>
        <p class="page-subtitle">
          这里的 AI 会基于你当前账号下的待办、分类和状态做总结与问答；开启执行模式后，它还能通过受控工具帮你新建、更新、完成待办。
        </p>
      </div>
      <div class="assistant-toggle glass-card">
        <span>允许 AI 执行待办操作</span>
        <el-switch v-model="allowActions" />
      </div>
    </header>

    <div class="assistant-grid">
      <aside class="glass-card helper-panel">
        <div>
          <div class="eyebrow">Quick Start</div>
          <h2 class="panel-title">你可以这样用</h2>
        </div>

        <button
          v-for="prompt in quickPrompts"
          :key="prompt"
          class="prompt-button"
          :disabled="sending"
          @click="handleQuickPrompt(prompt)"
        >
          {{ prompt }}
        </button>

        <div class="tip-block">
          <strong>建议</strong>
          <p class="muted">
            第一步先让它总结你的待办，再问“今天该先做什么”。如果你要让它直接操作待办，再打开右上角开关。
          </p>
        </div>
      </aside>

      <section class="glass-card chat-panel">
        <div class="chat-messages">
          <article
            v-for="message in messages"
            :key="message.id"
            :class="['message-card', message.role]"
          >
            <div class="message-head">
              <strong>{{ message.role === 'assistant' ? 'AI 助手' : '我' }}</strong>
              <span class="muted">{{ message.role === 'assistant' ? 'Assistant' : 'User' }}</span>
            </div>
            <p>{{ message.content }}</p>

            <div v-if="message.actions?.length" class="action-list">
              <div v-for="(action, index) in message.actions" :key="`${message.id}-${index}`" class="action-item">
                <strong>{{ action.name }}</strong>
                <span class="muted">
                  {{ action.result?.ok ? "执行成功" : "执行失败" }}
                </span>
              </div>
            </div>
          </article>

          <div v-if="sending" class="message-card assistant pending">
            <div class="message-head">
              <strong>AI 助手</strong>
              <span class="muted">Thinking</span>
            </div>
            <p>正在读取你的待办并组织回答...</p>
          </div>
        </div>

        <div class="composer">
          <el-input
            v-model="draft"
            type="textarea"
            :rows="4"
            resize="none"
            placeholder="比如：先总结一下我的待办情况；或者：帮我把今天到期的任务都列出来。"
            @keydown.ctrl.enter.prevent="submitPrompt()"
          />
          <div class="composer-actions">
            <span class="muted">Ctrl + Enter 发送</span>
            <button class="pill-button primary" :disabled="sending" @click="submitPrompt()">
              {{ sending ? "发送中..." : "发送给 AI" }}
            </button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"
import { ElMessage } from "element-plus"

import { chatWithAssistant } from "@/api/assistant"


let messageId = 1

const allowActions = ref(false)
const sending = ref(false)
const draft = ref("")
const quickPrompts = [
  "先帮我总结一下当前待办情况",
  "今天我最应该先做什么",
  "帮我梳理一下逾期风险和下一步建议",
]

const messages = ref([
  {
    id: messageId++,
    role: "assistant",
    content:
      "我已经接入你的待办数据了。你可以直接问我任务总结、风险提醒、优先级建议；如果打开执行模式，我也可以帮你新建或更新待办。",
    actions: [],
  },
])

const buildHistory = () =>
  messages.value
    .filter((item) => item.role === "user" || item.role === "assistant")
    .slice(-4)
    .map((item) => ({ role: item.role, content: item.content }))

const appendMessage = (payload) => {
  messages.value.push({
    id: messageId++,
    actions: [],
    ...payload,
  })
}

const submitPrompt = async (content = draft.value) => {
  const prompt = content.trim()
  if (!prompt || sending.value) return

  const history = buildHistory()
  appendMessage({ role: "user", content: prompt })
  draft.value = ""
  sending.value = true

  try {
    const { data } = await chatWithAssistant({
      message: prompt,
      history,
      allow_actions: allowActions.value,
    })

    appendMessage({
      role: "assistant",
      content: data.reply,
      actions: data.executed_actions || [],
    })
  } catch (error) {
    const detail = error.response?.data?.detail || "AI 助手暂时不可用，请稍后重试。"
    appendMessage({
      role: "assistant",
      content: detail,
      actions: [],
    })
    ElMessage.error(detail)
  } finally {
    sending.value = false
  }
}

const handleQuickPrompt = (prompt) => {
  submitPrompt(prompt)
}
</script>

<style scoped>
.assistant-grid {
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 18px;
}

.assistant-toggle {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  min-width: 260px;
}

.helper-panel,
.chat-panel {
  padding: 22px;
}

.helper-panel {
  display: grid;
  align-content: start;
  gap: 14px;
}

.prompt-button {
  width: 100%;
  border: 1px solid rgba(18, 75, 108, 0.08);
  border-radius: 18px;
  padding: 16px;
  text-align: left;
  background: rgba(255, 255, 255, 0.72);
  color: var(--text);
  cursor: pointer;
}

.tip-block {
  margin-top: 10px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(18, 75, 108, 0.06);
}

.tip-block p {
  margin: 8px 0 0;
}

.chat-panel {
  display: grid;
  gap: 18px;
}

.chat-messages {
  display: grid;
  gap: 14px;
  min-height: 420px;
}

.message-card {
  padding: 18px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.78);
  border: 1px solid rgba(18, 75, 108, 0.08);
}

.message-card.user {
  background: rgba(18, 75, 108, 0.08);
}

.message-card.pending {
  border-style: dashed;
}

.message-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.message-card p {
  margin: 0;
  white-space: pre-wrap;
}

.action-list {
  display: grid;
  gap: 10px;
  margin-top: 14px;
}

.action-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(18, 75, 108, 0.05);
}

.composer {
  display: grid;
  gap: 14px;
}

.composer-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

@media (max-width: 1100px) {
  .assistant-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .page-header,
  .composer-actions {
    flex-direction: column;
    align-items: flex-start;
  }

  .assistant-toggle {
    min-width: 0;
  }
}
</style>
