# 小老师 AI

小老师 AI 是一个基于费曼学习法的教育产品原型。产品核心不是让 AI 直接讲答案，而是让孩子通过“教会 AI 小同学”来检验自己是否真正理解。

当前版本是 Windows 11 本地开发版本，已完成 React + Vite 前端、FastAPI 后端、健康检查接口、小学二年级数学结构化题库、任务选择页、mock 讲题闭环、mock 费曼讲解指数、诊断报告、讲不清本、mock 个性化下一题推荐、第六阶段的 DeepSeek 智能模式接入、儿童友好产品体验成熟化、DeepSeek 讲题质量重构，以及“幼儿园启蒙”前端原型。

当前阶段继续本地开发，暂不部署阿里云。目标是先完成成熟、稳定、儿童友好的本地网页产品；Mock 模式保留为稳定演示 fallback，DeepSeek 模式用于真实智能链路调试与增强。

## 当前阶段功能

- 保留第一阶段首页和“检查后端连接”功能。
- 首页支持两个学习阶段入口：`Kindergarten启蒙`、`I want to learn STEM`。
- 原小学二年级数学讲题闭环已放入 `Learn Advanced STEM → Math → Mathematical Thinking`。
- 幼儿园启蒙不使用聊天，不调用 DeepSeek，不依赖后端，使用前端本地点击互动数据。
- 幼儿园启蒙包含 3 类活动：学汉字、学英文单词、学加减法，每类先提供 3 道本地题。
- 后端提供 8 道结构化二年级数学题，聚焦乘法意义和简单应用题。
- 前端可以展示教学模式和题目列表。
- 点击“开始讲题”后，前端展示静态讲题任务卡片。
- 任务卡片展示题目、知识点、讲题目标、AI 小同学开场白、初始误区、关键概念和评价关注点。
- 任务卡片内支持 mock 讲题对话：用户讲题、豆豆追问、用户补充解释、豆豆复述、用户确认完成。
- AI 听懂进度会从 20% 更新到 45%、80%、100%。
- 完成 mock 讲题闭环后，可以生成费曼讲解诊断报告。
- 诊断报告会自动把讲不清点沉淀到 mock 讲不清本。
- 支持查看和清空 mock 讲不清本。
- 诊断报告生成后，可以根据讲不清点推荐下一道题。
- 点击“开始推荐题”后，会进入推荐题的任务卡片并开始新一轮讲题。
- 任务卡片支持“Mock 稳定演示 / DeepSeek 智能模式”切换。
- DeepSeek 调用失败时会自动 fallback 到 mock，不影响本地演示。
- 首页新增本地调试面板，可检查 DeepSeek 配置状态并真实 ping DeepSeek API。
- DeepSeek 对话回复会在后端做完整句清洗，避免半句直接展示。
- 等待 DeepSeek 或 Mock 回复时，前端会显示“豆豆正在认真听”的思考气泡。
- 前端已调整为更儿童友好的暖色学习界面，本地调试面板默认折叠。
- 主流程增加四步学习进度条：选关卡、教豆豆、豆豆复述、小老师报告。
- 首页增加“今日小任务”，展示本次会话内已教会题数和小老师星星数。
- 题目列表改为 level-style 任务卡，显示 Level 标题、豆豆求助文案和完成状态。
- 任务页包装为 Little Classroom，主界面保留豆豆、题目、教会豆豆进度和对话输入。
- 二年级讲题页删除左侧“讲题小提示”列表，改为更简洁的“教会豆豆进度”。
- “教会豆豆进度”体现费曼学习法：答案、原因、纠错、复述 4 步，讲得清楚才是真的懂。
- 诊断报告在儿童侧显示为“小老师报告”，已掌握点、继续练习点和下一关推荐分区更清晰。
- 家长总结默认折叠为“给家长看的学习小结”，不打断孩子主流程。
- “讲不清本”在儿童侧显示为“继续练习”，文案更温和。
- DeepSeek fallback、API 地址、retry 等技术信息从儿童主界面弱化，主要保留在折叠的本地调试面板中。
- 小老师星星、完成题目状态仅使用前端本地 state 记录，刷新页面后会清空，当前不接数据库。
- 儿童主界面移除 Stable Doudou / Smart Doudou 模式选择，默认使用 Smart Doudou。
- 后端仍保留 mock fallback；DeepSeek 不可用时儿童侧只显示“豆豆打了个小嗝”的友好提示。
- `/api/llm_chat` 新增用户讲解质量分类：`empty`、`off_topic`、`too_short`、`answer_only`、`confused`、`partial`、`good`。
- `/api/llm_chat` 新增 `concept_state`，标记答案、几组、每组几个、重复加法、乘法意义、变式迁移是否已经讲清。
- 如果用户已经输入 `4+4+4`、`4＋4＋4`、`4加4加4`、`3个4` 等重复加法表达，豆豆不会再重复追问“能写成重复加法吗”。
- 豆豆不再按固定阶段机械推进；低质量输入会停留在当前阶段并继续引导。
- “豆豆学会啦！”不能从开头直接完成，需要至少 2 次用户讲解，并且当前进度达到 70% 或已经进入复述阶段。
- DeepSeek prompt 简化为只生成 1 到 2 句豆豆自然回复，阶段判断和推进由后端规则控制。
- DeepSeek 回归测试新增低质量输入用例，检查无效输入不能进入 `complete`。
- `/api/llm_chat` 已完成 DeepSeek 空内容专项排查：保留规则阶段判断，只让 DeepSeek 复述一条安全的豆豆短句草稿。
- 新增 DeepSeek chat raw 调试能力，可查看 `finish_reason`、`usage`、`content_length`、`raw_content_empty` 等字段。
- 新增 `/api/llm/chat_probe` 和 `/api/llm/chat_prompt_test`，用于对比不同 prompt 形态是否会触发空内容。
- 前端儿童主界面不再展示 DeepSeek fallback 技术提示；fallback reason 和 error 仅保留在折叠的本地调试面板。
- 豆豆追问策略新增 follow-up goal library：规则层先判断孩子讲清了什么，再决定下一步追问目标。
- `/api/llm_chat` 现在返回 `goal_type`、`goal_text` 和 `current_learning_goal`，前端会显示“豆豆现在正在学：……”。
- DeepSeek 只负责把规则层给出的下一步话术改写成自然、简短、可爱的豆豆语言，不负责决定阶段推进或是否完成。
- DeepSeek 输出后会经过追问质量护栏：如果漏掉关键追问或重复问已讲清内容，会自动使用规则草稿兜底。

## 本阶段更新：中文主导、低龄费曼闭环与物理/化学小闭环

- 全站儿童主界面改为中文主导，英文仅作为小字副标题保留，例如“幼儿园启蒙 / Kindergarten Starter”、“学进阶数理 / Advanced STEM Thinking”、“数学 / Math”、“物理 / Physics”、“化学 / Chemistry”。
- 首页主入口改为“幼儿园启蒙”和“我想学数理”，不再以英文作为主按钮文案。
- 首页“测评”模块已替换为“个人学习记录”，记录本次会话内答对题数、认识汉字数和学会知识点数。
- 幼儿园启蒙升级为本地规则版低龄费曼闭环：点答案、选原因、豆豆复述、获得星星。
- 幼儿园题目数据新增 `feynmanQuestion`、`explanationOptions`、`explanationAnswer`、`doudouRestate` 字段。
- 幼儿园只有进入 reward 阶段后才发星星和累计答对数；答错答案或答错原因时只给鼓励提示，不发星星。
- 接住小星星小游戏保留拖拽篮子和炸弹机制，并新增卡通爆炸动画：接到炸弹时出现 `💥`、舞台轻微抖动、篮子抖动，并显示中文失败卡片。
- “学进阶数理”包含数学、物理、化学三个标签页。数学保留原 DeepSeek 讲题闭环、报告、继续练习、推荐下一关。
- 物理/化学升级为前端规则版费曼学习小闭环：选择关卡、看生活场景、完成选择题、讲给豆豆听、豆豆追问/复述、生成小结。
- 物理/化学当前不调用 DeepSeek，不新增后端物理/化学接口；下一阶段可在不破坏数学链路的前提下接入模型。
- 本阶段仍不做数据库、登录、部署、语音模型、图片上传，不引入 React Router、UI 组件库或 Tailwind。

### 本阶段真实点击测试路径

1. 首页检查中文主导：打开 `http://localhost:5173`，确认“幼儿园启蒙”、“我想学数理”、“个人学习记录”、“已答对 / 已认识 / 已学会”均为中文主文案。
2. 幼儿园费曼闭环：进入“幼儿园启蒙”→“学汉字”→点正确答案→进入“豆豆老师的小问题”→点正确原因→豆豆复述→领取小星星。
3. 炸弹动画：幼儿园启蒙中用“仅测试：增加 5 颗星”解锁小游戏→进入“接住小星星”→拖动篮子→接到炸弹时出现卡通爆炸反馈和中文失败卡片。
4. 学进阶数理中文化：首页进入“我想学数理”，确认页面标题“学进阶数理”，标签为“数学 / 物理 / 化学”。
5. 物理小闭环：进入“物理”→选择第 1 关→完成选择题→输入一句解释→豆豆追问/复述→点击“豆豆学会啦”生成小结。
6. 化学小闭环：进入“化学”→选择第 1 关→完成选择题→输入一句解释→豆豆追问/复述→点击“豆豆学会啦”生成小结。
7. 数学回归：进入“数学”→选择原数学任务→输入 `4+4+4`→确认 DeepSeek 回复正常，并可继续生成小老师报告、继续练习和推荐下一关。

