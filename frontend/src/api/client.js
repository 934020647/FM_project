export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function parseJsonResponse(response, errorPrefix) {
  if (!response.ok) {
    throw new Error(`${errorPrefix}，状态码：${response.status}`)
  }
  return response.json()
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`)
  return parseJsonResponse(response, '后端健康检查失败')
}

export async function getModes() {
  const response = await fetch(`${API_BASE_URL}/api/modes`)
  return parseJsonResponse(response, '教学模式接口返回异常')
}

export async function getTasks(mode = 'math_grade_2') {
  const params = new URLSearchParams({ mode })
  const response = await fetch(`${API_BASE_URL}/api/tasks?${params.toString()}`)
  return parseJsonResponse(response, '题目列表接口返回异常')
}

export async function startTask(taskId) {
  const response = await fetch(`${API_BASE_URL}/api/start_task`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ task_id: taskId }),
  })
  return parseJsonResponse(response, '开始任务接口返回异常')
}

export async function mockChat(payload) {
  const response = await fetch(`${API_BASE_URL}/api/mock_chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return parseJsonResponse(response, 'Mock 讲题接口返回异常')
}

export async function mockEvaluate(payload) {
  const response = await fetch(`${API_BASE_URL}/api/mock_evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return parseJsonResponse(response, 'Mock 诊断接口返回异常')
}

export async function getUnclearBook() {
  const response = await fetch(`${API_BASE_URL}/api/unclear_book`)
  return parseJsonResponse(response, '讲不清本接口返回异常')
}

export async function clearUnclearBook() {
  const response = await fetch(`${API_BASE_URL}/api/clear_unclear_book`, {
    method: 'POST',
  })
  return parseJsonResponse(response, '清空讲不清本接口返回异常')
}

export async function getNextTask(payload) {
  const response = await fetch(`${API_BASE_URL}/api/next_task`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return parseJsonResponse(response, '推荐下一题接口返回异常')
}

export async function llmChat(payload) {
  const response = await fetch(`${API_BASE_URL}/api/llm_chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return parseJsonResponse(response, 'DeepSeek 讲题接口返回异常')
}

export async function llmEvaluate(payload) {
  const response = await fetch(`${API_BASE_URL}/api/llm_evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return parseJsonResponse(response, 'DeepSeek 诊断接口返回异常')
}

export async function getLlmStatus() {
  const response = await fetch(`${API_BASE_URL}/api/llm/status`)
  return parseJsonResponse(response, 'DeepSeek 配置状态接口返回异常')
}

export async function pingLlm(message = '请用一句话回复：DeepSeek 连接正常。') {
  const response = await fetch(`${API_BASE_URL}/api/llm/ping`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      model_preference: arguments[1] || localStorage.getItem('fm_model_preference') || undefined,
    }),
  })
  return parseJsonResponse(response, 'DeepSeek 连接测试接口返回异常')
}