## 本地路径

```text
E:\Research_project\AIIC\FM
```

## 后端启动方法

在 Windows PowerShell 中执行：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 前端启动方法

另开一个 Windows PowerShell 窗口执行：

```bash
cd frontend
npm install
npm run dev
```

浏览器访问：

```text
http://localhost:5173
```

## .env 配置说明

前端环境变量示例：

```text
frontend/.env.example
```

```env
VITE_API_BASE_URL=http://localhost:8000
```

后端环境变量示例：

```text
backend/.env.example
```

```env
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-v4-flash
```

真实 API Key 只写入本地 `backend/.env`，不要提交到 GitHub。当前 LLM 提供方已切换为 DeepSeek；未配置或调用失败时自动 fallback 到 Mock 稳定演示。

DeepSeek 智能模式本地配置方法：

```text
backend/.env
E:\Research_project\AIIC\FM\backend\.env
```

```env
DEEPSEEK_API_KEY=sk-你的真实key
DEEPSEEK_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-v4-flash
```

后端调用参数已按 DeepSeek 示例配置为 `reasoning_effort=high`，并启用 `extra_body={"thinking":{"type":"enabled"}}`。

真实 `.env` 已被 `.gitignore` 忽略，不要提交。

修改 `.env` 后建议重启后端：

```bash
cd /d E:\Research_project\AIIC\FM\backend
.venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

PowerShell 查看中文和完整 JSON 时建议先设置 UTF-8：

```powershell
chcp 65001
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

## 后端接口

### GET /api/health

健康检查接口。

```bash
curl http://localhost:8000/api/health
```

预期返回：

```json
{
  "status": "ok",
  "service": "feynman-ai-backend",
  "message": "Backend is running."
}
```

### GET /api/modes

获取当前支持的教学模式。当前只返回“小学二年级数学”。

```bash
curl http://localhost:8000/api/modes
```

### GET /api/tasks

获取题目列表，可带 `mode=math_grade_2`。

```bash
curl "http://localhost:8000/api/tasks?mode=math_grade_2"
```

列表接口只返回题目摘要，不返回完整误区细节。

### POST /api/start_task

开始一道讲题任务，返回完整任务卡片数据。

```bash
curl -X POST http://localhost:8000/api/start_task ^
  -H "Content-Type: application/json" ^
  -d "{\"task_id\":\"math_g2_mul_001\"}"
```

返回数据包含 `answer` 供开发调试，但前端默认不展示标准答案。

### POST /api/mock_chat

不调用 DeepSeek 的 mock 讲题接口，根据当前题目的结构化字段返回固定追问、复述或完成提示。

PowerShell 测试示例：

```powershell
$body = @{
  task_id = "math_g2_mul_001"
  stage = "explain"
  messages = @(
    @{
      role = "student_teacher"
      content = "不是3+4，因为有3盒，每盒4支，就是4+4+4。"
    }
  )
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/mock_chat" -Method Post -ContentType "application/json" -Body $body
```

支持阶段：

- `explain`：第一次讲题后，豆豆根据误区追问。
- `follow_up`：用户补充解释后，豆豆复述自己的理解。
- `restate`：用户确认后，豆豆返回学会提示。
- `complete`：闭环已完成。

### POST /api/mock_evaluate

生成 mock 费曼讲解诊断报告，并自动把 `unclear_points` 写入 mock 讲不清本。

PowerShell 测试示例：

```powershell
$body = @{
  task_id = "math_g2_mul_001"
  completed = $true
  messages = @(
    @{ role = "student_teacher"; content = "不是3+4，因为有3盒，每盒4支。" },
    @{ role = "student_teacher"; content = "3表示盒数，4表示每盒数量。" },
    @{ role = "student_teacher"; content = "你学会了。" }
  )
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/mock_evaluate" -Method Post -ContentType "application/json" -Body $body
```

评分规则是稳定的 mock 规则：根据是否完成、用户讲解轮次和题目 ID 固定偏移生成分数，不调用真实模型。

### GET /api/unclear_book

获取 mock 讲不清本。

```bash
curl http://localhost:8000/api/unclear_book
```

### POST /api/clear_unclear_book

清空 mock 讲不清本，方便演示。

```bash
curl -X POST http://localhost:8000/api/clear_unclear_book
```

当前讲不清本使用后端内存列表保存，服务重启后记录会清空。

### POST /api/next_task

根据当前题目和诊断报告推荐下一道 mock 个性化讲题任务。

PowerShell 测试示例：

```powershell
$body = @{
  current_task_id = "math_g2_mul_001"
  report = @{
    knowledge_point = "乘法的意义"
    unclear_points = @("对3×4和4×3在具体情境中的区别还可以继续加强")
    next_suggestion = "继续练习几组几个，并尝试用画图方式解释。"
  }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/next_task" -Method Post -ContentType "application/json" -Body $body
```

mock 推荐规则：

- 讲不清点包含 `3×4`、`4×3`、`情境区别` 或 `因子含义` 时，优先推荐“乘法交换律在情境中的区别”。
- 讲不清点包含“几组几个”时，优先推荐“几组几个”。
- 当前题是“乘法的意义”时，默认推荐“几组几个”。
- 当前题是“几组几个”时，默认推荐“乘法和加法的区别”。
- 如果无法匹配薄弱点，则按题库顺序推荐下一题。
- 不推荐当前题本身，除非题库里没有其他题。

### GET /api/llm/status

只检查 DeepSeek 本地配置，不真实调用模型。用于确认 `backend/.env` 是否存在、是否读取到 API Key、当前 `base_url`、`model_name` 和 `temperature`。

```powershell
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/llm/status"
$response | ConvertTo-Json -Depth 10
```

返回中只会展示 API Key preview，不会返回完整 Key。

### POST /api/llm/ping

真实调用 DeepSeek API，用于确认模型是否真的可用。该接口失败时不 fallback 到 Mock，而是返回清晰错误，方便定位 Key、Base URL、模型名或网络问题。

```powershell
$body = @{
  message = "请用一句话回复：DeepSeek连接正常。"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/llm/ping" -Method Post -ContentType "application/json" -Body $body
```

成功时返回 `status=llm`；失败时返回 `status=error` 和已遮蔽 API Key 的错误原因。

### POST /api/llm_chat

DeepSeek 版 AI 小同学对话接口。后端会把前端传入的 `student_teacher` / `ai_student` 转换为标准 OpenAI-compatible 消息，不会把自定义 role 直接发送给模型。

当前稳定性策略：

- 使用短 system prompt 和短 user prompt，避免一次塞入过多约束。
- 检测 DeepSeek 空内容、空白内容和异常。
- 第一次空内容时，不立即 fallback，而是使用更轻量 prompt 重试一次。
- 第二次仍失败时才 fallback 到 Mock。
- 正常和 fallback 都会返回安全 `debug` 摘要，不包含完整 prompt 和 API Key。
- `temperature` 固定为 `1.0`。

PowerShell 测试示例：

```powershell
chcp 65001
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$body = @{
  task_id = "math_g2_mul_001"
  stage = "explain"
  use_llm = $true
  messages = @(
    @{ role = "student_teacher"; content = "不是3+4，因为有3盒，每盒4支，是4+4+4，所以是12。" }
  )
} | ConvertTo-Json -Depth 5

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/llm_chat" -Method Post -ContentType "application/json" -Body $body
$response | ConvertTo-Json -Depth 10
$response.status
$response.reply
$response.debug
```

返回示例字段：

```json
{
  "status": "llm",
  "reply": "我试着说：有3盒，每盒4支，所以要想成4+4+4，对吗？",
  "retry_used": true,
  "debug": {
    "stage": "explain",
    "model_name": "deepseek-v4-flash",
    "message_count": 2,
    "prompt_chars": 420,
    "reply_chars": 28,
    "retry_used": true,
    "raw_content_empty": false
  }
}
```

### POST /api/llm/chat_debug

轻量 DeepSeek 豆豆对话调试接口，不依赖完整题目流程。

```powershell
$body = @{
  message = "不是3+4，因为有3盒，每盒4支，是4+4+4。"
} | ConvertTo-Json -Depth 5

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/llm/chat_debug" -Method Post -ContentType "application/json" -Body $body
$response | ConvertTo-Json -Depth 10
```

### POST /api/llm/chat_probe

DeepSeek chat 极简探针接口，用稳定中文短 prompt 测试模型是否能返回真实内容。该接口不走 mock fallback，方便确认 DeepSeek raw 返回是否为空。

```powershell
$body = @{
  message = "不是3+4，因为有3盒，每盒4支，是4+4+4。"
} | ConvertTo-Json -Depth 5

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/llm/chat_probe" -Method Post -ContentType "application/json" -Body $body
$response | ConvertTo-Json -Depth 10
```

重点看：

- `status`：`llm` 表示 DeepSeek 返回了非空内容。
- `debug.finish_reason`：如果是 `length` 且 `content_length=0`，说明模型耗尽输出 token 但没有产出 `message.content`。
- `debug.raw_content_empty`：是否为空内容。

### POST /api/llm/chat_prompt_test

DeepSeek chat prompt 变体测试接口，用于对比不同 prompt 写法。

```powershell
$body = @{
  message = "应该是4+4+4"
  variant = "plain"
} | ConvertTo-Json -Depth 5

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/llm/chat_prompt_test" -Method Post -ContentType "application/json" -Body $body
$response | ConvertTo-Json -Depth 10
```

当前支持：

- `plain`
- `doudou_simple`
- `doudou_structured`

这些接口只用于本地排查，不改变儿童主流程。

## DeepSeek Chat 空回复排查结论

本次定位结论：

- 不是 API Key、Base URL、模型名或网络配置问题：`/api/llm/status` 正常，`/api/llm/ping` 可返回 `status=llm`。
- 不是前端 payload role 问题：前端只把 `student_teacher` 历史发给后端，后端统一转为 OpenAI-compatible messages。
- 不是响应解析过严：raw debug 可看到 `content_length=0` 和 `raw_content_empty=true`。
- 主要原因是 DeepSeek chat 对较复杂角色扮演 prompt、英文 prompt 或较低 `max_tokens` 敏感，曾出现 `finish_reason=length` 但 `message.content` 为空。
- 修复策略是把 `/api/llm_chat` 的 prompt 收窄为“一句中文短句复述安全草稿”，阶段判断、进度、是否完成都继续由后端规则控制。
- 最新调整：低质量输入不再常规显示 `rule_precheck`。过去 `是的`、`不知道`、`12`、`3+4=12` 等输入会被规则层提前拦截，导致 `llm_raw_reply` 为空、用户看不到 DeepSeek 是否真的参与。现在除完全空输入外，低质量输入也会尽量调用 DeepSeek，让模型生成自然、温和的引导语；规则草稿只保留为空输入直返或 DeepSeek 调用失败后的 fallback。

`llm_trace.used_llm` 用于判断 DeepSeek 是否真的参与：

- `used_llm=true`：已调用 DeepSeek，调试面板会展示 `llm_raw_reply`、`finish_reason`、`content_length`。
- `used_llm=false`：没有调用 DeepSeek，通常是完全空输入，`final_reply_source=rule_draft`，`prompt_variant=rule_empty_fallback`。

`prompt_variant` 当前含义：

- `few_shot_doudou_v1`：正常讲题输入，使用二年级豆豆 few-shot prompt。
- `low_quality_guidance_v1`：低质量但非空输入，例如“是的”“不知道”“你在说什么”，仍调用 DeepSeek 生成温和引导。
- `answer_only_guidance_v1`：只说答案，例如“12”，仍调用 DeepSeek 追问方法。
- `confused_guidance_v1`：概念混乱输入，例如“3+4=12”，仍调用 DeepSeek 进行温和纠偏。
- `rule_empty_fallback`：完全空输入，规则层直接给出引导，模型不参与。

开发调试面板会突出显示 `DeepSeek called` 或 `DeepSeek not called, using rule guidance`，同时展示最终来源 `final_reply_source`。

Prompt 位置：

- DeepSeek chat 主 prompt：`backend/services/llm_chat_service.py` 中的 `build_doudou_chat_prompt`。
- DeepSeek chat retry prompt：`backend/services/llm_chat_service.py` 中的 `_build_retry_messages`。
- DeepSeek chat prompt 变体：`backend/services/llm_chat_service.py` 中的 `build_prompt_variant_messages`。
- DeepSeek 诊断短 prompt：`backend/services/llm_evaluation_service.py` 中的 `_build_summary_messages`。
- DeepSeek 连接 ping prompt：`backend/main.py` 中的 `/api/llm/ping`。

## Doudou Follow-Up Strategy

豆豆追问不再只靠 DeepSeek 自由发挥，而是拆成四层：

```text
Rule layer：根据 concept_state 和 quality 判断孩子已经讲清什么
Strategy layer：选择 goal_type 和 goal_text
DeepSeek layer：把下一步话术改写成自然豆豆语言
Test layer：回归测试检查 goal_type、禁止重复追问、空回复和阶段推进
```

`goal_type` 当前包含：

- `quantity_identification`：先找题目里有几组、每组几个。
- `repeated_addition_check`：请孩子说成几个相同的数相加。
- `misconception_check`：孩子已经说出 `4+4+4` 后，追问为什么不能直接算 `3+4`。
- `variant_transfer`：追问交换组数和每组数量后，故事是否一样。
- `doudou_restate`：豆豆复述自己听懂的步骤，请孩子确认。
- `gentle_restart`：孩子说“不知道”等低质量输入时，降低难度重新引导。
- `answer_explanation`：孩子只说答案时，追问为什么是这个答案。

`concept_state` 对追问的影响：

- `groups_identified=false`：优先问数量识别。
- `each_group_identified=false`：继续问每组有几个。
- `repeated_addition_given=false`：问能否说成重复加法。
- `repeated_addition_given=true`：禁止再问“能不能写成重复加法”，改问为什么不能 `3+4`。
- `variant_transfer_checked=true`：进入豆豆复述。

本阶段核心示例：

```text
孩子：应该是4+4+4
豆豆：我明白4+4+4啦，是把4支彩笔加了3次。那为什么不能直接算3+4呢？

孩子：12
豆豆：答案我听到啦，可是我还不知道方法。你能告诉我为什么是这个答案吗？

孩子：不知道
豆豆：没关系，我们慢慢来。你先帮我找一找，题目里说的是“每盒4支”吗？
```

低质量输入也应调用 DeepSeek 的示例：

```text
孩子：是的
豆豆：没关系，我们一步一步来。你先帮我找一找，题目里有几盒彩笔呀？

孩子：3+4=12
豆豆：我有点糊涂啦，3+4不是12。我们先看看每盒彩笔有几支呢？
```

代码位置：

- follow-up goal library：`backend/services/llm_chat_service.py` 中的 `select_question_goal`。
- `goal_type` 绑定 `next_stage`：`backend/services/llm_chat_service.py` 中的 `_decide_next_step`。
- DeepSeek 自然化 prompt：`backend/services/llm_chat_service.py` 中的 `build_doudou_chat_prompt`。
- 追问质量护栏：`backend/services/llm_chat_service.py` 中的 `_repair_reply_for_goal`。
- 前端当前学习目标：`frontend/src/App.jsx` 中的 `getCurrentLearningGoal` 和任务页进度条下方提示。

## Local DeepSeek Multi-Round Stability Regression Test

本地 DeepSeek 多轮稳定性回归测试用于验证 `explain → follow_up → restate` 三个阶段是否稳定返回完整、短句、符合豆豆角色的回复。

### 1. 启动后端

```bash
cd /d E:\Research_project\AIIC\FM\backend
.venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 2. 运行回归脚本

打开另一个终端：

```bash
cd /d E:\Research_project\AIIC\FM\backend
.venv\Scripts\activate
python tests\run_llm_regression.py
```

测试用例文件：

```text
backend/tests/llm_cases.json
```

当前覆盖：

- `stage=explain`，孩子解释较清楚。
- `stage=explain`，孩子只给答案。
- `stage=follow_up`，孩子补充说明。
- `stage=follow_up`，孩子解释不完整。
- `stage=restate`，孩子确认豆豆是否学会。
- 低龄表达：“我也不知道，反正就是12。”
- 追问质量：`4+4+4` 后必须进入 `misconception_check` 或更高阶目标，不能再问重复加法。
- 追问质量：只说 `12` 必须进入 `answer_explanation`，不能直接说学会。
- 追问质量：`不知道` 必须进入 `gentle_restart`，不能推进完成。
- 追问质量：解释 `3` 和 `4` 的含义后，必须进入重复加法或误区检查。
- 追问质量：解释 `3个4` 和 `4个3` 不同后，必须进入 `doudou_restate`。

### 3. 通过标准

建议通过标准：

```text
llm_success >= 80%
empty_reply = 0
incomplete_sentence = 0
explain / follow_up / restate 每个阶段至少有一个 status=llm
```

脚本会输出：

- total cases
- llm success count
- fallback count
- empty reply count
- incomplete sentence count
- raw empty count
- prompt probe status
- prompt variant status
- main llm chat status
- warnings
- failed cases
- goal types

前端真实点击测试路径：

```text
Path A：小学二年级数学完整路径
首页 → 小学二年级数学 → Level 1 → 输入“应该是4+4+4”
→ 验证豆豆不再问重复加法，而是追问为什么不能3+4
→ 继续讲解 → 生成小老师报告 → 继续练习 → 推荐下一关

Path B：低质量输入路径
Level 1 → 输入“不知道” → 验证 gentle restart
→ 输入“12” → 验证 answer explanation

Path C：Kindergarten启蒙路径
首页 → Kindergarten启蒙 → 汉字/英文/加减法活动 → 错答鼓励 → 答对加星 → 下一题
```

本次通过结果摘要：

```text
probe_status=llm
plain_variant_status=llm
doudou_simple_variant_status=llm
doudou_structured_variant_status=llm
main_llm_chat_status=llm
empty_reply=0
raw_empty=0
mock_fallback_count=0
used_llm_count 应明显大于 not_used_llm_count
low_quality_llm_success_count >= 4
prompt_variant_counts 包含 low_quality_guidance_v1 / answer_only_guidance_v1 / confused_guidance_v1
failed_probes=none
failed_cases=none
```

### 4. 失败处理

如果回归失败，优先检查：

- `GET /api/llm/status`
- `POST /api/llm/ping`
- `backend/.env` 是否存在并读取到 Key
- `/api/llm_chat` 返回的 `fallback_reason`
- `/api/llm_chat` 返回的 `debug.retry_used`
- `debug.prompt_chars` 是否过长
- 是否需要继续简化 prompt
- 是否需要缩短用户输入或改成结构化摘要

### POST /api/llm_evaluate

DeepSeek 版费曼讲解诊断接口。模型返回合法 JSON 时使用 `status=llm`；模型不可用或 JSON 解析失败时 fallback 到 mock 诊断，并继续自动沉淀讲不清本。fallback 时会返回 `error` 与 `fallback_reason`。

PowerShell 测试示例：

```powershell
$body = @{
  task_id = "math_g2_mul_001"
  completed = $true
  use_llm = $true
  messages = @(
    @{ role = "student_teacher"; content = "不是3+4，因为有3盒。" },
    @{ role = "student_teacher"; content = "每盒4支，就是3个4。" }
  )
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/llm_evaluate" -Method Post -ContentType "application/json" -Body $body
```

## 前端操作说明

1. 打开 `http://localhost:5173`。
2. 在首页点击“检查后端连接”，确认后端返回内容能显示。
3. 在首页“本地调试面板”点击“检查 DeepSeek 配置”，查看 `.env`、API Key preview、base_url、model_name 和 temperature。
4. 点击“测试 DeepSeek 连接”，查看 `/api/llm/ping` 返回的真实 DeepSeek 状态、回复或错误原因。
5. 首页选择学习阶段：“幼儿园启蒙”或“小学二年级数学”。
6. 点击“小学二年级数学”或“开始当小老师”进入任务列表。
7. 查看“小学二年级数学”和 8 个 level-style 小关卡。
8. 点击任意题目的 “Start this level”。
9. 页面进入 Little Classroom，展示今日题目、豆豆同学开场白、初始误区和“教会豆豆进度”。
10. 任务卡片默认使用 Smart Doudou，儿童主界面不再显示 Stable Doudou 选择按钮。
11. 在“讲给豆豆听”中输入第一次讲题解释，点击 “Tell Doudou”。
12. 豆豆返回追问后，再输入补充解释并发送。
13. 豆豆复述后，点击“豆豆学会啦！”。如果讲解太少，豆豆会提示还想再听一个小步骤。
14. 页面显示完成提示，并给本次会话增加 1 颗小老师星星。
15. 点击“生成小老师报告”，查看费曼讲解指数、已掌握点、继续练习点和下一步建议。
16. 点击“给家长看的学习小结”可展开家长总结。
17. 点击“继续练习”，查看自动沉淀的继续练习记录。
18. 点击“清空练习记录”，清空当前 mock 演示记录。
19. 点击“推荐下一关”，查看推荐题目、推荐理由和下一题讲解重点。
20. 点击“开始下一关”，进入推荐题的新任务卡片。
21. 点击“幼儿园启蒙”进入图形点击活动页，选择“学汉字 / 学英文单词 / 学加减法”。
22. 在幼儿园启蒙中点击答案，答对获得小星星，答错会出现鼓励提示；点击“下一个”进入下一题。
23. DeepSeek 模式失败时，儿童主界面只显示豆豆打了个小嗝并继续回答，技术细节保留在调试信息中。
24. 等待豆豆回复时，会出现“豆豆正在认真听你的讲解……”动画气泡。
25. 首页“开发调试”默认折叠，点击后可查看后端、DeepSeek 配置和 ping 状态。

Mock 与 DeepSeek 的关系：

- Mock 模式：稳定演示模式，保证产品闭环可跑通。
- DeepSeek 模式：儿童主流程默认使用的智能增强模式，用于生成更自然的追问和诊断。
- 如果 DeepSeek 不可用，系统自动 fallback 到 Mock，不影响演示。
- Stable Doudou 不再作为儿童主界面按钮出现，但后端 mock fallback 能力仍保留。

## 题库位置

```text
backend/data/questions.json
```

首版 8 道题覆盖：

- 乘法表示重复加法。
- 几组几个。
- 乘法和加法的区别。
- 乘法交换律在情境中的区别。
- 简单购物应用题。
- 简单分组应用题。
- 简单倍数问题。
- 稍微有挑战的综合应用题。

## 幼儿园启蒙数据位置

```text
frontend/src/data/kindergartenActivities.js
```

当前为前端本地数据，不新增后端接口，不调用 DeepSeek。三类活动分别是：

- 学汉字：看图选择“日 / 月 / 山”等汉字。
- 学英文单词：看图选择 `cat / dog / sun` 等单词。
- 学加减法：用苹果、气球、小鱼等图形做简单加减。

## Build 验证

前端构建命令：

```bash
cd frontend
npm run build
```

构建成功后会生成：

```text
frontend/dist/index.html
```

## 当前尚未实现的功能

- 数据库存储。
- 更深入的 DeepSeek 多轮推理与稳定性优化。
- 真实智能推荐。
- 持久化讲不清本。
- 持久化小老师星星和完成题目状态。
- 成长报告。
- 数据库、登录、支付。
- 后端语音识别、图片、多模态能力。
- 阿里云、Nginx、systemd 或任何远程部署。

## 下一阶段开发计划

下一阶段建议继续做本地产品成熟化：先把 DeepSeek 智能讲题从“复述安全草稿”逐步扩展到“更自然的追问生成”，同时保留当前 probe/regression 作为防回退工具；也可以准备本地演示脚本。当前策略仍是继续 Windows 11 本地开发，暂不部署阿里云。

## 本阶段更新：历史感知豆豆与幼儿园星星小游戏

### 新模型可用性检查

后端模型配置由 `backend/llm_client.py` 读取。优先读取 `backend/.env` 中的 `MODEL_NAME`，兼容旧的 `DEEPSEEK_MODEL_NAME`。不要把真实 Key 写入 `.env.example` 或代码。

本地检查：

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/llm/status" -Method Get
Invoke-RestMethod -Uri "http://localhost:8000/api/llm/ping" -Method Post -ContentType "application/json" -Body "{}"
```

`/api/llm/status` 会显示 `has_api_key`、`api_key_preview`、`base_url`、实际读取的 `model_name`。`/api/llm/ping` 不做 fallback，用来判断当前模型是否真正可用。

### 完整对话历史注入

`/api/llm_chat` 现在会接收前端传入的豆豆与用户完整对话历史，并在后端压缩成中文自然语言上下文后注入 prompt。调试面板会显示：

- `model_name`
- `prompt_variant=history_aware_doudou_v1`
- `used_history`
- `history_turns_used`
- `history_chars`
- `prompt_chars`
- `similar_reply_retry_used`

代码位置：

- Chat prompt location: `backend/services/llm_chat_service.py -> build_doudou_chat_prompt()`
- Dialogue history compression location: `backend/services/llm_chat_service.py -> build_compact_dialogue_context()`
- Reply similarity check location: `backend/services/llm_chat_service.py -> is_too_similar_to_recent_ai()`
- Model config read location: `backend/llm_client.py`

`history_aware_doudou_v1` 的核心目标是让豆豆根据“当前题目、初始误区、讲题目标、已讲清/未讲清概念、当前费曼阶段、追问目标、最近 8 轮对话、用户最新输入”生成下一句话，而不是只看最后一句。

### 幼儿园星星解锁小游戏

幼儿园启蒙模式新增本地奖励闭环：

```text
答对题目获得 1 颗星星
每累计 5 颗星星解锁 1 次小游戏机会
点击“玩一次接住小星星”进入小游戏
在 15 秒内移动篮子接住连续落下的小星星，结算后机会 -1
```

小游戏只用 React state 和 CSS 实现，不接后端、不持久化，刷新页面会清空。幼儿园界面有“仅测试：增加 5 颗星”本地测试按钮，用于快速验证解锁流程，后续正式版本可以移除。

### UI 简化

- 首页主入口聚焦“幼儿园启蒙 / 小学二年级数学”，隐藏原来的主按钮“开始当小老师 / 检查后端”。
- 后端健康检查、DeepSeek 配置和 ping 保留在折叠的“开发调试”面板。
- 顶部“选关卡 → 教豆豆 → 豆豆复述 → 小老师报告”流程条已移除，不再占用儿童主界面。
- 小学二年级数学页面改为更简洁的“豆豆小课堂”，主界面只突出题目、豆豆状态、听懂进度、对话和输入框。

### 本阶段回归验证

后端回归脚本：

```bash
cd backend
python tests\run_llm_regression.py
```

本阶段验收关注：

```text
failed_cases=none
empty_reply=0
mock_fallback=0
used_history_count >= 正常对话 case 数
prompt_variant_counts 包含 history_aware_doudou_v1
```

真实浏览器点击测试路径：

1. 首页打开开发调试，检查模型配置和 ping。
2. 进入小学二年级数学，连续输入“好像不对 / 有3盒彩笔 / 有4支彩笔”，确认豆豆基于历史继续追问。
3. 展开任务页开发调试，确认 `used_history=true`、`history_turns_used>0`、`prompt_variant=history_aware_doudou_v1`、`model_name` 为当前 `.env` 模型。
4. 回到首页进入幼儿园启蒙，使用测试按钮加 5 星，进入 Catch the Star，先点普通星再点发光星，确认小游戏可完成。
5. 执行 `npm run build` 并确认 `frontend/dist/index.html` 存在。

## 本阶段更新：豆豆老师卡通入口与动态接星星小游戏

### 首页豆豆老师入口

首页已经从工程演示入口改为儿童学习产品入口：

- 首屏主体是“豆豆老师”卡通形象，使用 emoji + CSS 绘制，无外部图片资源。
- 首页只保留两个大对话框入口：
  - 今天我想学幼儿园启蒙
  - I want to learn STEM
- “开始当小老师 / 检查后端”不再作为儿童主界面的主按钮出现。
- 后端健康检查、DeepSeek 配置和 ping 仍保留在折叠的“开发调试”区域。

### 幼儿园启蒙 UI

幼儿园启蒙页也改为豆豆老师陪伴式界面：

- 顶部显示返回首页、答对次数、小星星和小游戏机会。
- 中间显示豆豆老师卡通形象和提示气泡。
- “学汉字 / 学英文单词 / 学加减法”改为三张大对话框入口。
- 幼儿园主流程和小游戏 UI 文案已中文化；英文单词题中的 `cat / dog / sun` 作为学习内容保留。
- 每答对 1 题获得 1 颗小星星，每 5 颗星解锁 1 次小游戏机会。

### 动态接住小星星

小游戏从静态点星星升级为动态接星星：

```text
点击“玩一次接住小星星”
星星从顶部落下
孩子点击“左边 / 中间 / 右边”移动篮子
2.2 秒后根据篮子位置判定成功或失败
完成一局后小游戏机会 -1
```

实现位置：

- 小游戏状态和逻辑：`frontend/src/App.jsx`
- 下落星星、篮子移动和成功/失败动画：`frontend/src/App.css`

小游戏只使用 React state、`setTimeout` 和 CSS keyframes，不接后端、不使用游戏库。

### 二年级豆豆小课堂 UI

小学二年级数学页面保留完整闭环和 DeepSeek 调用，但界面进一步简化：

- 侧边加入豆豆老师卡通形象和状态气泡。
- “教会豆豆进度”简化为柔和进度条和一句提示。
- 聊天区和输入框更突出。
- 顶部流程条继续隐藏。
- 开发调试面板默认折叠，保留 `used_history`、`history_turns_used`、`model_name` 等调试字段。

### 本阶段真实点击测试路径

1. 首页确认豆豆老师卡通形象和两个对话框入口。
2. 进入幼儿园启蒙，确认三种学习模式是对话框入口，小游戏机会文案为中文。
3. 使用“仅测试：增加 5 颗星”解锁小游戏，点击“玩一次接住小星星”。
4. 观察星星下落，点击“左边 / 中间 / 右边”移动篮子，等待成功或失败反馈。
5. 返回首页进入小学二年级数学，选择第 1 关，确认豆豆小课堂页面简洁且调试面板默认折叠。
6. 输入 `应该是4+4+4` 并发送，确认 DeepSeek 正常回复。

当前仍未实现：数据库、登录、部署、后端语音识别、图片上传、更多年级和更多题库。

## 本阶段更新：15 秒接星星小游戏与语音输入原型

### 动态接住小星星 2.0

幼儿园启蒙的小游戏从“一次只接一颗星星”升级为 15 秒计时小游戏：

- 每局持续 15 秒；
- 星星会连续从左边 / 中间 / 右边三条轨道落下；
- 孩子点击“左边 / 中间 / 右边”移动小篮子；
- 星星落到底部时，如果篮子在同一条轨道，就算接住；
- 每接住 1 颗星星得 1 分；
- 漏接不扣分；
- 结算时显示本轮接住了几颗星星；
- 开始小游戏时扣减 1 次小游戏机会，结束后不会返还；
- 原有规则保留：每累计 5 颗小星星解锁 1 次小游戏机会。

实现位置：

- 小游戏状态与计时逻辑：`frontend/src/App.jsx`
- 小游戏动画、车道、篮子和结算卡片样式：`frontend/src/App.css`

### 小学二年级数学讲题页优化

小学二年级数学讲题页继续保留 DeepSeek 对话、历史感知 prompt、报告、继续练习和推荐下一题功能，同时进一步降低界面复杂度：

- 外层改成更柔和的“豆豆小课堂”背景；
- 左侧突出豆豆老师、当前题目和听懂进度；
- 右侧对话区固定适中高度，内容多时内部滚动；
- 豆豆消息增加小头像，用户消息右对齐；
- 输入区域改为文本框 + 语音按钮 + 发送按钮的清晰结构；
- 开发调试面板仍默认折叠，不影响儿童主流程。

### 浏览器语音输入原型

本阶段只实现浏览器侧语音识别原型，使用 Web Speech API：

```javascript
window.SpeechRecognition || window.webkitSpeechRecognition
```

交互规则：

- 点击“🎙️ 说给豆豆听”开始识别；
- 按钮显示“正在听你说……”；
- 识别结果只填入讲题输入框；
- 不会自动发送；
- 孩子可以修改文字，再手动点击“讲给豆豆听”；
- 如果浏览器不支持，会显示“当前浏览器暂不支持语音输入，可以先用键盘输入。”；
- 如果没有听清或麦克风权限被拒绝，会显示对应提示。

当前没有实现后端语音识别、语音模型、录音上传或持久化。

### 本阶段真实点击测试路径

1. 打开 `http://localhost:5173`。
2. 进入“幼儿园启蒙”，使用“仅测试：增加 5 颗星”获得 1 次小游戏机会。
3. 点击“玩一次接住小星星”，确认有倒计时、连续落星、得分和结算卡片。
4. 拖动小篮子，确认可以接住多颗星星并躲开炸弹。
5. 返回首页进入“小学二年级数学”，选择第 1 关。
6. 确认讲题页有豆豆老师卡通形象、对话区、语音按钮、发送按钮和折叠调试面板。
7. 输入 `4+4+4` 后发送，确认 DeepSeek 正常回复。
8. 如果当前浏览器支持 Web Speech API，点击语音按钮确认识别结果只填入输入框；如果不支持，确认显示兼容提示且页面不报错。

## 本阶段更新：STEM 入口、拖拽小游戏与个人学习记录原型

### 首页入口调整

首页两个主入口调整为：

- `Kindergarten启蒙`：保留汉字、英文单词、简单加减法启蒙。
- `I want to learn STEM`：进入 `Learn Advanced STEM` 页面。

原来的小学二年级数学闭环没有删除，而是放入：

```text
Learn Advanced STEM → Math → Mathematical Thinking
```

前端儿童可见文案会使用 `Learn Advanced STEM`、`Mathematical Thinking`、`STEM Little Classroom`，后端接口和题库文件名暂时保持原样。

### Learn Advanced STEM

`Learn Advanced STEM` 仍是单页面状态切换，不使用 React Router。页面包含三个标签：

- `Math`：复用原有讲题闭环、DeepSeek 对话、报告、继续练习和推荐下一题。
- `Physics`：纯前端本地互动题，包含影子、磁铁、沉浮三个日常场景。
- `Chemistry`：纯前端本地互动题，包含冰和水、糖溶解、颜色混合三个安全日常场景。

物理和化学题目数据位置：

```text
frontend/src/data/advancedScienceActivities.js
```

### 个人学习记录原型

首页开发调试面板上方显示 `个人学习记录` 原型模块：

- 显示本次会话内 `已答对`、`已认识`、`已学会` 三个指标；
- 幼儿园答对、物理/化学答对、Math 完成一个讲题挑战都会增加本地正确数；
- 幼儿园汉字活动完成后会累计认识汉字数；
- 完成带知识点的活动后会累计学会知识点数；
- 记录只保存在前端本地 state，刷新页面后会清空，当前不接数据库。

### 拖拽版接住小星星

小游戏从三按钮移动升级为横向拖拽：

- 鼠标或触控按住游戏区拖动篮子；
- 星星和炸弹从上方随机横向位置落下；
- 接到星星得 1 分；
- 接到炸弹会爆炸，游戏立即失败并结束；
- 每局开始扣减 1 次小游戏机会；
- 每累计 5 颗幼儿园小星星仍解锁 1 次小游戏机会。

### 本阶段真实点击测试路径

1. 首页确认 `Kindergarten启蒙 / I want to learn STEM` 两个入口。
2. 首页确认 `个人学习记录` 在开发调试上方，并显示已答对、已认识、已学会。
3. 进入 `I want to learn STEM`，确认 `Math / Physics / Chemistry` 三个标签。
4. 在 Physics 和 Chemistry 中各完成一道本地互动题，确认正确数增加。
5. 进入 Kindergarten启蒙，完成一道题，确认星星和正确数增加。
6. 使用测试按钮增加 5 颗星，进入拖拽版小游戏，确认可拖动篮子、星星连续下落、炸弹出现、机会扣减。
7. 进入 `Learn Advanced STEM → Math`，打开 Level 1，输入 `4+4+4`，确认 DeepSeek 正常回复。
8. 展开调试面板，确认 `history_aware_doudou_v1`、`used_history`、`model_name` 仍可见。

## 本阶段修复：本地运行链路与数学闭环回归

本次排障优先恢复本地可访问状态，再回归验证“学进阶数理 → 数学”的原小学二年级讲题闭环。

### localhost:5173 无法访问的根因

本次检查发现前端关键文件和 `package.json` 脚本均正常，`npm run build` 也可以通过。`http://localhost:5173/` 无法访问的直接根因是本机没有正在监听 `5173` 端口的 Vite dev server；同时后端 `8000` 端口也没有运行中的 FastAPI 服务。

修复方式是重新启动本地开发服务：

```powershell
cd E:\Research_project\AIIC\FM\backend
.venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

```powershell
cd E:\Research_project\AIIC\FM\frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

启动后访问：

```text
http://localhost:5173/
```

如果 Windows PowerShell 中接口返回的中文看起来乱码，优先以浏览器页面渲染和 UTF-8 文件内容为准；本项目源码与 `PRODUCT PLAN.md` 当前按 UTF-8 读取正常。

### 后端接口回归

本次已验证：

- `GET /api/health` 正常；
- `GET /api/modes` 正常；
- `GET /api/tasks?mode=math_grade_2` 返回 8 道数学题；
- `POST /api/start_task` 可以进入指定数学任务；
- `GET /api/llm/status` 正常读取 DeepSeek 配置，当前模型为 `deepseek-v4-pro`；
- `POST /api/llm_chat` 可在数学讲题页真实返回豆豆回复。

### 数学闭环回归路径

真实浏览器点击路径：

1. 打开 `http://localhost:5173/`。
2. 点击 `我想学数理`。
3. 确认进入 `学进阶数理`，默认显示 `数学 / Math`。
4. 确认数学任务列表显示 8 道题。
5. 点击第 1 关 `开始讲给豆豆听`。
6. 在讲题页输入 `4+4+4` 并点击 `讲给豆豆听`。
7. 确认 DeepSeek 返回豆豆追问。
8. 展开 `开发调试`，确认：
   - `used_llm=true`
   - `model_name=deepseek-v4-pro`
   - `prompt_variant=history_aware_doudou_v1`
   - `used_history=true`
9. 继续补充解释并点击 `豆豆学会啦！`。
10. 点击 `生成小老师报告`，确认报告可见。
11. 点击 `继续练习`，确认讲不清本练习区域可见。
12. 点击 `推荐下一关`，确认推荐卡片可见。
13. 点击 `开始下一关`，确认进入新数学任务卡片。

### 其他功能回归路径

幼儿园启蒙：

1. 返回首页，进入 `幼儿园启蒙`。
2. 进入 `学汉字`。
3. 选择正确答案后，继续选择正确原因。
4. 点击 `领取小星星`，确认星星增加。
5. 使用本地测试按钮 `仅测试：增加 5 颗星` 解锁小游戏机会。
6. 进入 `玩一次接住小星星`，确认星星、炸弹、篮子和爆炸结束状态可用。

物理 / 化学：

1. 返回 `学进阶数理`。
2. 进入 `物理 / Physics`，完成第 1 关：选择正确答案、讲原因、点击 `豆豆学会啦`。
3. 进入 `化学 / Chemistry`，完成第 1 关：选择正确答案、讲原因、点击 `豆豆学会啦`。
4. 确认物理和化学闭环不会影响数学任务状态。

### 回归测试命令

后端 LLM 回归：

```powershell
cd E:\Research_project\AIIC\FM\backend
python tests\run_llm_regression.py
```

验收目标：

```text
failed_cases=none
empty_reply=0
fallback=0
```

前端构建：

```powershell
cd E:\Research_project\AIIC\FM\frontend
npm run build
```

验收目标：

```text
npm run build 成功
frontend/dist/index.html 存在
```

## 本阶段更新：题库扩充、语音朗读、分龄 Level 与个人记录

本阶段继续保持本地单页面开发，不新增数据库、登录、部署、React Router、UI 组件库或 Tailwind。后端数学 DeepSeek 闭环、报告、继续练习、推荐下一题、mock fallback 和调试面板均保留。

### 幼儿园启蒙题库扩充

幼儿园启蒙已按 4 个 Level 扩充：

- `早教`
- `幼儿园小班`
- `幼儿园中班`
- `幼儿园大班`

每个 Level 包含 3 个模式：

- `学汉字`
- `学英文单词`
- `学加减法`

每个模式 3 道题，总计：

```text
4 个 Level × 3 个模式 × 3 道题 = 36 道本地启蒙题
```

数据位置：

```text
frontend/src/data/kindergartenActivities.js
```

### 数理进阶分龄 Level

数理进阶已按 3 个 Level 展示：

- `幼儿园学前班`
- `小学一年级`
- `小学二年级`

每个 Level 保留数学、物理、化学三个方向。幼儿园学前班和小学一年级使用前端规则版小闭环；小学二年级数学继续使用后端 8 道结构化数学题和 DeepSeek 讲题闭环。

数据位置：

```text
frontend/src/data/advancedScienceActivities.js
```

### 语音朗读

本阶段只实现浏览器侧文字朗读，不做后端 TTS，不调用语音模型，不上传音频。

实现方式：

```javascript
window.speechSynthesis
SpeechSynthesisUtterance
```

能力说明：

- 题目旁边有 `🔊` 朗读按钮；
- 选项旁边有 `🔊` 朗读按钮；
- 费曼解释问题、解释选项、豆豆复述和奖励反馈旁边有 `🔊` 朗读按钮；
- 页面提供 `自动朗读：开 / 关` 切换；
- 进入新题、切换讲解步骤、出现反馈时，会在支持的浏览器中自动读一遍；
- 如果浏览器不支持 Web Speech Synthesis，会显示本机不支持提示。

代码位置：

```text
frontend/src/utils/speech.js
frontend/src/App.jsx
```

### 低龄动画式讲解

幼儿园启蒙题目增加 `看动画讲解` 入口，用卡通豆豆、图形和分步短句模拟动画视频式讲解。当前是前端本地分步互动，不是真实视频流，也不调用后端模型。

实现位置：

```text
frontend/src/data/kindergartenActivities.js -> miniLesson
frontend/src/App.jsx -> miniLessonStep / showMiniLesson
frontend/src/App.css -> mini-lesson 样式
```

### 个人学习记录

首页原测评模块已替换为 `个人学习记录`：

- `已答对`：完成幼儿园、物理/化学或数学任务后增加；
- `已认识`：完成幼儿园汉字活动后增加；
- `已学会`：完成带知识点的活动后增加；
- 当前只使用 React 本地 state，刷新页面会清空；
- 当前不接数据库，不做账号体系。

### 真实浏览器点击测试路径

1. 打开 `http://localhost:5173/`，确认首页显示 `幼儿园启蒙`、`我想学数理` 和 `个人学习记录`。
2. 进入 `幼儿园启蒙`，确认有 `早教 / 幼儿园小班 / 幼儿园中班 / 幼儿园大班`。
3. 选择一个幼儿园 Level，进入 `学汉字`，确认题目和选项旁边有 `🔊`。
4. 点击 `看动画讲解`，确认可以分步查看卡通讲解。
5. 完成一道幼儿园题，确认星星和个人学习记录增加。
6. 使用 `仅测试：增加 5 颗星`，确认小游戏机会增加，进入 `接住小星星` 小游戏。
7. 返回首页进入 `我想学数理`，确认有 `幼儿园学前班 / 小学一年级 / 小学二年级`。
8. 切换物理或化学，完成一道前端规则版小闭环。
9. 切换到 `小学二年级 · 数学`，确认后端 8 道数学题仍可进入 DeepSeek 讲题闭环。
10. 展开开发调试面板，确认 `model_name`、`used_history`、`prompt_variant=history_aware_doudou_v1` 仍可见。

## 本阶段更新：前端轻量动画讲解与动态豆豆

本阶段实现的是前端轻量动画讲解，不是真实视频生成，不生成视频文件，也不调用 AI 视频生成模型。动画体验基于 React state、CSS animation、emoji/CSS 卡通形象和浏览器 Web Speech Synthesis。

### DoudouMascot 动态卡通人物

`DoudouMascot` 定义在：

```text
frontend/src/App.jsx
```

支持状态：

```text
idle / thinking / happy / confused / speaking / celebrating / oops / curious
```

卡通形象由 CSS 圆形脸、小手、耳朵、气泡、表情和状态动画组成，不依赖外部图片素材。主要样式位置：

```text
frontend/src/App.css -> .doudou-mascot / .doudou-face / .doudou-speech-bubble
```

### AnimatedLesson 分步动画讲解

`AnimatedLesson` 定义在：

```text
frontend/src/App.jsx
```

每一步包含：

```javascript
{
  visual: "☀️",
  text: "这是太阳。",
  highlight: "太阳",
  action: "show" | "compare" | "count" | "transform" | "question"
}
```

能力：

- 显示动态豆豆；
- 显示大图形或符号；
- 支持上一步、下一步、再听一遍；
- 支持进度点；
- 支持自动朗读；
- 使用 CSS 实现淡入、放大、计数、对比、转换和高亮动画。

### 幼儿园低龄版费曼闭环

幼儿园流程升级为：

```text
看一看 → 选一选 → 说原因 → 豆豆复述 → 换一换 → 领星星
```

变化：

- `看动画讲解` 接入 `AnimatedLesson`；
- 答错答案或原因时会提示再看动画；
- 新增 `transfer` 迁移环节；
- 迁移答对后才显示 `领取小星星`；
- 只有完整完成闭环才增加星星和个人学习记录。

迁移字段由题库 helper 自动补齐：

```text
frontend/src/data/kindergartenActivities.js -> transferQuestion / transferOptions / transferAnswer / transferRestate
```

### 物理/化学动画费曼闭环

物理/化学流程升级为：

```text
看现象 → 看动画讲解 → 选答案 → 讲原因 → 豆豆复述 → 迁移应用 → 小结
```

变化：

- 物理/化学题目卡片增加 `看动画讲解`；
- 解释太短或没有命中关键词时，豆豆会提示再说清楚；
- 豆豆复述后必须完成迁移问题；
- 迁移答对后才生成小结并更新个人学习记录。

相关数据和默认动画字段位置：

```text
frontend/src/data/advancedScienceActivities.js -> miniLesson / transferQuestion / transferOptions / transferAnswer
```

### 数学 AI 版动画辅助

小学二年级数学 DeepSeek 主闭环不变：

```text
讲答案 → 讲原因 → 纠正误区 → 豆豆复述 → 报告与推荐
```

本阶段只增加动画辅助讲解，不替代 DeepSeek。Level 1 固定动画说明：

```text
3 盒彩笔 → 每盒 4 支 → 4+4+4 → 不是 3+4
```

代码位置：

```text
frontend/src/App.jsx -> MATH_LEVEL_ONE_ANIMATION
```

### 朗读与卡通联动

`speakText()` 已支持：

```javascript
onStart / onEnd / onError
```

当朗读开始时，豆豆进入 `speaking` 状态；朗读结束或失败后恢复之前状态。等待 DeepSeek 回复时，数学讲题页豆豆进入 `thinking` 状态；完成闭环时进入 `celebrating` 状态。

代码位置：

```text
frontend/src/utils/speech.js
frontend/src/App.jsx -> handleSpeak()
```

### 本阶段真实点击测试路径

1. 首页确认动态豆豆和两个学习入口。
2. 幼儿园启蒙进入任意 Level，点击 `看动画讲解`，确认分步动画、进度点、朗读按钮可用。
3. 幼儿园完成答案、原因、豆豆复述、迁移问题后，确认最后才出现并领取小星星。
4. 进入数理进阶物理第 1 关，点击 `看动画讲解`，完成选择、讲原因、迁移题、小结。
5. 进入数理进阶化学第 1 关，重复动画费曼闭环。
6. 进入小学二年级数学 Level 1，点击 `看动画讲解`，确认 `3盒 / 每盒4支 / 4+4+4 / 不是3+4` 动画辅助可见。
7. 数学输入 `4+4+4`，确认 DeepSeek 正常回复，报告、继续练习、推荐下一题仍可用。
8. 点击任意 `🔊`，确认朗读可用或降级提示正常，豆豆进入 speaking 状态。
9. 小游戏仍可进入，炸弹爆炸和结算仍可用。

当前仍不做 AI 视频生成、数据库、登录、部署、后端 TTS 或后端语音识别。

## 本阶段更新：学习引导、题库扩展、讲解质量与语音稳定性

本阶段继续做增量优化，不改变原有小学二年级数学 DeepSeek 闭环、幼儿园启蒙、物理/化学前端规则闭环、报告、继续练习和推荐下一题。

### 首页与分类引导

- 首页主视觉增加 `豆豆老师怎么帮你学习？`，用 `看一看 → 讲一讲 → 换一换` 解释产品价值；
- 首页只突出 `幼儿园启蒙` 和 `我想学数理` 两个入口；
- 家长说明默认折叠，不打扰孩子主流程；
- 幼儿园和数理页面增加豆豆 `下一步` 提示，让孩子知道先选 Level、再选内容、再进入关卡。

### 题库数量

- 幼儿园启蒙通过前端 helper 自动补齐为 `4 个 Level × 3 个模式 × 每类 4 题 = 48 道活动`；
- 进阶数理前端规则题每个已有学段/学科至少补齐到 4 题；
- 小学二年级数学仍使用后端 8 道结构化题，不扩展更多年级和学科；
- 本阶段不接数据库，题库仍是本地静态数据。

### 费曼讲解质量优化

- 幼儿园、物理、化学继续保留 `答题 → 讲原因 → 豆豆复述 → 迁移应用` 的低龄费曼闭环；
- 物理/化学中，如果孩子解释太短或没有命中关键概念，豆豆会给具体例句提示，例如“光被谁挡住了”“冰为什么会变成水”；
- 数学 DeepSeek 链路继续使用完整对话历史和 `history_aware_doudou_v1` prompt；
- Debug 面板仍可查看 `model_name`、`used_history`、`history_turns_used`、`prompt_variant`、`final_reply_source`。

Prompt 相关代码位置：

```text
Chat prompt location: backend/services/llm_chat_service.py -> build_doudou_chat_prompt()
Dialogue history compression location: backend/services/llm_chat_service.py -> build_compact_dialogue_context()
Reply similarity check location: backend/services/llm_chat_service.py -> is_too_similar_to_recent_ai()
Model config read location: backend/llm_client.py
```

### 浏览器语音说明

- 当前语音朗读和语音输入使用浏览器 Web Speech API；
- 语音输入只把浏览器识别出的文字放进输入框，用户点击发送后，这段文字会和普通键盘输入一样进入后端 prompt；
- 当前没有实现后端语音识别，也没有调用语音模型；
- Codex 内置浏览器可能不支持真实朗读或麦克风识别，建议用 Chrome / Edge 测试真实语音；
- 如果浏览器不支持语音，页面会显示“当前浏览器暂不支持语音输入，可以先用键盘输入。”。

### 本阶段真实点击测试路径

1. 打开 `http://localhost:5173/`，确认首页有动态豆豆、产品价值说明、两个学习入口和折叠的家长说明。
2. 展开本地调试面板，检查后端连接、LLM 状态和 DeepSeek ping。
3. 进入 `幼儿园启蒙`，确认 Level、模式、活动页都有下一步提示。
4. 完成一道幼儿园活动，确认动画讲解、原因选择、迁移题、星星奖励和小游戏入口仍可用。
5. 进入 `我想学数理`，确认 Level、数学/物理/化学分类清晰。
6. 进入物理或化学关卡，输入过短解释，确认豆豆给出更具体的讲解提示。
7. 进入小学二年级数学，确认动画讲解、DeepSeek 多轮讲题、报告、继续练习和推荐下一关仍可用。
8. 点击 `🔊` 或 `🎙️`，确认浏览器支持时可用，不支持时有友好降级提示。

当前仍不做真实动画视频生成、后端语音识别、后端语音模型、数据库、登录、云部署、图片上传，也不引入 React Router、UI 组件库或 Tailwind。

## 本阶段更新：首页卡通指引、分步分类与语音真实回归准备

本阶段继续保持增量开发，不重写后端 LLM 主链路，不新增路由库和 UI 组件库。

### 首页卡通入口引导

- 首页两个主入口仍是 `幼儿园启蒙` 和 `我想学数理`；
- `幼儿园启蒙` 入口增加 `🌈 🧸 ⭐ 🍎` 卡通元素、提示气泡 `点这里，我们先玩简单的！` 和跳动箭头；
- `我想学数理` 入口增加 `🧮 🔍 🧲 🧪` 卡通元素、提示气泡 `点这里，来挑战小小科学家！` 和跳动箭头；
- 首页主豆豆气泡改为 `先选一个入口，豆豆陪你一起学！`，可点击 `🔊` 朗读。

### 每页下一步引导

`NextStepHint` 已升级为带豆豆气泡和朗读按钮的组件。关键页面都会给出短提示：

```text
下一步：先选年龄阶段
下一步：选想玩的内容
下一步：点一个答案
下一步：说说为什么
下一步：换一题试试
下一步：领取小星星
下一步：选学习年级
下一步：选数学、物理或化学
下一步：选一个关卡
下一步：推荐下一关
```

如果浏览器不支持 Web Speech Synthesis，点击朗读按钮会显示降级提示，不会报错。

### 数理进阶分步分类

`我想学数理` 已从信息堆叠改为三步：

```text
第一步：选学习阶段
第二步：选数学、物理或化学
第三步：选一个关卡
```

顶部会显示当前位置，例如：

```text
我想学数理 / 小学二年级 / 数学
```

返回按钮包括：

```text
返回首页
重新选年级
重新选学科
返回关卡
```

### 最新题库数量

- 幼儿园启蒙：`4 个 Level × 3 个模式 × 每个模式 5 道 = 60 道活动`；
- 数理进阶前端规则活动：40 个；
- 小学二年级数学后端 DeepSeek 结构化题：8 个；
- 数理进阶总学习活动 / 关卡：48 个。

新增活动仍包含 `prompt`、`visual`、`answer`、`options`、`feynmanQuestion`、`explanationOptions`、`explanationAnswer`、`doudouRestate`、`transferQuestion`、`transferOptions`、`transferAnswer`、`transferRestate`、`knowledgePoint`、`miniLesson`。

### 费曼学习质量

- 幼儿园仍必须完成 `选答案 → 说原因 → 豆豆复述 → 迁移题 → 领星星`，不能只点答案领奖励；
- 物理/化学仍必须完成 `选答案 → 讲原因 → 迁移应用 → 小结`；
- 低质量解释如 `不知道`、`是的`、`因为对` 不会直接通过；
- 豆豆会给更具体的提示，例如 `光被谁挡住了`、`冰为什么会变成水`、`磁铁吸住了什么东西`；
- 数学 DeepSeek 链路继续保留完整对话历史和 `history_aware_doudou_v1`。

### 语音测试方式

当前语音能力仍基于浏览器 Web Speech API：

- 朗读：Web Speech Synthesis；
- 语音输入：SpeechRecognition / webkitSpeechRecognition；
- 语音输入结果只填入输入框，不自动发送；
- 用户手动点击 `讲给豆豆听` 后，识别出的文字会和键盘输入一样进入 DeepSeek prompt；
- 当前没有后端语音识别，没有后端 TTS，没有语音模型调用。

推荐用 Chrome / Edge 测试真实语音：

1. 打开 `http://localhost:5173/`；
2. 进入 `我想学数理 → 小学二年级 → 数学 → 第 1 关`；
3. 点击 `🎤 说给豆豆听`；
4. 允许麦克风权限；
5. 说 `这道题是4加4加4`；
6. 确认文字进入输入框；
7. 手动点击 `讲给豆豆听`；
8. 展开开发调试面板，确认 `used_history=true`。

Codex 内置浏览器可能不支持真实浏览器语音 API；真实语音回归建议以 Chrome / Edge 为准。

### 本阶段真实点击测试路径

1. 首页确认两个大入口旁有卡通元素、气泡和箭头。
2. 首页点击两个入口，确认能进入对应页面。
3. 幼儿园启蒙确认 `下一步：先选年龄阶段` 旁边有 `🔊`。
4. 幼儿园完成一题完整费曼闭环，确认星星和个人学习记录仍更新。
5. 进入 `我想学数理`，确认先只显示年级选择。
6. 选择年级后确认只显示数学 / 物理 / 化学。
7. 选择学科后确认才显示关卡列表。
8. 物理/化学输入低质量解释，确认不会通过。
9. 数学发送讲题，确认 DeepSeek 回复、报告、继续练习和推荐下一题仍可用。
10. Chrome / Edge 中测试朗读和语音输入；不支持时确认降级提示正常。

当前仍不做数据库、登录、部署、后端 TTS、后端语音识别、AI 视频生成或真实视频文件。

## 本阶段更新：模型切换、家长控制、系列进度与真实点击回归

本阶段继续增量开发，保留幼儿园启蒙、小学二年级数学闭环、DeepSeek 调用、mock fallback、诊断报告、继续练习和推荐下一题。

### DeepSeek 模型切换

- 默认模型仍从 `backend/.env` 的 `MODEL_NAME` 读取；
- 前端调试面板和家长控制面板可以切换 `Pro` / `Flash`；
- `POST /api/llm_chat` 和 `POST /api/llm_evaluate` 支持请求字段 `model_preference`；
- `model_preference=pro` 会使用 `deepseek-v4-pro`；
- `model_preference=flash` 会使用 `deepseek-v4-flash`；
- `/api/llm/status` 会返回 `supported_models`、`default_model_name` 和实际读取的 `model_name`；
- `/api/llm/ping` 可用于确认当前模型是否可达。

关键代码位置：

```text
Model config read location: backend/llm_client.py
Model preference mapping: backend/llm_client.py -> resolve_model_name()
Chat prompt location: backend/services/llm_chat_service.py -> build_doudou_chat_prompt()
Dialogue history compression location: backend/services/llm_chat_service.py -> build_compact_dialogue_context()
Reply similarity check location: backend/services/llm_chat_service.py -> is_too_similar_to_recent_ai()
```

### 对话历史和讲题质量

- 小学二年级数学 DeepSeek prompt 继续使用 `history_aware_doudou_v1`；
- 每次模型调用会注入压缩后的最近对话历史；
- 开发调试面板可查看 `used_history`、`history_turns_used`、`prompt_variant`、`model_name`、`final_reply_source`；
- 如果模型回复和豆豆上一轮过于相似，后端会尝试一次轻量重试。

### 首页和学习记录

- 首页主界面只保留两个清晰入口：`幼儿园启蒙` 和 `我想学数理`；
- 学习记录改为独立入口卡片，不再默认展开；
- 后端健康检查和 DeepSeek ping 收进 `开发调试` 折叠面板；
- 家长控制入口展示小游戏开关和当前模型模式。

### 家长控制与小游戏

- 家长控制中可关闭或开启小游戏机制；
- 关闭后孩子仍可继续学习、得星，但不会获得新的小游戏机会；
- 开启后每累计 5 颗幼儿园小星星，解锁 1 次小游戏机会；
- 当前小游戏为本地前端 `接住小星星`：拖动篮子接星星、躲炸弹，完成后机会减 1；
- `仅测试：增加 5 颗星` 是本地测试辅助按钮，方便快速验证解锁逻辑。

### 系列进度

- 小学二年级数学关卡显示：

```text
乘法意义系列 1/4
生活应用系列 1/4
```

- 幼儿园活动页显示当前启蒙小关卡进度；
- 进阶 STEM 关卡列表显示当前学科内第几关。

### 语音和动画稳定性

- 朗读开始、结束、失败都有页面提示；
- 切换动画步骤时会先停止上一段朗读，减少画面和声音不同步；
- 语音输入仍基于浏览器 Web Speech API，识别文字只进入输入框；
- 用户点击发送后，语音识别出来的文字会和键盘输入一样进入 DeepSeek prompt；
- 当前仍没有后端语音识别、后端 TTS、语音模型调用。

### 本阶段验证结果

后端：

```text
GET /api/health: Pass
GET /api/llm/status: Pass, 当前读取 MODEL_NAME=deepseek-v4-pro
POST /api/llm/ping: Pass
POST /api/llm_chat: Pass, model_preference=flash 时 trace 显示 deepseek-v4-flash
python tests\run_llm_regression.py: Pass
failed_cases=none
empty_reply=0
mock_fallback=0
history_aware_doudou_v1 appears in prompt_variant_counts
```

前端：

```text
npm run build: Pass
frontend/dist/index.html: exists
Frontend real click test completed: Yes
Method used: Codex in-app Browser
Model name check path result: Pass
Grade 2 history-aware path result: Pass
Grade 2 naturalness path result: Pass
Kindergarten star game path result: Pass
UI simplification path result: Pass
```

已知小问题：

```text
家长关闭小游戏后，幼儿园奖励面板功能上不会发放票券，但部分提示文案仍偏通用，后续可继续优化成更明确的“家长已关闭小游戏”。
```

当前仍不做数据库、登录、部署、后端语音识别、后端 TTS、真实视频生成、图片上传或新增年级学科。

## 本阶段更新：网站封面页与本地启动说明

### 网站封面页

打开前端地址后会先进入网站封面页：

```text
http://localhost:5173/
```

封面页包含：

```text
产品名称：豆豆老师
用途：让孩子用讲给豆豆听的方式，真正学懂知识
副标题：启蒙认知 × 数理思维 × 费曼学习法
主按钮：点击体验
```

点击 `点击体验` 后进入原有首页。原有首页、幼儿园启蒙、我想学数理、DeepSeek 对话、Pro / Flash 切换、家长控制、小游戏、学习记录、语音、动画讲解、报告、继续练习、推荐下一题和开发调试面板都继续保留。

### Windows 11 本地启动方式

电脑重启后，前端和后端不会自动运行。需要重新打开两个 PowerShell 终端分别启动。

后端启动：

```powershell
cd E:\Research_project\AIIC\FM\backend
.venv\Scripts\activate
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

后端验证：

```powershell
curl http://localhost:8000/api/health
curl http://localhost:8000/api/llm/status
```

前端启动：

```powershell
cd E:\Research_project\AIIC\FM\frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

浏览器访问：

```text
http://localhost:5173/
```

如果打不开 `http://localhost:5173/`，先检查：

```text
1. 后端 PowerShell 是否还在运行；
2. 前端 PowerShell 是否还在运行；
3. 后端端口是否是 8000；
4. 前端端口是否是 5173；
5. 终端是否有红色报错；
6. 浏览器地址是否完整写成 http://localhost:5173/；
7. 如果端口被占用，先关闭旧的 node/python 进程后重新启动。
```

### 本阶段验证清单

```text
Frontend real click test completed: Yes
Method used: Codex in-app Browser
Cover page path result: Pass
Home regression result: Pass
Kindergarten regression result: Pass
Math DeepSeek regression result: Pass
Model switch regression result: Pass
npm run build: Pass
frontend/dist/index.html: exists
python tests\run_llm_regression.py: Pass
failed_cases=none
empty_reply=0
fallback=0
```

