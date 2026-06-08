# 小老师 AI —— 项目技术文档

> **文档版本**：v1.0  
> **适用项目**：E:\Research_project\AIIC\FM_github  
> **生成日期**：2026-06-08  
> **文档性质**：项目全量技术解析 / 面试复习资料 / 交接文档  
> **核心原则**：本文档基于对项目源码的只读分析生成，未修改任何代码。

---

# 1 项目概述

## 1.1 项目名称与定位

- **项目名称**：小老师 AI（内部代号：Feynman AI）
- **产品定位**：基于**费曼学习法**的 AI 教育产品原型
- **一句话定位**：让孩子通过"教会 AI 小同学"来检验自己是否真正理解知识，而不是让 AI 直接讲答案。

## 1.2 产品目标

1. **核心目标**：解决"孩子会做题但不一定真懂"的教育痛点。
2. **差异化目标**：不做 AI Tutor（AI 教学生），而做 AI Learner（学生教 AI）。
3. **体验目标**：打造儿童友好的本地网页学习产品，支持幼儿园启蒙和小学低年级数理思维训练。

## 1.3 用户群体

- ** primary 用户**：幼儿园中班至小学二年级儿童（4-8 岁）
- ** secondary 用户**：家长（查看学习小结、控制学习设置）
- **当前阶段**：Windows 11 本地开发版本，通过浏览器访问 `http://localhost:5173`

## 1.4 核心价值

| 维度 | 传统 AI 教育 | 小老师 AI |
|---|---|---|
| 角色关系 | AI 教学生 | 学生教 AI |
| 核心行为 | 答疑、刷题 | 讲题、纠错、复述、诊断 |
| 评估对象 | 答案是否正确 | 讲解是否清楚 |
| 学习记录 | 错题本 | **讲不清本** |
| 个性化逻辑 | 推荐相似题 | 推荐下一次讲解任务 |
| 用户价值 | 更快得到答案 | **判断是否真正理解** |

## 1.5 为什么要做这个产品

K12 教育中存在一个巨大盲区：很多孩子能靠记忆和模仿得到正确答案，但无法用自己的话把"为什么"讲清楚。传统错题本只记录"做错的题"，无法记录"答案对但讲不清"的隐性漏洞。小老师 AI 通过费曼学习法的核心——**"以教促学"**——让孩子在面对 AI 小同学的追问时，被迫暴露理解盲区。

## 1.6 解决什么问题

1. **会做 ≠ 真懂**：用户必须解释"为什么"，不能仅靠记忆。
2. **答对 ≠ 能迁移**：AI 会提出变式追问，检验孩子是否能举一反三。
3. **错题本不够**：系统记录"讲不清的概念"，而不仅是"做错的题"。
4. **儿童学习动力不足**：通过卡通角色（豆豆）、星星奖励、小游戏等游戏化机制提升学习动力。

---

# 2 整体架构

## 2.1 文字版架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        用户浏览器                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  封面页      │  │  首页        │  │  幼儿园启蒙 / STEM   │  │
│  │  (Cover)    │→ │  (Home)     │→ │  (Activity/Stem)    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│                                              │               │
│  ┌───────────────────────────────────────────┘               │
│  │                                                          │
│  ▼                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  讲题对话    │  │  小老师报告  │  │  继续练习 / 推荐下一关│  │
│  │  (TaskCard) │→ │  (Report)   │→ │  (Unclear/Next)     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│                                                              │
│  技术栈：React 19 + Vite + 纯 CSS（无 UI 组件库）             │
│  特色模块：DoudouMascot / AnimatedLesson / StarGame / Speech │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ HTTP fetch (CORS)
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (Python)                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  main.py    │  │  Services   │  │  llm_client.py      │  │
│  │  路由层      │→ │  业务层      │→ │  DeepSeek 调用层     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│         │                │                    │              │
│         ▼                ▼                    ▼              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  data/      │  │  tests/     │  │  .env (API Key)     │  │
│  │ 题库 JSON   │  │ 回归测试    │  │  DeepSeek 配置       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│                                                              │
│  技术栈：FastAPI + Pydantic + Uvicorn + OpenAI SDK           │
│  模型：DeepSeek-v4-flash / DeepSeek-v4-pro (可切换)           │
└─────────────────────────────────────────────────────────────┘
```

## 2.2 数据流

```
用户输入讲解文字
    │
    ▼
前端 App.jsx (chatInput state)
    │
    ▼ POST /api/llm_chat
FastAPI main.py (路由)
    │
    ▼
llm_chat_service.py (业务层)
    │
    ├── 1. classify_user_explanation() → 质量分类
    ├── 2. select_question_goal() → 追问目标
    ├── 3. build_doudou_chat_prompt() → Prompt 拼接
    ├── 4. call_llm_debug() → 调用 DeepSeek
    ├── 5. _repair_reply_for_goal() → 护栏修复
    └── 6. 返回 {reply, next_stage, progress, concept_state}
    │
    ▼
前端接收 → setChatMessages() → 渲染豆豆回复
    │
    ▼
自动朗读 (Web Speech API) + 豆豆表情切换 (mascotMood)
```

## 2.3 请求流

| 步骤 | 组件 | 动作 |
|---|---|---|
| 1 | 用户 | 在输入框输入讲解并点击"讲给豆豆听" |
| 2 | App.jsx | `handleSendExplanation()` 拼接消息，调用 `llmChat()` |
| 3 | client.js | `fetch POST /api/llm_chat` |
| 4 | main.py | `llm_chat()` 接收 `MockChatRequest`，调用 `build_llm_chat_reply()` |
| 5 | llm_chat_service.py | 分类 → 决策 → Prompt → 调模型 → 修复 → 组装响应 |
| 6 | main.py | 返回 JSON 响应 |
| 7 | client.js | 解析 JSON |
| 8 | App.jsx | `setChatMessages()` 追加豆豆回复，`setChatStage()` 更新阶段 |

## 2.4 状态流

```
cover → home → kindergartenHome → kindergartenActivity → kindergartenGame
                ↓
              advancedStem → math (taskCard) / physics / chemistry
                ↓
              taskCard (讲题页)
                │
                ├── chatStage: explain → follow_up → restate → complete
                ├── chatProgress: 20% → 45% → 80% → 100%
                ├── conceptState: 逐步解锁 answer_given → groups_identified → ...
                └── mascotMood: idle → thinking → speaking → celebrating
```

## 2.5 页面跳转流程

**主线 A：幼儿园启蒙**
```
封面页 (cover)
  ↓ 点击"点击体验"
首页 (home)
  ↓ 点击"幼儿园启蒙"
幼儿园首页 (kindergartenHome)
  ↓ 选年龄段 → 选学习模式（汉字/英文/加减法）
活动页 (kindergartenActivity)
  ↓ 点答案 → 讲原因 → 豆豆复述 → 换一换 → 领奖
奖励页 (reward，内嵌在活动页)
  ↓ 累计 5 星
小游戏 (kindergartenGame)
  ↓ 返回
首页 (home)
```

**主线 B：小学二年级数学（DeepSeek 智能模式）**
```
首页 (home)
  ↓ 点击"我想学数理"
学进阶数理 (advancedStem)
  ↓ 选年级 → 选学科（数学）
数学关卡列表 (math stem tab)
  ↓ 点击"开始讲给豆豆听"
讲题页 (taskCard)
  ↓ 输入讲解 → 豆豆追问 → 补充讲解 → 豆豆复述
  ↓ 点击"豆豆学会啦"
完成状态 (complete)
  ↓ 点击"生成小老师报告"
诊断报告 (report)
  ↓ 点击"继续练习"
讲不清本 (unclearBook)
  ↓ 点击"推荐下一关"
推荐题 (recommendation)
  ↓ 点击"开始下一关"
新一轮讲题页
```

**主线 C：物理/化学（前端规则版费曼闭环）**
```
首页 → 我想学数理 → 选年级 → 选物理/化学
  ↓ 选关卡
生活场景题 (scienceSelectedActivity)
  ↓ 选择题 → 讲原因 → 豆豆追问/复述 → 换一换 → 小结
```

## 2.6 学习流程（费曼闭环）

```
选择题目
  ↓
用户给 AI 小同学讲题（第一次讲解）
  ↓
AI 小同学暴露典型误区（如"我觉得是 3+4=7"）
  ↓
用户纠错并继续解释（补充讲解）
  ↓
AI 小同学追问变式问题（如"3×4 和 4×3 是不是一样？"）
  ↓
AI 复述自己的理解（"我试着说一遍..."）
  ↓
用户确认是否教会（点击"豆豆学会啦"）
  ↓
系统生成费曼讲解指数（小老师报告）
  ↓
沉淀讲不清本（继续练习）
  ↓
推荐下一道个性化讲解题
```

## 2.7 费曼闭环流程（后端规则详细版）

```
用户输入
  │
  ▼
classify_user_explanation() → quality ∈ {empty, off_topic, too_short, answer_only, confused, partial, good}
  │
  ▼
_build_concept_state() → concept_state {answer_given, groups_identified, each_group_identified, repeated_addition_given, multiplication_meaning_explained, variant_transfer_checked}
  │
  ▼
select_question_goal() → goal_type ∈ {quantity_identification, repeated_addition_check, misconception_check, variant_transfer, doudou_restate, gentle_restart, answer_explanation}
  │
  ▼
_decide_next_step() → next_stage ∈ {explain, follow_up, restate, complete}, progress ∈ [20, 100]
  │
  ▼
build_doudou_chat_prompt() → 注入题目、误区、concept_state、历史对话、追问目标
  │
  ▼
_call_chat_llm_debug() → DeepSeek 返回
  │
  ▼
_clean_reply() → 清洗为空/过长/英文等情况
  │
  ▼
is_too_similar_to_recent_ai() → 相似则重试
  │
  ▼
_repair_reply_for_goal() → 追问质量护栏（如漏掉关键追问则自动修补）
  │
  ▼
返回前端
```

## 2.8 语音流程

```
用户点击"🎤 说给豆豆听"
  │
  ▼
new (window.SpeechRecognition || window.webkitSpeechRecognition)()
  │
  ▼
recognition.start()
  │
  ▼
onresult → transcript → setChatInput(transcript)
  │
  ▼
用户检查文字后手动点击"讲给豆豆听"
  │
  ▼
进入正常讲题流程
```

**TTS 流程（自动朗读）**：
```
豆豆回复到达前端
  │
  ▼
useEffect 检测到 latestAiMessage 变化 + autoReadEnabled=true
  │
  ▼
speakText(text, { onStart: setMascotMood('speaking'), onEnd: 恢复之前 mood })
  │
  ▼
new SpeechSynthesisUtterance(text) → window.speechSynthesis.speak()
```

## 2.9 小游戏流程

```
幼儿园启蒙答对题目 → 获得星星
  │
  ▼ 每累计 5 颗星星
setGameTickets(tickets + 1)
  │
  ▼ 用户点击"玩一次接住小星星"
setView('kindergartenGame')
  │
  ▼
startStarGameRound()
  ├── setGameRunning(true)
  ├── spawnTimerRef = setInterval(spawnFallingStar, 1200)
  └── countdownTimerRef = setInterval(倒计时, 1000)
  │
  ▼ 星星下落 (CSS animation + setTimeout 2.7s)
用户拖动篮子 (onPointerDown/Move/Up)
  │
  ▼ 碰撞检测 (Math.abs(star.x - basketX) < 12)
接到星星 → score++ → scorePop 动画
接到炸弹 → explosion 动画 → finishStarGame('bomb')
  │
  ▼ 15 秒结束
finishStarGame() → 显示结算卡片 → gameTickets--
```

---

# 3 项目目录解析

## 3.1 根目录

```
FM_github/
├── .gitignore                  # Git 忽略规则（含 .env、node_modules 等）
├── PRODUCT PLAN.md             # 产品规划文档（原始需求、阶段计划、交付清单）
├── README.md                   # 项目 README（极详细，含接口说明、测试路径、配置方法）
├── 实习考察期题目说明（三选一）.pdf  # 赛题原文
├── backend/                    # FastAPI 后端
└── frontend/                   # React + Vite 前端
```

### PRODUCT PLAN.md

- **存在原因**：记录产品从 0 到 1 的完整规划，是赛题要求的交付物之一。
- **负责内容**：赛题理解、差异化定位、核心闭环、功能设计、技术方案、Prompt 设计、阶段安排。
- **核心价值**：面试官可以通过此文档快速理解产品的商业逻辑和设计思路。

### README.md

- **存在原因**：面向开发者和评审者的操作手册，比 PRODUCT PLAN 更偏工程细节。
- **负责内容**：启动方法、.env 配置、所有 API 接口的 curl 示例、DeepSeek 空回复排查结论、回归测试方法、真实点击测试路径。
- **面试介绍**："我们的 README 不仅写了怎么启动，还写了怎么排查 DeepSeek 空内容、怎么做回归测试，这是工程成熟的体现。"

---

## 3.2 backend/ 目录

```
backend/
├── .env                        # 真实环境变量（DeepSeek API Key，不提交 Git）
├── .env.example                # 环境变量模板（供其他开发者参考）
├── .idea/                      # PyCharm 配置（可忽略）
├── data/
│   └── questions.json          # 8 道小学二年级数学结构化题库
├── llm_client.py               # DeepSeek / OpenAI-compatible SDK 调用封装
├── main.py                     # FastAPI 主入口，所有路由定义
├── requirements.txt            # Python 依赖
├── services/                   # 业务逻辑层（核心）
│   ├── evaluation_service.py       # Mock 费曼诊断报告生成
│   ├── llm_chat_service.py         # DeepSeek 讲题对话核心（最复杂）
│   ├── llm_evaluation_service.py   # DeepSeek 诊断报告（当前简化为 mock fallback）
│   ├── mock_chat_service.py        # Mock 讲题对话（稳定演示 fallback）
│   ├── recommendation_service.py   # 下一题推荐逻辑
│   ├── task_service.py             # 题目加载、查询、任务组装
│   └── unclear_book_service.py     # 讲不清本内存存储
└── tests/
    ├── llm_cases.json          # 回归测试用例（15+ 个 case）
    └── run_llm_regression.py   # 回归测试脚本
```

### main.py

| 属性 | 说明 |
|---|---|
| **文件作用** | FastAPI 应用主入口，定义所有 HTTP 路由和 Pydantic 请求模型 |
| **核心逻辑** | 使用 `FastAPI()` 创建应用，配置 CORS，定义 14+ 个接口的处理函数 |
| **输入** | HTTP Request（JSON body / query params） |
| **输出** | JSON Response |
| **被谁调用** | Uvicorn 启动时加载；前端通过 fetch 调用各路由 |
| **调用了谁** | 所有 `services/` 下的业务模块和 `llm_client.py` |
| **面试介绍** | "main.py 只负责路由和参数校验，所有业务逻辑都下沉到 services 层，保证单一职责。" |

### llm_client.py

| 属性 | 说明 |
|---|---|
| **文件作用** | 封装所有对大模型（DeepSeek）的调用，提供统一出入口 |
| **核心逻辑** | `load_llm_config()` 从 `.env` 读取配置；`call_llm()` 同步阻塞调用（内部用 ThreadPoolExecutor 做超时控制）；`call_llm_debug()` 返回完整调试信息；`_sanitize_error_message()` 遮蔽 API Key |
| **输入** | messages, temperature, max_tokens, model_preference |
| **输出** | 字符串（call_llm）或完整 dict（call_llm_debug） |
| **被谁调用** | `llm_chat_service.py`, `llm_evaluation_service.py`, `main.py` 的 ping 接口 |
| **调用了谁** | `openai.OpenAI`（OpenAI-compatible SDK） |
| **面试介绍** | "所有 LLM 调用统一走 llm_client，好处是：1. 配置集中管理；2. 超时控制；3. 错误信息自动脱敏；4. 支持模型切换（pro/flash）。" |

### services/ 各模块详解

#### task_service.py

- **为什么存在**：题目数据存在 JSON 文件，需要加载、缓存、查询接口。
- **核心逻辑**：`@lru_cache` 缓存 `load_questions()`；`find_task()` 按 ID 查询；`build_started_task()` 把原始题目加工成前端需要的任务卡片格式（加入 ai_student_name、initial_misconception 等）。
- **生命周期**：服务启动时加载，运行期间缓存。
- **是否核心**：是，所有讲题流程的入口依赖。

#### evaluation_service.py

- **为什么存在**：生成费曼讲解诊断报告，当前为 mock 规则版。
- **核心逻辑**：`_calculate_feynman_score()` 基于 `completed` + `student_message_count` + `task_id` 的字符偏移计算分数；`_build_dimensions()` 生成五维评分；`_build_unclear_points()` 从题目 misconceptions 提取薄弱点。
- **设计理由**：在 DeepSeek 诊断不稳定时，mock 规则保证报告永远可生成。
- **是否核心**：是，闭环关键节点。

#### llm_chat_service.py（整个后端最复杂的文件，1586 行）

- **为什么存在**：这是 DeepSeek 智能讲题的核心引擎，需要处理分类、决策、Prompt 构建、模型调用、重试、相似性检测、追问护栏等复杂逻辑。
- **核心逻辑分层**：
  1. **质量分类层** (`classify_user_explanation`)：把用户输入分为 7 种质量等级。
  2. **概念状态层** (`_build_concept_state`)：识别用户是否讲清了 6 个概念点。
  3. **追问目标层** (`select_question_goal`)：根据 concept_state 和 quality 选择下一步追问目标。
  4. **决策层** (`_decide_next_step`)：决定 next_stage 和 progress。
  5. **Prompt 层** (`build_doudou_chat_prompt`)：把所有上下文压缩成中文自然语言注入。
  6. **模型调用层** (`_call_chat_llm_debug`)：调用 DeepSeek，失败则重试。
  7. **清洗层** (`_clean_reply`)：截断过长回复，补全句尾标点。
  8. **相似性检测层** (`is_too_similar_to_recent_ai`)：防止重复回复。
  9. **追问护栏层** (`_repair_reply_for_goal`)：如果 DeepSeek 漏掉关键追问，自动修补。
  10. **Fallback 层** (`_fallback_response`, `_rule_response`)：模型不可用时降级到规则回复。
- **面试介绍**："这是项目的核心引擎，我把追问策略拆成了四层：规则层判断孩子讲清什么 → 策略层选择 goal → DeepSeek 层改写成自然语言 → 测试层做回归验证。DeepSeek 只负责'说人话'，不负责决定阶段推进。"

#### mock_chat_service.py

- **为什么存在**：保证 DeepSeek 不可用时，产品闭环仍能跑通。
- **核心逻辑**：根据 stage 直接返回固定结构的追问/复述/完成回复。
- **设计理由**：教育产品必须稳定，不能因模型故障中断学习流程。

#### recommendation_service.py

- **为什么存在**：根据诊断报告中的 unclear_points 推荐下一题。
- **核心逻辑**：字符串匹配（如包含"3×4"则推荐"乘法交换律在情境中的区别"），匹配失败则按题库顺序推荐。
- **当前状态**：规则版推荐，未接入真实 LLM。

#### unclear_book_service.py

- **为什么存在**：记录"讲不清"的知识点，形成个性化练习闭环。
- **核心逻辑**：内存列表 `_UNCLEAR_BOOK`，自动去重（同 task_id + 同 reason 不重复添加）。
- **当前局限**：服务重启后清空，未持久化。

---

## 3.3 frontend/ 目录

```
frontend/
├── .env.example                # 前端环境变量模板
├── .gitignore
├── README.md                   # 前端标准 README
├── eslint.config.js            # ESLint 配置
├── index.html                  # HTML 入口
├── package.json                # npm 依赖（React 19 + Vite）
├── vite.config.js              # Vite 配置（极简，仅插件）
├── public/
│   ├── favicon.svg
│   └── icons.svg
└── src/
    ├── App.css                 # 全局样式（3800+ 行，含动画、游戏样式）
    ├── App.jsx                 # 前端唯一大组件（2400+ 行，所有页面逻辑）
    ├── api/
    │   └── client.js           # 所有后端 API 封装
    ├── assets/                 # 静态图片
    ├── data/
    │   ├── advancedScienceActivities.js   # 进阶 STEM 活动数据（物理/化学/数学）
    │   └── kindergartenActivities.js      # 幼儿园启蒙数据（汉字/英文/加减法）
    ├── index.css               # 全局基础样式
    ├── main.jsx                # React 入口
    └── utils/
        └── speech.js           # 浏览器语音封装（TTS）
```

### App.jsx（前端核心，2416 行）

| 属性 | 说明 |
|---|---|
| **文件作用** | 整个前端应用的唯一组件，通过 `view` state 切换不同页面 |
| **核心逻辑** | 用 `useState` 管理 50+ 个状态变量；用条件渲染 (`view === 'xxx'`) 切换页面；内嵌 DoudouMascot、AnimatedLesson、NextStepHint 等子组件 |
| **输入** | 用户交互（点击、输入、语音）、后端 API 响应 |
| **输出** | JSX 渲染的儿童友好界面 |
| **被谁调用** | main.jsx 挂载到 DOM |
| **调用了谁** | api/client.js, data/*, utils/speech.js |
| **面试介绍** | "当前版本把所有页面逻辑集中在 App.jsx，是因为项目处于快速迭代期，没有引入 React Router 或复杂状态管理库。这样做的好处是状态共享极简单，坏处是文件较长。后续如果继续扩展，我会拆分成 pages/ + context/ 的架构。" |

### api/client.js

- **为什么存在**：集中管理所有后端接口调用，避免散落在业务代码中。
- **核心逻辑**：每个接口一个 async 函数，统一处理 `response.json()` 和错误抛出。
- **包含接口**：health, modes, tasks, startTask, mockChat, llmChat, mockEvaluate, llmEvaluate, unclearBook, clearUnclearBook, nextTask, llmStatus, pingLlm。

### data/kindergartenActivities.js

- **为什么存在**：幼儿园启蒙是前端本地规则版，不需要后端支持，数据直接写在前端。
- **数据结构**：4 个年龄段 × 3 种模式 × 5 道题目（含复习题自动生成）。
- **核心字段**：id, prompt, visual, answer, options, success, feynmanQuestion, explanationOptions, explanationAnswer, doudouRestate, miniLesson, transferQuestion...
- **设计理由**：低龄儿童学习场景简单，前端本地处理响应更快，不依赖网络。

### data/advancedScienceActivities.js

- **为什么存在**：物理/化学/低年级数学的费曼小闭环也是前端规则版。
- **数据结构**：3 个年级 × 3 个学科 × 5 道关卡。
- **核心字段**：scene, question, options, answer, doudouMisconception, explainPrompt, keyIdea, feynmanFocus, transferQuestion...

### utils/speech.js

- **为什么存在**：封装浏览器 Web Speech API，提供 TTS 能力。
- **核心逻辑**：`speakText()` 创建 `SpeechSynthesisUtterance`，设置 lang='zh-CN'、rate=0.85、pitch=1.1（更适合儿童的语速和音高）。

### App.css（3807 行）

- **为什么存在**：项目刻意没有引入 Tailwind 或 Ant Design 等 UI 库，使用纯 CSS 变量 + 自定义动画，以实现独特的儿童视觉风格。
- **核心设计**：
  - CSS 变量定义柔和配色（`--bg: #fff8e8`, `--primary: #4f7cff`, `--accent: #ffb84d`）
  - 大量圆角（`--radius-xl: 28px`）
  - 浮动动画（`@keyframes float`, `@keyframes coverMascotFloat`）
  - 小游戏样式（`.falling-star`, `.catch-basket`, `.bomb-explosion`, `.shake`）
  - 响应式布局（`clamp()`, `min()`, CSS Grid）

---

# 4 前端架构解析

## 4.1 为什么用 React + Vite，不用 Next.js / Vue

1. **React**：团队熟悉，生态丰富，JSX 灵活性高。
2. **Vite**：启动快、HMR 快，适合本地开发。
3. **不引入 Next.js**：不需要 SSR（纯客户端产品），不需要路由优化（当前单页应用）。
4. **不引入 Vue**：已有 React 经验，且 React 19 的并发特性对未来 AI 流式输出更友好。

## 4.2 为什么不用 UI 组件库和 Tailwind

- **产品要求独特的儿童视觉风格**：星星、泡泡、浮动动画、渐变色，标准组件库无法满足。
- **控制打包体积**：不引入额外依赖，纯 CSS 可控。
- **学习成本**：对于一个快速原型项目，写纯 CSS 比覆盖组件库样式更快。

## 4.3 App.jsx 状态管理详解

App.jsx 使用 50+ 个 `useState` 管理状态，按功能域可划分为：

### 全局视图状态
```javascript
const [view, setView] = useState('cover')  // cover | home | kindergartenHome | kindergartenActivity | kindergartenGame | advancedStem | taskCard
```

### 调试与配置状态
```javascript
const [showDebugPanel, setShowDebugPanel] = useState(false)
const [modelPreference, setModelPreference] = useState('pro')  // pro | flash，存 localStorage
const [gameEnabled, setGameEnabled] = useState(true)  // 家长控制：是否开启小游戏
```

### 语音状态
```javascript
const [autoReadEnabled, setAutoReadEnabled] = useState(true)
const [mascotMood, setMascotMood] = useState('idle')
const [speechInputSupported, setSpeechInputSupported] = useState(false)
const [isListening, setIsListening] = useState(false)
```

### 幼儿园启蒙状态
```javascript
const [kindergartenLevel, setKindergartenLevel] = useState(null)
const [kindergartenMode, setKindergartenMode] = useState(null)
const [kindergartenStep, setKindergartenStep] = useState('answer')  // answer | explain | restate | transfer | reward
const [kindergartenStars, setKindergartenStars] = useState(0)
const [gameTickets, setGameTickets] = useState(0)
```

### 数学讲题状态（最复杂）
```javascript
const [selectedTask, setSelectedTask] = useState(null)
const [chatMessages, setChatMessages] = useState([])
const [chatStage, setChatStage] = useState('explain')  // explain | follow_up | restate | complete
const [chatProgress, setChatProgress] = useState(20)
const [conceptState, setConceptState] = useState(defaultConceptState)
const [lastChatMeta, setLastChatMeta] = useState(null)  // DeepSeek 调试信息
```

### 小游戏状态
```javascript
const [fallingStars, setFallingStars] = useState([])
const [gameScore, setGameScore] = useState(0)
const [gameTimeLeft, setGameTimeLeft] = useState(15)
const [gameRunning, setGameRunning] = useState(false)
```

## 4.4 页面切换机制

没有使用 React Router，而是通过 `view` state + 条件渲染实现：

```jsx
<main className={view === 'cover' ? 'app-shell cover-shell' : 'app-shell'}>
  {view === 'cover' && renderCoverPage()}
  {view === 'home' && renderHomePage()}
  {view === 'kindergartenHome' && renderKindergartenHome()}
  {view === 'kindergartenActivity' && renderKindergartenActivity()}
  {view === 'kindergartenGame' && renderKindergartenStarGame()}
  {view === 'advancedStem' && renderAdvancedStemPage()}
  {view === 'taskCard' && selectedTask && renderTaskCard()}
</main>
```

**为什么这样设计**：
- 当前产品阶段页面数量可控（< 10 个）。
- 状态需要在页面间共享（如 stars、learningRecord），Router 的页面隔离反而增加复杂度。
- 条件渲染让页面切换无刷新、可保留状态。
- **面试回答**："当前用 view state 做页面切换是因为页面少、状态共享强。如果后续扩展到 20+ 页面，我会引入 React Router + Context / Zustand。"

## 4.5 条件渲染策略

除了页面级条件渲染，每个页面内部也有大量条件渲染：

```jsx
// 幼儿园活动页按 step 渲染不同内容
{kindergartenStep === 'answer' && <答案选项 />}
{kindergartenStep === 'explain' && <原因选项 />}
{kindergartenStep === 'restate' && <豆豆复述 />}
{kindergartenStep === 'transfer' && <换一换题目 />}
{kindergartenStep === 'reward' && <领奖动画 />}
```

**面试点**：这种写法清晰直观，适合快速迭代；但缺点是每次渲染都会计算所有分支（虽然 React 会优化未渲染的分支）。

## 4.6 数据流（Props vs State）

由于几乎没有深层组件嵌套（子组件都是直接在 App.jsx 内定义的函数组件），数据流非常简单：

- **State 提升**：所有状态都定义在 App.jsx 顶层。
- **Props 传递**：子组件通过参数接收，如 `DoudouMascot({ mood, speech, onSpeak })`。
- **无 Context / Redux**：当前状态量虽多，但无跨层级传递需求。

## 4.7 Hooks 使用详解

### useState
大量使用，管理所有 UI 状态和业务流程状态。

### useEffect
三个核心用途：
1. **持久化配置到 localStorage**：
```javascript
useEffect(() => {
  localStorage.setItem('fm_model_preference', modelPreference)
}, [modelPreference])
```

2. **初始化语音支持检测**：
```javascript
useEffect(() => {
  setReadSupported(isSpeechSynthesisSupported())
  setSpeechInputSupported(Boolean(window.SpeechRecognition || window.webkitSpeechRecognition))
  return () => { /* cleanup */ }
}, [])
```

3. **自动朗读触发**：
```javascript
useEffect(() => {
  if (!autoReadEnabled) return
  let text = ''
  // 根据 view 和 step 决定朗读内容
  if (text && key !== lastAutoReadRef.current) {
    handleSpeak(text)
  }
}, [autoReadEnabled, view, kindergartenStep, ...])
```

### useMemo
用于计算当前幼儿园活动：
```javascript
const currentKindergartenActivity = useMemo(() => {
  const list = kindergartenActivities[kindergartenLevel]?.[kindergartenMode] || []
  return list[kindergartenIndex] || null
}, [kindergartenLevel, kindergartenMode, kindergartenIndex])
```

### useRef
关键用途：
- `lastAutoReadRef`：防止自动朗读重复触发。
- `speechRecognitionRef`：保存 SpeechRecognition 实例，用于 abort/stop。
- `basketXRef`, `gameScoreRef`, `gameRunningRef`：小游戏需要在 setTimeout/setInterval 回调中读取最新值，避免闭包陷阱。
- `spawnTimerRef`, `countdownTimerRef`, `starTimeoutsRef`：清理游戏定时器。

**为什么用 Ref 保存游戏状态**：因为 `setInterval` 的回调如果直接读取 state，会得到过时的闭包值。Ref 保证总是拿到最新值。

## 4.8 组件拆分

当前所有子组件都在 App.jsx 内以函数形式定义，没有单独文件：

| 组件名 | 作用 | 复用度 |
|---|---|---|
| `DoudouMascot` | 豆豆卡通形象（emoji + CSS 绘制） | 全站复用 |
| `AnimatedLesson` | 动画讲解面板（步骤切换、自动朗读） | 幼儿园/STEM/数学 |
| `NextStepHint` | 下一步提示（带箭头） | 全站复用 |
| `ReadButton` | 朗读按钮（🔊） | 全站复用 |

**面试点**："当前为了快速迭代，子组件都写在 App.jsx 内。如果继续扩展，我会把 DoudouMascot、AnimatedLesson 拆成独立组件文件，并提取 Custom Hook（如 useSpeech、useStarGame）。"

## 4.9 动画模块

### CSS 动画定义（App.css）

```css
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

@keyframes coverMascotFloat {
  0%, 100% { transform: scale(1.45) translateY(0); }
  50% { transform: scale(1.45) translateY(-12px); }
}

@keyframes bubbleIn {
  from { opacity: 0; transform: translateY(6px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-6px); }
  75% { transform: translateX(6px); }
}
```

### 动画触发逻辑

- **豆豆浮动**：CSS `animation: float 3s ease-in-out infinite`，始终运行。
- **封面按钮脉冲**：`animation: coverButtonPulse 1.4s ease-in-out infinite`。
- **对话框弹出**：`animation: bubbleIn 0.34s ease both`，每次 speech 变化时重新触发动画（通过 React key 或组件重渲染）。
- **炸弹爆炸**：接到炸弹时添加 `.shake` class，触发舞台抖动；同时显示 `.bomb-explosion` 元素。
- **星星弹出**：接到星星时添加 `.caught` class，触发 basket 弹跳动画。

## 4.10 语音模块

### TTS（文字转语音）

```javascript
// utils/speech.js
export function speakText(text, options = {}) {
  const utterance = new SpeechSynthesisUtterance(String(text))
  utterance.lang = 'zh-CN'
  utterance.rate = 0.85    // 较慢，适合儿童
  utterance.pitch = 1.1    // 略高，更亲切
  utterance.volume = 1
  window.speechSynthesis.cancel()  // 先停止之前的
  window.speechSynthesis.speak(utterance)
}
```

### STT（语音转文字）

```javascript
const recognition = new SpeechRecognition()
recognition.lang = 'zh-CN'
recognition.interimResults = false  // 只返回最终结果
recognition.maxAlternatives = 1
recognition.onresult = (event) => {
  const transcript = Array.from(event.results)
    .map(r => r[0]?.transcript)
    .join('')
  setChatInput(current => `${current}${current ? ' ' : ''}${transcript}`.trim())
}
```

**设计要点**：
- 识别结果**只填入输入框，不自动发送**，让孩子有机会修改。
- 浏览器不支持时显示友好提示，不报错。
- 麦克风权限被拒绝时给出明确引导。

## 4.11 游戏模块

### 状态机

```
idle → running → completed
            ↓
         bomb（提前结束）
```

### 核心机制

- **星星生成**：`setInterval(spawnFallingStar, 1200)`，每 1.2 秒生成一颗。
- **星星类型**：22% 概率是炸弹（`Math.random() < 0.22`），78% 是星星。
- **下落时间**：CSS `animation-duration: 2.7s` + `setTimeout(..., 2700)` 做碰撞判定。
- **碰撞检测**：`Math.abs(item.x - basketXRef.current) < 12`（百分比坐标）。
- **篮子控制**：支持鼠标/触摸拖拽（`onPointerDown/Move/Up`）。
- **炸弹惩罚**：接到炸弹立即结束游戏，显示爆炸动画和中文失败卡片。
- **得分反馈**：`setScorePop(true)` 触发 +1 分动画。

### 为什么适合儿童

- 操作简单（拖拽即可，无需精确点击）。
- 视觉反馈强（爆炸、抖动、弹出分数）。
- 正向激励为主（漏接不扣分）。
- 15 秒短时游戏，符合儿童注意力特点。

---

# 5 后端架构解析

## 5.1 为什么用 FastAPI

1. **Python 生态**：AI 项目天然适合 Python，Prompt 工程、模型调用方便。
2. **自动文档**：FastAPI 自动生成 `/docs`（Swagger UI），方便前端调试。
3. **Pydantic 校验**：请求参数自动校验和类型转换。
4. **异步支持**：虽然当前用同步调用模型（ThreadPoolExecutor 包装），但框架层面支持未来扩展。
5. **轻量快速**：比 Django 更适合微服务/原型项目。

## 5.2 为什么不用全部写在 main.py

当前 main.py 只有 315 行，如果把所有业务逻辑都写进去，会膨胀到 2000+ 行。

**拆分原则**：
- **main.py**：只负责路由注册、参数定义、HTTP 状态码返回。
- **services/**：业务逻辑，按领域拆分（chat、evaluate、task、recommendation...）。
- **llm_client.py**：模型调用基础设施。

**面试回答**："这种拆分符合单一职责原则。main.py 知道 HTTP，但不知道怎么做费曼分类；llm_chat_service 知道怎么对话，但不知道怎么发 HTTP 响应。未来如果要换框架（如 Flask），只需要重写 main.py，services 完全不用动。"

## 5.3 Service 为什么拆分

| Service | 职责 | 独立原因 |
|---|---|---|
| task_service | 题目数据管理 | 数据层可能从 JSON 换成数据库 |
| mock_chat_service | 稳定演示模式 | 与智能模式解耦，保证可用性 |
| llm_chat_service | DeepSeek 智能对话 | 最复杂，独立维护 |
| evaluation_service | Mock 诊断 | 评分规则可能频繁调整 |
| llm_evaluation_service | DeepSeek 诊断 | 当前简化，未来可扩展 |
| recommendation_service | 推荐逻辑 | 规则版，未来可接入模型 |
| unclear_book_service | 讲不清本 | 存储层可能从内存换成数据库 |

## 5.4 Prompt 为什么独立

Prompt 没有单独放在 `prompts/` 文件夹（PRODUCT PLAN 里有这个设计），而是直接内联在 `llm_chat_service.py` 的函数中。

**当前做法**：
- `build_doudou_chat_prompt()`：主对话 Prompt
- `_build_retry_messages()`：重试 Prompt
- `_build_similarity_retry_messages()`：相似性重试 Prompt
- `_build_summary_messages()`：诊断摘要 Prompt

**为什么这样设计**：
- Prompt 与业务逻辑紧密耦合（需要动态插入 concept_state、history、goal 等）。
- 纯文本文件难以处理动态拼接逻辑。
- 但所有 Prompt 都集中在 `llm_chat_service.py`，便于统一管理和版本控制。

**面试回答**："Prompt 当前内联在 Python 函数中，因为需要大量动态拼接。但我通过 `build_*_prompt()` 函数做了集中管理，没有散落在各个接口里。未来如果 Prompt 变得更多，我会考虑用 Jinja2 模板引擎做更结构化的管理。"

## 5.5 面试官为什么喜欢这种结构

1. **分层清晰**：路由 → 业务 → 基础设施，三层分离。
2. **防御性编程**：每个 Service 都有 fallback（DeepSeek 不可用时不崩溃）。
3. **可测试**：`services/` 的纯函数可以独立单元测试，不依赖 HTTP。
4. **可扩展**：新增学科、新增模型、新增存储方式，都可以局部替换。
5. **安全性**：API Key 在 `llm_client.py` 中自动脱敏，不会泄露到日志或前端。

---

# 6 AI 大模型调用流程

## 6.1 完整调用链路

```
用户输入一句话（如"应该是4+4+4"）
    │
    ▼
前端：App.jsx handleSendExplanation()
    ├── 拼接消息数组 outgoingMessages
    ├── setChatLoading(true) → 显示"豆豆正在认真想"
    └── 调用 llmChat({ task_id, stage, messages, model_preference })
    │
    ▼ POST /api/llm_chat
后端：main.py llm_chat()
    ├── Pydantic 校验 MockChatRequest
    └── 调用 build_llm_chat_reply(task_id, messages, stage, action, model_preference)
    │
    ▼
llm_chat_service.py build_llm_chat_reply()
    │
    ├── Step 1: 提取最新输入
    │   _latest_user_explanation(messages) → "应该是4+4+4"
    │
    ├── Step 2: 质量分类
    │   classify_user_explanation("应该是4+4+4", task)
    │   ├── _normalize() → "应该是4+4+4"（统一全角、中文数字）
    │   ├── _collect_signals() → ["mentions_repeated_addition", "mentions_answer"]
    │   ├── _build_concept_state() → { repeated_addition_given: true, groups_identified: true, ... }
    │   └── 返回 { quality: "partial", concept_state: {...} }
    │
    ├── Step 3: 决策下一步
    │   _decide_next_step(task, stage="explain", classification, messages, action="send_message")
    │   └── select_question_goal() → goal_type="misconception_check"
    │       （因为 repeated_addition_given=true，但还没解释为什么不是 3+4）
    │   返回 decision: { next_stage: "follow_up", progress: 65, goal: {...} }
    │
    ├── Step 4: 判断是否用规则回复
    │   _should_use_rule_response() → false（quality 不是 empty）
    │
    ├── Step 5: 构建 Prompt
    │   _build_history_context(messages) → 压缩最近 8 轮对话
    │   build_doudou_chat_prompt(task, latest_input, classification, decision, messages, history)
    │   ├── 系统设定："你叫豆豆，是小学二年级小朋友..."
    │   ├── 题目信息：当前题目、初始误区、讲题目标
    │   ├── 概念状态：已讲清 / 未讲清
    │   ├── 费曼阶段 + 追问目标
    │   ├── 历史对话（压缩后）
    │   └── 用户最新输入
    │   返回 prompt_messages（单条 user role）
    │
    ├── Step 6: 调用 DeepSeek
    │   _call_chat_llm_debug(prompt_messages, max_tokens=800, model_preference)
    │   └── llm_client.call_llm_debug()
    │       ├── load_llm_config() → 从 .env 读取 API Key
    │       ├── resolve_model_name(model_preference) → "deepseek-v4-pro" 或 "deepseek-v4-flash"
    │       ├── OpenAI client.chat.completions.create()
    │       │   ├── model: "deepseek-v4-flash"
    │       │   ├── temperature: 1.0
    │       │   ├── max_tokens: 800
    │       │   ├── reasoning_effort: "high"
    │       │   └── extra_body: { thinking: { type: "enabled" } }
    │       └── 返回 { ok: true, content: "我明白4+4+4啦...", finish_reason: "stop", ... }
    │
    ├── Step 7: 清洗回复
    │   _clean_reply(content) → 去掉前缀、截断到 2 句、补全标点
    │
    ├── Step 8: 相似性检测
    │   is_too_similar_to_recent_ai(cleaned_reply, messages) → false
    │
    ├── Step 9: 追问护栏
    │   _repair_reply_for_goal(cleaned_reply, task, classification, decision)
    │   ├── goal_type === "misconception_check"
    │   ├── 检测回复中是否包含"为什么不能直接算3+4"
    │   ├── 如果漏掉 → _append_short_question() 自动追加
    │   └── 返回 { reply: "我明白4+4+4啦...那为什么不能直接算3+4呢？", repair_applied: true }
    │
    ├── Step 10: 组装响应
    │   _llm_response(reply, decision, classification, prompt_messages, retry_used, llm_trace)
    │   └── 返回 { reply, next_stage, progress, status: "llm", concept_state, goal_type, goal_text, llm_trace, debug }
    │
    ▼
前端接收响应
    ├── setChatMessages([...messages, { role: 'ai_student', content: data.reply }])
    ├── setChatStage(data.next_stage)
    ├── setChatProgress(data.progress)
    ├── setConceptState(data.debug.concept_state)
    ├── setLastChatMeta({ status, llmTrace, goalText, goalType })
    └── setMascotMood('speaking')
    │
    ▼
自动朗读触发
    useEffect 检测到 latestAiMessage 变化
    └── handleSpeak(data.reply) → SpeechSynthesisUtterance
```

## 6.2 History 注入详解

### 为什么需要 History

如果不注入历史，DeepSeek 每轮只看用户最新输入，会重复问已经讲过的问题（如"能写成重复加法吗"）。

### 如何压缩 History

```python
def build_compact_dialogue_context(messages, max_turns=8):
    entries = []
    for message in messages:
        role = message.get("role")
        if role not in {"ai_student", "student_teacher", "user"}:
            continue
        content = " ".join(str(message.get("content", "")).strip().split())
        if not content:
            continue
        speaker = "豆豆" if role == "ai_student" else "用户"
        if len(content) > 90:
            content = f"{content[:90]}..."
        entries.append(f"{speaker}：{content}")
    entries = entries[-max_turns:]  # 只保留最近 8 轮
    return "对话历史：\n" + "\n".join(entries)
```

**设计要点**：
- 只保留最近 8 轮（防止 Prompt 过长）。
- 单条内容超过 90 字符截断（防止历史喧宾夺主）。
- 角色名转换为"豆豆"和"用户"（更自然）。

## 6.3 Prompt 拼接详解

Prompt 采用**单条 user message** 形式（而非 system + user），因为测试发现 DeepSeek 对复杂 system prompt 可能出现空回复。

Prompt 结构：
```
[角色设定]
[约束条件]
[费曼学习法目标]
[参考风格示例]
[当前题目]
[豆豆最初误区]
[讲题目标]
[用户已经讲清：...]
[用户还没讲清：...]
[当前费曼阶段：...]
[当前追问目标：...]
[输入质量提示：...]
[禁止重复问：...]
[表达变化提示：...]
[对话历史]
[用户最新输入]
[输出要求：只输出豆豆下一句话]
```

**面试点**："我把 Prompt 设计得像一份'教学剧本'，告诉 DeepSeek 当前演到哪一幕、下一句该说什么、不能说什么。这样即使模型能力有限，也能在规则层的约束下给出合格的回复。"

## 6.4 Few-Shot 设计

Prompt 中包含参考风格示例（非严格 few-shot，是风格提示）：

```
- 用户只说答案时：答案我听到啦，可是我还没学会方法...
- 用户说出重复加法时：我听懂这一步啦...那为什么不是直接把两个数字相加呢？
- 用户说不知道时：没关系，我们一步一步来...
```

**为什么这样设计**：
- 严格 few-shot（带固定输入输出对）会限制模型灵活性。
- 风格提示既给出了参考，又允许模型根据上下文自由发挥。

## 6.5 Temperature

固定为 `1.0`：
- 教育场景需要多样性，避免模型总是用同一种句式（如总是"没关系..."）。
- 但又不能太高（如 1.5），否则可能产生不符合儿童认知的表达。

## 6.6 上下文控制

- **max_tokens=800**：限制回复长度，防止模型输出过长。
- **max_history_turns=8**：限制历史轮数，防止 Prompt 超过模型上下文上限。
- **prompt_chars 监控**：调试面板显示 prompt 字符数，用于优化。

## 6.7 模型切换（Pro / Flash）

```python
SUPPORTED_MODELS = {
    "pro": "deepseek-v4-pro",
    "flash": "deepseek-v4-flash",
}
```

- **Pro**：质量更高，适合正式讲题和诊断。
- **Flash**：速度更快，成本更低，适合测试和简单对话。
- 切换方式：前端 `modelPreference` state → 传入 `model_preference` 参数 → `resolve_model_name()` 解析。

## 6.8 Debug 信息来源

```javascript
// 前端调试面板展示
lastChatMeta = {
  status: data.status,                    // llm / mock_fallback / rule
  retryUsed: trace.retry_used,
  llmTrace: {
    used_llm: true/false,
    llm_raw_reply: "...",                // DeepSeek 原始返回
    final_reply_source: "llm_raw" / "llm_repaired" / "rule_draft" / "mock_fallback",
    model_name: "deepseek-v4-flash",
    used_history: true,
    history_turns_used: 6,
    prompt_variant: "history_aware_doudou_v1",
    finish_reason: "stop",
    content_length: 42,
  },
  goalType: data.goal_type,
  goalText: data.goal_text,
}
```

---

# 7 费曼学习法实现机制

## 7.1 为什么设计"孩子教豆豆"

传统学习是"输入式"的（老师讲、学生听），而费曼学习法的核心是**"输出式"**：如果你能用自己的话把一个概念教给别人，说明你真正理解了。

小老师 AI 把这个过程游戏化：
- **教的对象不是人，是 AI**：孩子没有社交压力，不会因为"教不好"而尴尬。
- **AI 会犯错**：豆豆会暴露典型误区（如"我觉得是 3+4=7"），孩子必须纠正它。
- **AI 会追问**：豆豆不会假装听懂，讲不清就继续问。
- **AI 会复述**：最后让豆豆复述一遍，孩子可以确认它是否真的懂了。

## 7.2 完整流程详解

### Step 1：看动画（AnimatedLesson）

- 进入题目后，孩子可以先看动画讲解。
- 动画分步骤展示：题目情境 → 关键数量 → 解题思路 → 常见误区。
- 每步配有语音朗读，支持"再听一遍"。

**为什么先让看动画**：降低认知门槛，让基础薄弱的孩子也能进入状态。

### Step 2：做题（选择题 / 输入讲解）

- **幼儿园/物理/化学**：先做一道选择题，确保孩子至少知道正确答案。
- **数学 DeepSeek 模式**：直接开始讲题，因为重点是"讲清楚"而非"选对"。

### Step 3：讲原因（用户输入讲解）

- 孩子需要用自己的话解释"为什么"。
- 后端通过 `classify_user_explanation()` 判断讲解质量。

### Step 4：豆豆追问（AI 反馈）

- 如果孩子只说答案（"12"），豆豆会追问："答案我听到啦，可是我还不知道方法。"
- 如果孩子说了重复加法（"4+4+4"），豆豆会追问："那为什么不能直接算 3+4 呢？"
- 如果孩子说"不知道"，豆豆会降低难度："没关系，你先帮我找一找，题目里有几盒彩笔？"

### Step 5：豆豆复述（Restate）

- 当孩子讲清了数量关系、重复加法、误区纠正、变式迁移后，进入复述阶段。
- 豆豆会说："我试着说一遍：原题是 3 盒，每盒 4 支，所以是 3 个 4。这样说对吗？"

### Step 6：迁移题（Variant Transfer）

- 豆豆问："如果变成 4 盒、每盒 3 支，和原来的故事一样吗？"
- 这检验孩子是否真正理解"3 个 4"和"4 个 3"的区别，而非只会背答案。

### Step 7：总结（小老师报告）

- 生成费曼讲解指数（0-100）。
- 五维评分：答案正确性、概念解释力、误区纠正力、迁移表达力、表达清晰度。
- 已掌握点 vs 继续练习点。
- 家长小结（可折叠）。

### Step 8：奖励（星星 + 小游戏）

- 完成一题获得 1 颗小老师星星。
- 每 5 颗星星解锁 1 次"接住小星星"小游戏。
- 正向激励，维持学习动力。

## 7.3 为什么符合费曼学习法

| 费曼步骤 | 产品对应环节 |
|---|---|
| 选择一个概念 | 选择一道题目 |
| 假装教给一个小学生 | 教给豆豆（二年级水平） |
| 发现理解缺口 | 豆豆追问讲不清的地方 |
| 回顾和简化 | 孩子补充解释、纠正误区 |
| 用简单语言复述 | 豆豆复述，孩子确认 |

## 7.4 心理学依据

1. **主动回忆效应（Active Recall）**：通过"讲解"迫使大脑主动提取知识，比被动阅读记忆更深刻。
2. **生成效应（Generation Effect）**：自己生成解释比听别人解释学习效果更好。
3. **脚手架理论（Scaffolding）**：豆豆的追问是分层的，从简单到复杂，逐步搭建理解。
4. **最近发展区（ZPD）**：豆豆的误区是精心设计的"典型错误"，刚好在孩子能纠正的范围内。

## 7.5 教育学依据

1. **建构主义学习理论**：知识不是被动接受的，而是学习者主动建构的。孩子在教豆豆的过程中建构自己的理解。
2. **同伴辅导（Peer Tutoring）**：研究表明，教别人比自己学收获更大（"辅助者效应"）。
3. **即时反馈**：豆豆立即反馈"听懂/没听懂"，符合教育心理学中"反馈延迟越短效果越好"的原则。
4. **游戏化学习（Gamification）**：星星、徽章、小游戏等外在动机，逐步培养内在学习动机。

## 7.6 优点

1. **暴露隐性漏洞**：能发现"答案对但讲不清"的问题，传统测试无法发现。
2. **培养元认知能力**：孩子需要思考"我怎么让豆豆听懂"，这是对自己思维的反思。
3. **低压力环境**：教 AI 没有社交压力，敢于尝试和犯错。
4. **个性化路径**：根据讲不清点推荐下一题，而非固定顺序。
5. **多模态支持**：动画、语音、文字、游戏，适应不同学习风格。

## 7.7 不足

1. **当前题库有限**：只有 8 道数学题 + 少量幼儿园/物理/化学题。
2. **评估精度待提升**：mock 诊断是规则版，DeepSeek 诊断当前也简化了。
3. **缺乏长期追踪**：讲不清本存内存，刷新页面丢失，无法形成长期学习画像。
4. **语音输入依赖浏览器**：不支持所有浏览器，且准确率有限。
5. **低龄儿童打字困难**：虽然有语音输入，但 4-5 岁儿童操作仍有门槛。
6. **缺乏真人教师介入**：完全自动化，无法处理极端特殊情况。

## 7.8 后续优化方向

1. **扩充题库**：覆盖更多年级、更多学科。
2. **接入真实 LLM 诊断**：让 DeepSeek 真正分析对话记录，生成个性化报告。
3. **持久化学习记录**：接入数据库或 localStorage，保留长期数据。
4. **图片上传**：孩子可以拍照上传作业，AI 识别题目。
5. **更自然的语音交互**：从"识别后手动发送"升级为"语音对话"（VAD + 连续识别）。
6. **数字人/虚拟形象**：用 3D 角色替代 emoji，增强沉浸感。
7. **家长端小程序**：让家长随时查看孩子进度和薄弱点。


---

# 8 卡通人物系统

## 8.1 DoudouMascot 组件解析

```jsx
function DoudouMascot({ mood = 'idle', speech = '', size = 'medium', showSpeech = true, onSpeak }) {
  return (
    <div className={`doudou-mascot ${mood} ${size}`}>
      <div className="doudou-body" aria-hidden="true">
        <span className="doudou-ear left" />
        <span className="doudou-ear right" />
        <div className="doudou-face">
          <span className="doudou-eyes">{mascotFaces[mood] || mascotFaces.idle}</span>
          <span className="doudou-mouth" />
        </div>
        <span className="doudou-hand left" />
        <span className="doudou-hand right" />
        {mood === 'thinking' && <span className="doudou-thinking-dots">...</span>}
        {mood === 'happy' || mood === 'celebrating' ? <span className="doudou-happy-stars">⭐ ✨</span> : null}
        {mood === 'confused' && <span className="doudou-question">?</span>}
      </div>
      {showSpeech && speech && (
        <div className="doudou-speech-bubble">
          <span>{speech}</span>
          {onSpeak && <button type="button" className="tiny-read-button" onClick={onSpeak}>🔊</button>}
        </div>
      )}
    </div>
  )
}
```

## 8.2 状态机设计

```javascript
const mascotFaces = {
  idle: '😊',        // 微笑，默认状态
  thinking: '🤔',    // 思考，等待 AI 回复时
  happy: '😄',       // 开心，答对或讲清楚时
  confused: '😕',    // 困惑，答错或讲不清时
  speaking: '😮',    // 说话，朗读或显示新消息时
  celebrating: '🤩', // 庆祝，完成闭环或领奖时
  oops: '😵',        // 哎呀，答错或接到炸弹时
  curious: '🧒',     // 好奇，引导下一步时
}
```

## 8.3 什么时候切换

| 场景 | 前一状态 | 新状态 | 切换逻辑位置 |
|---|---|---|---|
| 页面刚加载 | - | idle | 默认值 |
| 用户点击发送 | idle/happy | thinking | `handleSendExplanation` 中 `setMascotMood('thinking')` |
| DeepSeek 返回成功 | thinking | speaking | `handleSendExplanation` 成功回调 `setMascotMood('speaking')` |
| 答对幼儿园答案 | idle | happy | `handleKindergartenAnswer` 中 `setMascotMood('happy')` |
| 答错幼儿园答案 | idle | oops | `handleKindergartenAnswer` 中 `setMascotMood('oops')` |
| 答错原因 | happy | confused | `handleKindergartenExplanation` 错误分支 |
| 讲题出错/异常 | thinking | confused | `handleSendExplanation` catch 分支 |
| 点击"豆豆学会啦" | speaking | celebrating | `handleCompleteTask` 中 `setMascotMood('celebrating')` |
| 语音朗读开始 | 任意 | speaking | `speakText` 的 `onStart` 回调 |
| 语音朗读结束 | speaking | 恢复之前 | `speakText` 的 `onEnd` 回调 |

## 8.4 为什么这样设计

1. **Emoji 而非图片**：零依赖、零加载时间、跨平台一致、可缩放。
2. **8 种状态覆盖全场景**：从等待、思考、开心、困惑到庆祝，完整映射儿童学习情绪曲线。
3. **CSS 绘制身体**：耳朵、手、嘴巴用 CSS 绘制，只有脸用 emoji，兼顾性能和表现力。
4. **状态恢复机制**：语音结束后恢复到之前状态（通过 `previousMood` 变量），避免状态混乱。

## 8.5 动画如何驱动交互体验

- **浮动动画**：`.doudou-face` 有 `animation: float 3s ease-in-out infinite`，让豆豆始终有"呼吸感"，不死板。
- **思考省略号**：`thinking` 状态时显示 `...`，配合 CSS 逐字显示动画，模拟"正在想"。
- **困惑问号**：`confused` 时头顶出现 `?`，孩子立刻知道"豆豆没听懂"。
- **庆祝星星**：`celebrating` 时周围出现 `⭐ ✨`，强化正向反馈。
- **气泡动画**：`.doudou-speech-bubble` 有 `animation: bubbleIn 0.34s ease both`，每次新消息都有弹出效果。

---

# 9 动画系统

## 9.1 AnimatedLesson 组件解析

```jsx
function AnimatedLesson({ lessonSteps, title, stepIndex, onStepChange, onClose, autoReadEnabled, onSpeak }) {
  const step = lessonSteps[stepIndex]
  const isLast = stepIndex >= lessonSteps.length - 1
  
  const goToStep = (next) => {
    const bounded = Math.max(0, Math.min(next, lessonSteps.length - 1))
    stopSpeaking()
    onStepChange(bounded)
    if (autoReadEnabled) {
      window.setTimeout(() => onSpeak?.(lessonSteps[bounded]?.text, { silentUnsupported: true }), 60)
    }
  }

  return (
    <div className="animated-lesson-panel">
      <div className="animated-lesson-header">
        <h3>{title}</h3>
        <button onClick={onClose}>先不看</button>
      </div>
      <div className={`animated-lesson-stage action-${step.action}`}>
        <DoudouMascot mood={isLast ? 'celebrating' : 'speaking'} speech={step.text} />
        <div className="animated-visual-wrap">
          <div className="animated-main-visual">{step.visual}</div>
          {step.highlight && <div className="animated-highlight">{step.highlight}</div>}
        </div>
      </div>
      <p className="animated-lesson-text">{step.text}</p>
      <div className="lesson-progress-dots">
        {lessonSteps.map((_, index) => (
          <button className={index === stepIndex ? 'active-dot' : ''} onClick={() => goToStep(index)} />
        ))}
      </div>
      <div className="chat-actions">
        <button onClick={() => goToStep(stepIndex - 1)} disabled={stepIndex === 0}>上一步</button>
        <button onClick={() => onSpeak?.(step.text)}>再听一遍</button>
        <button onClick={() => isLast ? onClose() : goToStep(stepIndex + 1)}>
          {isLast ? '我们回去试一试吧！' : '下一步'}
        </button>
      </div>
    </div>
  )
}
```

## 9.2 讲解步骤设计

每个动画步骤包含：
```javascript
{
  visual: '📦📦📦',      // 视觉元素（emoji 或文字）
  text: '这里有 3 盒彩笔。', // 讲解文字
  highlight: '3 盒',      // 高亮关键词
  action: 'show' | 'count' | 'compare' | 'highlight' | 'question'
}
```

## 9.3 进度点设计

- 底部圆点指示当前步骤，可点击跳转。
- 已完成步骤和当前步骤有视觉区分（`active-dot`）。

## 9.4 自动播放与语音同步

```javascript
useEffect(() => {
  if (!autoReadEnabled) return
  let text = ''
  if (view === 'kindergartenActivity' && currentKindergartenActivity) {
    if (kindergartenStep === 'answer') text = currentKindergartenActivity.prompt
    if (kindergartenStep === 'explain') text = currentKindergartenActivity.feynmanQuestion
    // ...
  }
  if (text && key !== lastAutoReadRef.current) {
    lastAutoReadRef.current = key
    handleSpeak(text, { silentUnsupported: true })
  }
}, [autoReadEnabled, view, kindergartenStep, ...])
```

**同步策略**：
- 页面/步骤变化时自动触发朗读。
- 使用 `lastAutoReadRef` 防止同一内容重复朗读。
- 切换步骤时先 `stopSpeaking()`，避免声音重叠。

## 9.5 为什么适合儿童

1. **视觉优先**：大量 emoji 和图形，文字少。
2. **步骤可控**：孩子可以自己点"上一步/下一步"，掌控学习节奏。
3. **即时语音**：每步自动朗读，不识字的孩子也能理解。
4. **可跳过**："先不看"按钮尊重孩子选择，不强迫。
5. **正向结尾**：最后一步豆豆庆祝，给孩子成就感。

---

# 10 语音系统

## 10.1 Web Speech API 概述

项目使用浏览器原生 Web Speech API，分为两部分：

1. **SpeechSynthesis（TTS）**：文字转语音，用于朗读豆豆的话。
2. **SpeechRecognition（STT）**：语音转文字，用于孩子语音输入。

## 10.2 SpeechRecognition 详解

### 浏览器支持情况

```javascript
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
setSpeechInputSupported(Boolean(SpeechRecognition))
```

- **Chrome / Edge**：完整支持（基于 Google 云识别）。
- **Safari**：支持 `webkitSpeechRecognition`。
- **Firefox**：不支持（2026 年仍不支持）。
- **移动端**：iOS Safari 和 Android Chrome 通常支持。

### 为什么浏览器支持情况不同

SpeechRecognition 不是 W3C 正式标准，目前处于**草案阶段**。Chrome 实现了基于云的识别（需要网络），而其他浏览器出于隐私、标准未定型等原因未实现。

### 当前实现

```javascript
const recognition = new SpeechRecognition()
recognition.lang = 'zh-CN'
recognition.interimResults = false  // 不要中间结果，减少干扰
recognition.maxAlternatives = 1

recognition.onstart = () => {
  setIsListening(true)
  setSpeechMessage('正在听你说……')
}

recognition.onresult = (event) => {
  const transcript = Array.from(event.results)
    .map((result) => result[0]?.transcript || '')
    .join('')
    .trim()
  setChatInput((current) => `${current}${current ? ' ' : ''}${transcript}`.trim())
  setSpeechMessage('已放进输入框，检查后再发送。')
}

recognition.onerror = (event) => {
  if (event.error === 'not-allowed') {
    setSpeechMessage('需要允许麦克风权限，才能使用语音输入。')
  } else if (event.error === 'no-speech') {
    setSpeechMessage('没有听清楚，可以再说一次。')
  }
}

recognition.onend = () => {
  setIsListening(false)
}
```

### 设计决策

- **识别结果只填入输入框，不自动发送**：给孩子检查和修改的机会，避免识别错误直接发送。
- **单次识别**：`interimResults=false`，只返回最终结果，减少 UI 抖动。
- **错误分级提示**：权限问题、无语音、其他错误，分别给出不同提示。

## 10.3 SpeechSynthesis 详解

```javascript
export function speakText(text, options = {}) {
  const utterance = new SpeechSynthesisUtterance(String(text))
  utterance.lang = 'zh-CN'
  utterance.rate = 0.85    // 语速较慢，儿童更易理解
  utterance.pitch = 1.1    // 音高略高，更亲切
  utterance.volume = 1
  utterance.onstart = () => options.onStart?.()
  utterance.onend = () => options.onEnd?.()
  utterance.onerror = () => options.onError?.()
  window.speechSynthesis.cancel()  // 停止之前的朗读
  window.speechSynthesis.speak(utterance)
  return true
}
```

### 为什么 rate=0.85, pitch=1.1

- **rate=0.85**：成人默认 1.0，儿童需要更慢的语速来跟上。
- **pitch=1.1**：略高的音高更符合儿童对"可爱、友好"声音的偏好。
- **cancel() 再 speak()**：避免多条语音排队播放，确保最新内容优先。

## 10.4 为什么自动化环境无法测试真实麦克风

1. **权限问题**：SpeechRecognition 需要用户显式授权麦克风，自动化测试（如 Puppeteer/Playwright）难以模拟真实授权流程。
2. **云依赖**：Chrome 的语音识别是云端服务，CI 环境可能没有网络或被认为是无头浏览器而拒绝服务。
3. **无音频输入**：自动化环境没有真实音频流，无法提供语音输入。

## 10.5 如何接后端 ASR

当前架构如果要接入后端 ASR（如 Whisper、阿里云语音识别）：

```
用户点击语音按钮
  ↓
前端使用 MediaRecorder 录制音频 Blob
  ↓
POST /api/asr (新增接口，multipart/form-data)
  ↓
后端接收音频 → 调用 Whisper API / 阿里云 ASR
  ↓
返回 transcript
  ↓
前端 setChatInput(transcript)
```

**优势**：
- 不依赖浏览器支持，所有浏览器可用。
- 识别准确率通常高于浏览器内置识别。
- 可支持更长语音输入（浏览器识别通常有时长限制）。

## 10.6 如何接后端 TTS

当前 TTS 是浏览器内置，如果要接入后端 TTS（如阿里云语音合成、Azure TTS）：

```
需要朗读的文字
  ↓
POST /api/tts { text: "..." }
  ↓
后端调用 TTS 服务 → 返回音频文件 URL 或音频流
  ↓
前端 new Audio(url).play()
```

**优势**：
- 声音质量更高（支持多种音色）。
- 跨浏览器一致。
- 可以缓存常用语音。

## 10.7 如何升级成完整语音助手

1. **VAD（语音活动检测）**：检测用户何时开始/停止说话，自动开始/结束识别。
2. **连续对话**：一轮讲题中，孩子说、豆豆答、孩子再说，全程无需点击按钮。
3. **打断能力**：孩子说新内容时，自动停止豆豆的朗读。
4. **情感语音**：TTS 支持根据豆豆 mood 切换语气（开心、困惑、思考）。
5. **降噪处理**：对接后端 ASR，先对音频做降噪和端点检测。

---

# 11 游戏系统

## 11.1 小游戏概述

- **名称**：接住小星星（Catch the Star）
- **位置**：幼儿园启蒙模式，累计 5 颗星星解锁 1 次机会
- **时长**：15 秒
- **目标**：拖动篮子接住下落的星星，躲开炸弹

## 11.2 状态机

```javascript
// 相关状态
const [gameRunning, setGameRunning] = useState(false)       // 是否进行中
const [gameTimeLeft, setGameTimeLeft] = useState(15)        // 剩余时间
const [gameScore, setGameScore] = useState(0)               // 得分
const [gameResult, setGameResult] = useState(null)          // null | 'win' | 'done' | 'bomb'
const [gameEndedByBomb, setGameEndedByBomb] = useState(false)
const [starGameCompleted, setStarGameCompleted] = useState(false)
```

## 11.3 星星与炸弹

```javascript
const spawnFallingStar = () => {
  const item = {
    id: `${Date.now()}-${starIdRef.current}`,
    type: Math.random() < 0.22 ? 'bomb' : 'star',  // 22% 炸弹概率
    x: Math.round(8 + Math.random() * 84),          // 8% ~ 92% 水平位置
  }
  setFallingStars((items) => [...items, item])

  const timerId = window.setTimeout(() => {
    const caught = Math.abs(item.x - basketXRef.current) < 12
    if (caught && item.type === 'bomb') {
      setExplosion({ id: item.id, x: item.x, y: 76 })
      finishStarGame(gameScoreRef.current, 'bomb')
      return
    }
    if (caught) {
      setGameScore((score) => { gameScoreRef.current = score + 1; return score + 1 })
      setScorePop(true)
      setStarGameFeedback('接住啦！+1 ⭐')
    }
    setFallingStars((items) => items.filter((star) => star.id !== item.id))
  }, 2700)  // 2.7 秒后落到底部
}
```

## 11.4 篮子控制

```javascript
const updateBasketPositionFromPointer = (event) => {
  const rect = gameStageRef.current.getBoundingClientRect()
  const nextX = Math.max(6, Math.min(94, ((event.clientX - rect.left) / rect.width) * 100))
  setBasketX(nextX)
  basketXRef.current = nextX
}
```

- 使用 Pointer Events（支持鼠标和触摸）。
- 位置用百分比表示，适配不同屏幕宽度。
- 限制在 6%~94% 范围内，避免篮子跑出屏幕。

## 11.5 奖励机制

- 每接住 1 颗星星 → +1 分，即时显示 `scorePop` 动画。
- 15 秒结束时：
  - 得分 ≥ 5：显示"太棒啦！"
  - 得分 < 5：显示鼓励语"下次一定更多！"
- 小游戏机会 -1（无论结果如何，消耗一次机会）。

## 11.6 为什么设计成这样

1. **操作极简**：拖拽即可，无需精确点击（适合幼儿精细动作发展）。
2. **正向激励为主**：漏接不扣分，降低挫败感。
3. **炸弹增加刺激**：适度风险让游戏更有趣，但接到炸弹只是结束游戏，没有严厉惩罚。
4. **短时高频**：15 秒符合幼儿注意力持续时间（通常 5-15 分钟，但小游戏应更短）。
5. **星星与学习挂钩**：只有学习才能赚星星，星星才能玩游戏，形成"学习-奖励-动力"闭环。

## 11.7 如何防止重复领奖

```javascript
const handleClaimKindergartenReward = () => {
  const alreadyCompleted = completedKindergartenIds.includes(activity.id)
  if (alreadyCompleted) return  // 已完成的题不再发星
  
  setKindergartenStars((current) => current + 1)
  setCompletedKindergartenIds((ids) => [...ids, activity.id])
}
```

- `completedKindergartenIds` 数组记录已奖励的题目 ID。
- 同一题反复进入 reward 阶段，不会重复发星。

## 11.8 如何扩展更多小游戏

当前小游戏内嵌在 App.jsx 中，扩展思路：

1. **提取游戏 Hook**：`useStarGame()` 封装所有游戏逻辑。
2. **游戏工厂模式**：
```javascript
const games = {
  catchStar: { component: StarGame, unlockAt: 5, cost: 1 },
  memoryCard: { component: MemoryGame, unlockAt: 10, cost: 1 },
  numberMaze: { component: MazeGame, unlockAt: 15, cost: 2 },
}
```
3. **独立游戏文件**：每个游戏一个目录 `src/games/*/Game.jsx + logic.js + styles.css`。
4. **后端排行榜**：接入数据库，记录最高分，增加竞争性。

---

# 12 数据结构解析

## 12.1 后端核心对象

### Question（题目）

```json
{
  "id": "math_g2_mul_001",
  "mode": "小学二年级数学",
  "grade": 2,
  "subject": "math",
  "title": "3个4是多少",
  "knowledge_point": "乘法的意义",
  "question": "小明有3盒彩笔，每盒4支，一共有多少支彩笔？",
  "answer": "12",
  "difficulty": "easy",
  "teaching_goal": "让AI小同学理解乘法表示几个相同加数相加。",
  "key_concepts": ["每盒4支", "一共有3盒", "3个4相加", "乘法表示重复加法"],
  "misconceptions": [
    {
      "type": "加法误用",
      "ai_student_line": "我觉得是3+4=7，因为题目里有3和4。这样对吗？"
    },
    {
      "type": "因子含义混淆",
      "ai_student_line": "3×4和4×3都等于12，那它们在这个故事里是不是完全一样？"
    }
  ],
  "evaluation_focus": [
    "是否能说明为什么不是3+4",
    "是否能说明3个4相加的含义",
    "是否能用简单语言解释乘法"
  ]
}
```

**字段解析**：
- `id`：唯一标识，格式 `math_g2_mul_001`（学科_年级_知识点_序号）。
- `knowledge_point`：知识点名称，用于推荐和报告分类。
- `misconceptions`：典型误区数组，每个包含 `type`（误区名称）和 `ai_student_line`（豆豆会说的话）。
- `key_concepts`：关键概念列表，用于 mock 复述和报告生成。
- `evaluation_focus`：评价关注点，指导诊断报告生成。

**为什么这样设计**：
- 结构化题目让 AI 追问有依据，不是自由发挥。
- 误区预绑定保证每道题的 pedagogical value。
- 关键概念和关注点让评估有抓手。

### ChatMessage（对话消息）

```json
{
  "role": "student_teacher" | "ai_student" | "user",
  "content": "应该是4+4+4"
}
```

- `student_teacher`：孩子（小老师）。
- `ai_student`：豆豆（AI 小同学）。
- 后端会把 `student_teacher` 转为 `user` 发给 DeepSeek，但不会把 `ai_student` 直接发给模型（而是压缩进 history）。

### ConceptState（概念状态）

```json
{
  "answer_given": true,
  "groups_identified": true,
  "each_group_identified": true,
  "repeated_addition_given": true,
  "multiplication_meaning_explained": false,
  "variant_transfer_checked": false
}
```

**为什么这样设计**：
- 6 个布尔值构成一个"理解向量"，完整描述孩子对当前题目的理解程度。
- 规则引擎根据这个向量决定下一步追问目标，而非让模型自由发挥。
- 前端用这个向量渲染"豆豆听懂进度"进度条。

### EvaluationReport（诊断报告）

```json
{
  "task_id": "math_g2_mul_001",
  "title": "3个4是多少",
  "knowledge_point": "乘法的意义",
  "feynman_score": 82,
  "dimensions": {
    "answer_correctness": 90,
    "concept_explanation": 80,
    "misconception_correction": 85,
    "transfer_ability": 65,
    "expression_clarity": 75
  },
  "mastered_points": ["能围绕'乘法表示重复加法'进行讲解"],
  "unclear_points": ["对'因子含义混淆'还可以继续加强：3×4和4×3都等于12..."],
  "next_suggestion": "下一题建议继续练习'乘法的意义'相关应用题...",
  "parent_summary": "孩子在'乘法的意义'上能够讲出主要思路，但还需要继续练习表达完整性。"
}
```

### UnclearBookItem（讲不清本记录）

```json
{
  "id": "unclear_math_g2_mul_001_001",
  "task_id": "math_g2_mul_001",
  "title": "3个4是多少",
  "knowledge_point": "乘法的意义",
  "reason": "对'因子含义混淆'还可以继续加强：3×4和4×3都等于12...",
  "suggestion": "下一题建议继续练习'乘法的意义'相关应用题...",
  "created_at": "mock"
}
```

## 12.2 前端核心对象

### KindergartenActivity（幼儿园活动）

```javascript
{
  id: 'kg_toddler_cn_001',
  prompt: '哪个图像太阳？',
  visual: '☀️',
  answer: '日',
  options: ['日', '月', '山'],
  success: '真棒！"日"像圆圆的太阳。',
  feynmanQuestion: '为什么是"日"呢？',
  explanationOptions: ['因为它像太阳', '因为它像小狗', '因为它像水杯'],
  explanationAnswer: '因为它像太阳',
  doudouRestate: '豆豆听懂啦！"日"就像太阳一样亮。',
  knowledgePoint: '认识汉字：日',
  miniLesson: [
    { visual: '☀️', text: '这是太阳。' },
    { visual: '日', text: '"日"这个字很像太阳。' },
    { visual: '☀️ = 日', text: '看到太阳，可以想到"日"。' }
  ],
  transferQuestion: '换一换：如果再看到 ☀️，豆豆应该想到哪个答案？',
  transferOptions: ['日', '月', '山'],
  transferAnswer: '日',
  transferRestate: '豆豆明白啦！看到 ☀️，可以想到"日"。'
}
```

**字段解析**：
- `prompt`：题目文字。
- `visual`：视觉提示（emoji）。
- `feynmanQuestion / explanationOptions / explanationAnswer`：费曼闭环的"讲原因"环节。
- `doudouRestate`：豆豆复述的内容。
- `miniLesson`：动画讲解步骤。
- `transferQuestion`：迁移题，检验举一反三。

### StemActivity（进阶 STEM 活动）

```javascript
{
  id: 'stem_pre_phy_001',
  icon: '🧲',
  levelTitle: '第 1 关：磁铁吸谁',
  topic: '磁铁',
  scene: '桌上有铁夹子、橡皮和苹果。',
  question: '磁铁最可能吸住哪一个？',
  options: ['铁夹子', '橡皮', '苹果'],
  answer: '铁夹子',
  doudouMisconception: '豆豆以为磁铁什么都能吸住。',
  explainPrompt: '你能告诉豆豆，为什么磁铁更容易吸住铁夹子吗？',
  keyIdea: '磁铁喜欢吸铁一类的东西。',
  feynmanFocus: ['选出铁', '说出磁铁', '纠正都能吸'],
  transferQuestion: '磁铁能吸住铁钉吗？'
}
```

### LearningRecord（学习记录）

```javascript
{
  correctAnswers: 0,           // 答对题数
  recognizedChineseChars: 0,   // 认识汉字数
  masteredKnowledgePoints: 0   // 学会知识点数
}
```

**为什么这样设计**：
- 轻量、无登录、无数据库，适合本地原型。
- 三个维度覆盖认知（知识点）、语言（汉字）、数理（答对题）。

---

# 13 页面流程图

## 13.1 主线 A：幼儿园启蒙（前端本地规则版费曼闭环）

```
[封面页]
  │ 点击"点击体验"
  ▼
[首页]
  │ 点击"幼儿园启蒙"
  ▼
[幼儿园首页]
  │ 选年龄段（早教/小班/中班/大班）
  ▼
[选学习模式]
  │ 选"学汉字 / 学英文单词 / 学加减法"
  ▼
[活动页 - 第一步：看图点答案]
  │ 点击选项
  ├── 答错 → 显示鼓励卡片 + 看动画讲解按钮 → 可重新选择
  └── 答对 → 进入第二步
       ▼
[活动页 - 第二步：告诉豆豆为什么]
  │ 选择正确原因
  ├── 答错 → 显示提示 + 看动画讲解 → 可重新选择
  └── 答对 → 进入第三步
       ▼
[活动页 - 第三步：听豆豆复述]
  │ 显示豆豆复述内容
  │ 点击"去换一换"
  ▼
[活动页 - 第四步：换一换试试看]
  │ 完成迁移选择题
  ├── 答错 → 提示 + 可重新选择
  └── 答对 → 进入奖励
       ▼
[活动页 - 完成：领取小星星]
  │ 显示庆祝动画 + 星星 +1
  │ 点击"下一题"
  ▼
[下一道活动题] ← 循环
  │
  ▼ 累计 5 星
[小游戏入口]
  │ 点击"玩一次接住小星星"
  ▼
[接住小星星游戏]
  │ 15 秒游戏
  ├── 接到炸弹 → 爆炸动画 → 游戏结束
  └── 时间到 → 显示得分 → 回到幼儿园首页
```

## 13.2 主线 B：小学二年级数学（DeepSeek 智能模式）

```
[首页]
  │ 点击"我想学数理"
  ▼
[学进阶数理页]
  │ 第一步：选年级（小学二年级）
  ▼
[选学科]
  │ 点击"数学"
  ▼
[数学关卡列表]
  │ 显示 8 道关卡（乘法意义系列 + 生活应用系列）
  │ 点击"开始讲给豆豆听"
  ▼
[讲题页 - 豆豆小课堂]
  │
  ├── 左侧：豆豆形象 + 今日题目 + 讲题目标 + 豆豆误区 + 听懂进度
  │
  └── 右侧：对话区
       │
       ├─ 豆豆开场白："我是豆豆..."
       ├─ 豆豆误区："我觉得是 3+4=7..."
       │
       ├─ [用户输入讲解]
       │    │
       │    ▼ POST /api/llm_chat
       │    ├─ 豆豆追问（如"为什么不能直接算 3+4？"）
       │    │
       │    ├─ [用户补充讲解]
       │    │    ▼
       │    ├─ 豆豆复述："我试着说一遍..."
       │    │
       │    ├─ [用户点击"豆豆学会啦"]
       │    │    ├─ 讲解不足 → 豆豆提示"还想再听一个小步骤"
       │    │    └─ 讲解充分 → 进入完成状态
       │    │
       │    └─ 完成状态：进度 100%，获得 1 颗星星
       │
       ├─ 点击"生成小老师报告"
       │    ▼ POST /api/llm_evaluate
       │    ├─ 显示费曼讲解指数
       │    ├─ 五维评分雷达
       │    ├─ 已掌握点 / 继续练习点
       │    ├─ 下一个小任务建议
       │    └─ 折叠的家长小结
       │
       ├─ 点击"继续练习"
       │    ▼ GET /api/unclear_book
       │    └─ 显示讲不清本（本次会话内）
       │
       └─ 点击"推荐下一关"
            ▼ POST /api/next_task
            ├─ 显示推荐题目
            ├─ 推荐理由
            ├─ 下一关讲题重点
            └─ 点击"开始下一关" → 新一轮讲题页
```

## 13.3 主线 C：物理/化学（前端规则版费曼小闭环）

```
[学进阶数理页]
  │ 选年级 → 选物理/化学
  ▼
[关卡列表]
  │ 显示 3-5 道生活场景题
  │ 点击"进入这一关"
  ▼
[物理/化学详情页]
  │
  ├─ 显示生活场景 + 豆豆误区
  │
  ├─ [选择题]
  │    ├─ 答错 → 提示重新选
  │    └─ 答对 → 进入讲解
  │
  ├─ [讲给豆豆听]
  │    │ 输入解释文字
  │    │ 点击"讲给豆豆听"
  │    │
  │    ├─ 解释太短/没关键词 → 豆豆提示"还没完全听懂"
  │    └─ 解释充分 → 豆豆追问/复述
  │
  ├─ 点击"去换一换"
  │    ▼
  ├─ [换一换应用题]
  │    ├─ 答错 → 提示
  │    └─ 答对 → 进入小结
  │
  └─ [豆豆学到啦]
       ├─ 你选出了正确现象
       ├─ 你用自己的话讲了原因
       ├─ 你完成了换一换迁移题
       └─ 豆豆能用自己的话复述出来
       
       点击"选择下一关"
```

## 13.4 完整用户旅程总结

| 用户类型 | 典型旅程 | 时长 | 触点 |
|---|---|---|---|
| 幼儿园中班 | 首页 → 幼儿园启蒙 → 汉字 → 答对 3 题 → 解锁小游戏 → 玩 1 次 | 5-8 分钟 | 动画、语音、点击、拖拽 |
| 小学二年级 | 首页 → 数学 → 第 1 关 → 讲题 → 报告 → 继续练习 → 推荐下一关 | 8-12 分钟 | 打字/语音、对话、阅读 |
| 家长 | 首页 → 家长控制 → 关闭小游戏 / 切换模型 | 2 分钟 | 设置面板 |

---

# 14 所有接口说明

## 14.1 健康与配置类

### GET /api/health

- **用途**：服务健康检查。
- **请求**：无。
- **返回**：`{ status: "ok", service: "feynman-ai-backend", message: "Backend is running." }`
- **调用时机**：首页"检查后端连接"按钮。
- **错误处理**：前端显示"无法连接后端服务，请确认 FastAPI 已启动"。

### GET /api/llm/status

- **用途**：检查 DeepSeek 本地配置（不真调模型）。
- **请求**：无。
- **返回**：`{ status: "ok" | "config_error", config: { env_exists, has_api_key, api_key_preview, base_url, model_name, temperature } }`
- **调用时机**：首页调试面板"检查 DeepSeek 配置"。
- **错误处理**：`config_error` 时提示检查 `.env` 文件。

### POST /api/llm/ping

- **用途**：真实调用 DeepSeek API，确认模型可用。
- **请求**：`{ message?: string, model_preference?: string }`
- **返回**：`{ status: "llm" | "error", reply?: string, debug?: {...} }`
- **调用时机**：首页调试面板"测试 DeepSeek 连接"。
- **错误处理**：返回 `status=error` 和遮蔽后的错误信息。

## 14.2 题目类

### GET /api/modes

- **用途**：获取支持的教学模式列表。
- **请求**：无。
- **返回**：`{ modes: [{ id, name, description, enabled }] }`
- **调用时机**：进入数学关卡页时加载。

### GET /api/tasks

- **用途**：获取题目列表。
- **请求**：Query `?mode=math_grade_2`
- **返回**：`{ tasks: [{ id, title, knowledge_point, difficulty, question }] }`
- **调用时机**：进入数学关卡页。

### POST /api/start_task

- **用途**：开始一道讲题任务，返回完整任务卡片。
- **请求**：`{ task_id: string }`
- **返回**：`{ task: { id, title, question, knowledge_point, difficulty, teaching_goal, ai_student_name, ai_student_intro, initial_misconception, key_concepts, evaluation_focus, answer } }`
- **调用时机**：点击"开始讲给豆豆听"。
- **错误处理**：404 时提示题目未找到。

## 14.3 对话类

### POST /api/mock_chat

- **用途**：Mock 模式讲题对话（不调用 DeepSeek）。
- **请求**：`{ task_id, stage, messages, use_llm?, action?, model_preference? }`
- **返回**：`{ reply, next_stage, progress, status: "mock" }`
- **调用时机**：当 `use_llm=false` 或 DeepSeek fallback 时。
- **特点**：按固定 stage 推进，回复结构稳定。

### POST /api/llm_chat

- **用途**：DeepSeek 智能讲题对话（核心接口）。
- **请求**：`{ task_id, stage, messages, action?, model_preference? }`
- **返回**：`{ reply, next_stage, progress, status: "llm" | "mock_fallback" | "rule", concept_state, goal_type, goal_text, current_learning_goal, retry_used, llm_trace, debug }`
- **调用时机**：用户点击"讲给豆豆听"，且 Smart Doudou 模式。
- **错误处理**：DeepSeek 失败时自动 fallback 到 mock，前端显示"豆豆打了个小嗝"的友好提示。

### POST /api/llm/chat_debug

- **用途**：轻量调试接口，不依赖完整题目流程。
- **请求**：`{ message: string }`
- **返回**：同 `llm_chat` 格式。
- **调用时机**：开发者本地调试 Prompt。

### POST /api/llm/chat_probe

- **用途**：极简探针，测试模型是否能返回真实内容。
- **请求**：`{ message?: string }`
- **返回**：`{ status, variant: "chat_probe", reply, debug }`
- **调用时机**：回归测试脚本第一步。
- **特点**：不走 mock fallback，直接暴露模型 raw 返回。

### POST /api/llm/chat_prompt_test

- **用途**：对比不同 prompt 变体。
- **请求**：`{ message, variant: "plain" | "doudou_simple" | "doudou_structured" }`
- **返回**：同 probe 格式。
- **调用时机**：Prompt A/B 测试。

## 14.4 评估类

### POST /api/mock_evaluate

- **用途**：Mock 费曼诊断报告。
- **请求**：`{ task_id, messages, completed, use_llm? }`
- **返回**：`{ report: {...}, status: "mock" }`
- **调用时机**：点击"生成小老师报告"，Mock 模式。
- **特点**：规则评分，稳定可预期。

### POST /api/llm_evaluate

- **用途**：DeepSeek 费曼诊断报告。
- **请求**：`{ task_id, messages, completed, model_preference? }`
- **返回**：`{ report: {...}, status: "llm" | "mock_fallback", retry_used?, error?, fallback_reason? }`
- **调用时机**：点击"生成小老师报告"，Smart 模式。
- **当前实现**：实际简化为 mock 报告 + DeepSeek 一句话总结，因为完整 JSON 评估对当前模型不够稳定。

## 14.5 推荐与记录类

### POST /api/next_task

- **用途**：根据诊断报告推荐下一题。
- **请求**：`{ current_task_id, report: { knowledge_point, unclear_points, next_suggestion } }`
- **返回**：`{ recommendation: { task, reason, focus, status: "mock" } }`
- **调用时机**：报告页点击"推荐下一关"。
- **推荐规则**：字符串匹配 unclear_points → 知识点映射 → 题库查询。

### GET /api/unclear_book

- **用途**：获取讲不清本。
- **请求**：无。
- **返回**：`{ items: [{ id, task_id, title, knowledge_point, reason, suggestion }] }`
- **调用时机**：点击"继续练习"。

### POST /api/clear_unclear_book

- **用途**：清空讲不清本。
- **请求**：无。
- **返回**：`{ message: "Mock unclear book cleared.", status: "ok" }`
- **调用时机**：点击"清空练习记录"。

## 14.6 接口对比表

| 接口 | 调用 DeepSeek | Fallback | 核心用途 |
|---|---|---|---|
| /api/health | 否 | - | 健康检查 |
| /api/llm/status | 否 | - | 配置检查 |
| /api/llm/ping | 是 | 否（直接报错） | 真实连通测试 |
| /api/mock_chat | 否 | - | 稳定演示 |
| /api/llm_chat | 是 | **是**（mock） | 智能讲题 |
| /api/mock_evaluate | 否 | - | 稳定诊断 |
| /api/llm_evaluate | 是 | **是**（mock） | 智能诊断 |
| /api/llm/chat_probe | 是 | 否 | 模型探针 |

## 14.7 面试回答要点

**Q：为什么 mock 和 llm 接口分开？**

A："分离 Mock 和 LLM 接口是为了保证稳定性。教育产品不能因为模型故障就中断学习。Mock 接口提供稳定的演示 fallback，LLM 接口在模型可用时提供更自然的交互。这种双轨设计让产品在任何情况下都能跑通闭环。"

**Q：Fallback 机制怎么实现的？**

A："在 `llm_chat_service.py` 中，调用 DeepSeek 被包在 try-catch 里。如果第一次调用失败且是空内容错误，会用更轻的 prompt 重试一次；第二次仍失败就 fallback 到 `_deterministic_reply()`，这是一个基于规则和题目结构的确定性回复生成器。前端收到 `status=mock_fallback` 时，只显示'豆豆打了个小嗝'，技术细节保留在调试面板。"

**Q：怎么保证 API Key 不泄露？**

A："三层防护：1. `.env` 文件被 `.gitignore` 忽略，不提交代码；2. `llm_client.py` 的 `_sanitize_error_message()` 会把 error message 中的 API Key 替换为 `sk-****`；3. `/api/llm/status` 只返回 Key 的前 3 位和后 4 位，中间用 `****` 遮蔽。"


---

# 15 核心技术亮点

## 15.1 AI 教育产品化

不是简单地把 AI 接入教育，而是重新设计了**"学生教 AI"**的反向学习范式。传统 AI 教育产品是"AI 讲、学生听"，小老师 AI 是"学生讲、AI 问"，真正实现了费曼学习法的产品化落地。

## 15.2 费曼学习法闭环

完整实现了费曼四步法：
1. **选择概念**（选题目）
2. **教给小学生**（教豆豆）
3. **发现缺口**（豆豆追问误区）
4. **回顾简化**（纠正后豆豆复述）

并且增加了**变式迁移**和**诊断报告**，形成完整的学习-反馈-改进闭环。

## 15.3 DeepSeek 智能接入

- 使用 OpenAI-compatible SDK 调用 DeepSeek，配置灵活。
- 支持 Pro/Flash 模型切换。
- 实现了完整的 fallback 链路：空内容检测 → 轻量重试 → 规则兜底。
- 追问质量护栏：如果 DeepSeek 漏掉关键追问，自动修补。

## 15.4 历史上下文感知

- 压缩最近 8 轮对话注入 Prompt。
- 单条超过 90 字符自动截断。
- 相似性检测：如果 DeepSeek 回复与上一轮太像，自动重试换说法。
- 让豆豆能基于完整对话生成追问，而非只看最后一句。

## 15.5 动画交互教学

- 步骤化动画讲解（AnimatedLesson）。
- 每步自动语音同步。
- 可控制节奏（上一步/下一步/再听一遍/先不看）。
- 用 emoji + CSS 实现零依赖的视觉呈现。

## 15.6 儿童产品设计

- **视觉**：柔和渐变色、大圆角、浮动动画、星星气泡。
- **文案**：中文主导、短句、鼓励性语言。
- **交互**：每屏只突出一个核心任务，操作路径短。
- **反馈**：即时星星奖励、豆豆表情变化、语音朗读。
- **家长信息后置**：诊断报告和家长小结默认折叠，不打断孩子。

## 15.7 Prompt Engineering

- **角色设定**："你叫豆豆，是小学二年级小朋友"。
- **约束明确**："不能替用户讲题""每次只问一个短问题"。
- **动态注入**：题目、误区、concept_state、历史、追问目标全部实时拼接。
- **风格提示**：提供参考句式，但不限制自由发挥。
- **输出控制**："只输出豆豆下一句话""1 到 2 句"。

## 15.8 多模型切换

前端支持 Pro/Flash 切换，存 localStorage；后端 `resolve_model_name()` 动态解析。为后续接入更多模型（GPT-4o、Claude、国产模型）预留了扩展点。

## 15.9 浏览器语音原型

- TTS：SpeechSynthesis，适配儿童语速和音高。
- STT：SpeechRecognition，识别结果只填入输入框（不自动发送，避免误识别）。
- 不支持时优雅降级，显示友好提示。

## 15.10 可扩展架构

- 后端 services 层按领域拆分，新增学科只需新增数据文件和少量 service 逻辑。
- 前端数据层（`data/`）与视图层分离，新增题库只需改 JSON/JS 数据。
- 游戏系统可扩展为游戏工厂模式。

## 15.11 游戏化学习

- 星星奖励系统：学习赚星，星解锁游戏。
- 小游戏：15 秒短时、正向激励、操作简单。
- 进度可视化："豆豆听懂进度"进度条、完成徽章。

## 15.12 追问策略引擎

四层架构：
1. **规则层**：`classify_user_explanation()` + `_build_concept_state()`
2. **策略层**：`select_question_goal()` 选择 goal_type
3. **生成层**：DeepSeek 把 goal 改写成自然语言
4. **护栏层**：`_repair_reply_for_goal()` 自动修补

这是项目的**核心技术壁垒**之一。

---

# 16 项目难点（20+）

## 难点 1：History 管理

**问题**：多轮对话中，如果不注入历史，DeepSeek 会重复问已经讲过的问题；如果注入全部历史，Prompt 过长导致模型性能下降或空回复。

**解决方案**：
- 只保留最近 8 轮。
- 单条超过 90 字符截断。
- 用"豆豆：... / 用户：..."的压缩格式，而非原始 JSON。
- 历史只作为参考，不直接作为 few-shot（避免模型被历史绑架）。

**为什么这样解决**：在"上下文完整性"和"Prompt 长度"之间找平衡点。8 轮是经验值，能覆盖大部分讲题流程（通常 4-6 轮完成）。

## 难点 2：Prompt 设计

**问题**：教育场景的 Prompt 要求极高：不能给答案、不能太成人化、每次只问一个问题、要自然可爱、要根据孩子水平调整难度。

**解决方案**：
- 把"阶段推进"和"追问内容"分离：后端规则决定 goal，DeepSeek 只负责"说人话"。
- 大量约束条件写入 Prompt，但用自然语言而非 JSON/标签。
- 提供风格示例，但不给固定模板。

**为什么这样解决**：如果让模型自由决定阶段，容易出现"假装听懂"或"跳过关键步骤"的问题。规则层保证 pedagogical correctness，模型层保证 naturalness。

## 难点 3：儿童交互设计

**问题**：儿童注意力短、识字量有限、精细动作不发达、容易挫败。

**解决方案**：
- 每屏只放一个核心任务。
- 大量 emoji 和图形替代文字。
- 语音朗读全覆盖。
- 操作路径短（点击为主，少打字）。
- 正向反馈即时（星星、庆祝动画）。
- 错误不惩罚，只说"再试一次"。

## 难点 4：语音输入的浏览器兼容性

**问题**：SpeechRecognition 不是标准 API，Firefox 不支持，移动端支持参差不齐。

**解决方案**：
- 使用前检测 `window.SpeechRecognition || window.webkitSpeechRecognition`。
- 不支持时显示"当前浏览器暂不支持语音输入，可以先用键盘输入"。
- 识别结果只填入输入框，不自动发送（降低误识别影响）。

**后续方案**：接入后端 ASR（如 Whisper）彻底解决兼容问题。

## 难点 5：动画与语音同步

**问题**：自动朗读和页面切换/步骤切换可能冲突，导致声音重叠或朗读错误内容。

**解决方案**：
- 切换步骤前调用 `stopSpeaking()`。
- 使用 `lastAutoReadRef` 记录最后一次朗读的 key，防止重复。
- key 由 `view:step:text` 组合而成，唯一标识当前内容。

## 难点 6：状态管理复杂

**问题**：App.jsx 有 50+ 个 state，涵盖多个页面、多种模式、多种流程。

**解决方案**：
- 按功能域分组（幼儿园、数学、物理化学、游戏、语音、调试）。
- 使用 `reset*Loop()` 函数统一清理相关状态。
- 用 `useRef` 保存需要在异步回调中读取的最新值。

**后续方案**：引入 Zustand 或 Context 做分层状态管理。

## 难点 7：DeepSeek 空回复

**问题**：DeepSeek 在某些复杂 Prompt 下返回空内容（`finish_reason=length` 但 `content_length=0`）。

**解决方案**：
- 精简 Prompt：从 system + user 双消息改为单条 user 消息。
- 缩短约束条件：去掉冗余的英文和格式化要求。
- 重试机制：第一次空内容时，用更轻的 prompt 重试一次。
- Fallback：第二次仍失败则返回规则草稿。

## 难点 8：追问质量保障

**问题**：DeepSeek 有时会漏掉关键追问（如孩子说了 4+4+4 后，应该追问"为什么不能 3+4"，但模型可能只简单说"我明白了"）。

**解决方案**：
- `_repair_reply_for_goal()` 追问护栏：根据 goal_type 检查回复中是否包含必要元素。
- 如果漏掉，自动追加规则草稿中的关键问句。
- 如果回复过长（>120 字符）或出现成人语气，直接降级到规则草稿。

## 难点 9：相似回复检测

**问题**：DeepSeek 在多轮对话中可能重复同样的追问（如连续两轮都说"没关系，我们慢慢来"）。

**解决方案**：
- `is_too_similar_to_recent_ai()` 比较当前回复与最近一轮 AI 回复。
- 判断标准：完全相同、前 12 字符相同、或包含相同的固定短语。
- 相似时触发重试，Prompt 中提示"请换一种说法"。

## 难点 10：小游戏性能

**问题**：React state 更新频繁（星星位置、分数、时间），如果全部用 state 可能导致性能问题；但用 ref 又无法触发渲染。

**解决方案**：
- 渲染相关状态用 `useState`（`fallingStars`, `gameTimeLeft`, `gameScore`）。
- 逻辑相关值用 `useRef`（`basketXRef`, `gameScoreRef`, `gameRunningRef`）。
- `setTimeout` 回调中读取 ref，保证拿到最新值。
- 使用 `setInterval` 控制生成节奏，而非 requestAnimationFrame（简化实现）。

## 难点 11：低龄费曼闭环设计

**问题**：幼儿园孩子不会打字，无法像小学生那样输入讲解文字。

**解决方案**：
- 前端规则版费曼闭环：点答案 → 选原因 → 豆豆复述 → 换一换 → 领奖。
- 全部用选择题替代开放输入。
- 保留"讲原因"环节（选选项而非打字），仍然践行费曼法的核心——"解释为什么"。

## 难点 12：物理/化学的前端闭环

**问题**：物理和化学题目需要生活场景、实验观察，不适合像数学那样开放讲题。

**解决方案**：
- 设计"选择题 + 一句话解释 + 豆豆追问/复述 + 迁移题"的小闭环。
- 解释环节用关键词匹配（而非 LLM 评估），降低复杂度。
- 生活场景用 emoji 和简短文字描述，不做真实视频/3D。

## 难点 13：Mock 与 DeepSeek 的一致性

**问题**：Mock 模式和 DeepSeek 模式的回复风格、阶段推进逻辑需要尽量一致，否则切换时体验割裂。

**解决方案**：
- Mock 模式也遵循同样的 stage 定义（explain → follow_up → restate → complete）。
- Mock 回复从题目的 `misconceptions` 和 `key_concepts` 动态生成，而非完全固定。
- 前端不关心是 mock 还是 llm，只根据 `status` 做轻微提示（如 fallback 时显示"豆豆打了个小嗝"）。

## 难点 14：评估报告的可信度

**问题**：Mock 评估是规则版，分数与真实理解力可能不符；DeepSeek 评估又不够稳定。

**解决方案**：
- Mock 报告基于 `student_message_count` + `completed` + 题目固定偏移计算，至少保证"完成度高则分数高"的单调性。
- 五维评分从基础分数加减，有合理范围（35-95）。
- 家长小结明确标注"当前 mock 诊断仅用于本地演示"。

## 难点 15：数据持久化缺失

**问题**：讲不清本、星星数、学习记录都存内存/localStorage，刷新页面丢失。

**解决方案**：
- 当前阶段接受这个限制（本地原型）。
- 学习记录用 React state 管理，UI 明确提示"刷新页面后会清空"。
- 后续规划接入数据库/localStorage 持久化。

## 难点 16：CORS 配置

**问题**：前端 `localhost:5173` 调用后端 `localhost:8000`，跨域问题。

**解决方案**：
- FastAPI 中配置 `CORSMiddleware`，明确允许 `http://localhost:5173` 和 `http://127.0.0.1:5173`。
- 生产环境需要替换为真实域名。

## 难点 17：回归测试覆盖

**问题**：LLM 输出非确定性，传统单元测试难以覆盖。

**解决方案**：
- 设计 `llm_cases.json`，包含 15+ 个测试 case，覆盖各种质量等级和阶段。
- 测试脚本 `run_llm_regression.py` 检查：status、next_stage、quality、goal_type、reply 完整性、是否包含禁用词。
- 通过标准：llm_success >= 80%，empty_reply = 0。

## 难点 18：多学科数据结构设计

**问题**：数学、物理、化学的题型和交互方式不同，需要统一又灵活的数据结构。

**解决方案**：
- 数学用后端 JSON（questions.json），支持开放讲题。
- 物理/化学用前端 JS 对象（advancedScienceActivities.js），支持选择题+解释+迁移。
- 幼儿园用前端 JS 对象（kindergartenActivities.js），支持选择题费曼闭环。
- 三者通过统一的 `view` state 切换，但数据结构和交互逻辑各自独立。

## 难点 19：代码量膨胀与维护

**问题**：App.jsx 2416 行，llm_chat_service.py 1586 行，随着功能增加越来越难以维护。

**解决方案**：
- 当前阶段接受大文件（快速原型优先）。
- 子组件（DoudouMascot、AnimatedLesson）已提取为内部函数。
- 后端 services 已按领域拆分。
- 后续规划提取 Custom Hooks 和独立组件文件。

## 难点 20：安全与隐私

**问题**：儿童产品涉及隐私，API Key 不能泄露，孩子的语音/对话数据需要保护。

**解决方案**：
- API Key 只存后端 `.env`，不提交 Git，错误日志自动脱敏。
- 当前无登录系统，不收集个人信息。
- 语音数据只在浏览器本地处理，不上传服务器。
- 后续需补充隐私政策和数据保护措施。

---

# 17 可优化方向（30+）

## 17.1 数据库与持久化

1. **接入 SQLite/PostgreSQL**：存储用户学习记录、讲不清本、历史报告。
2. **浏览器 localStorage 持久化**：作为无登录版本的过渡方案。
3. **用户画像表**：记录每个知识点的掌握度变化曲线。
4. **会话管理**：支持断点续学，中途退出后可恢复进度。

## 17.2 登录与账号

5. **家长账号体系**：微信扫码登录，绑定孩子学习记录。
6. **多孩子支持**：一个家长账号下多个孩子档案。
7. **教师端**：班级管理、批量查看学生讲不清本、布置讲题作业。

## 17.3 云部署

8. **阿里云 ECS 部署**：Nginx + Uvicorn + systemd。
9. **Docker 容器化**：前后端分别打包，便于 CI/CD。
10. **CDN 加速**：前端静态资源托管到 OSS + CDN。
11. **HTTPS 证书**：Let's Encrypt 自动续期。

## 17.4 语音升级

12. **后端 ASR 接入**：阿里云语音识别、OpenAI Whisper、讯飞。
13. **后端 TTS 接入**：阿里云语音合成、Azure TTS、情感语音。
14. **VAD 语音活动检测**：自动识别说话开始/结束，无需手动按钮。
15. **连续对话模式**：一轮讲题全程语音交互，无需打字。
16. **语音情感识别**：识别孩子语气中的困惑、自信、挫败，调整豆豆回应策略。

## 17.5 AI 视频与数字人

17. **AI 生成动画视频**：用 Pika/Runway 生成知识点讲解短视频。
18. **2D 数字人**：Live2D 或 Spine 骨骼动画，让豆豆有更丰富表情和动作。
19. **3D 虚拟角色**：Unity/WebGL 实现可交互的 3D 豆豆。
20. **AI 口型同步**：TTS 音频驱动数字人口型。

## 17.6 Agent 与多模态

21. **ReAct Agent**：让 DeepSeek 不仅能对话，还能调用工具（如计算器、画图工具）。
22. **图片上传识别**：孩子拍照上传作业，AI 识别题目并生成讲题任务。
23. **手写识别**：识别孩子手写的算式和答案。
24. **多模态理解**：DeepSeek 多模态版理解图片中的数学情境。

## 17.7 知识图谱与 RAG

25. **K12 数学知识图谱**：构建知识点之间的先修后继关系。
26. **RAG 检索增强**：接入教材、教辅、讲义，让豆豆的追问和解释更贴近课标。
27. **错题归因**：基于知识图谱定位薄弱知识点的根源（如乘法问题可能根源于加法不熟练）。

## 17.8 学习画像与个性化

28. **学习画像引擎**：记录每个孩子在每个知识点的讲解轮次、费曼分数变化、常用表达方式。
29. **自适应难度**：根据历史表现动态调整题目难度和追问深度。
30. **个性化推荐**：从规则推荐升级为协同过滤 + 知识图谱推荐。
31. **学习路径规划**：A* 算法在知识图谱上规划最优学习路径。

## 17.9 成长曲线与家长后台

32. **费曼指数成长曲线**：可视化孩子一段时间内的讲解能力变化。
33. **知识点热力图**：用颜色展示各个知识点的掌握程度。
34. **家长周报/月报**：自动生成学习总结推送到微信。
35. **家长后台 Web/小程序**：查看详细数据、设置学习目标、管理游戏时间。

## 17.10 商业化

36. **订阅制会员**：基础功能免费，高级功能（更多题库、详细报告、家长后台）付费。
37. **B 端学校合作**：教师端 + 班级管理 + 学情分析，按学校收费。
38. **内容创作生态**：开放题库编辑工具，让老师和家长创建自定义题目。
39. **IP 衍生品**：豆豆周边（绘本、文具、动画短片）。

## 17.11 工程优化

40. **前端组件化拆分**：提取 pages/、components/、hooks/、contexts/ 目录。
41. **状态管理升级**：引入 Zustand 或 Redux Toolkit。
42. **TypeScript 迁移**：提升代码可维护性和类型安全。
43. **前端测试**：Jest + React Testing Library 单元测试，Playwright E2E 测试。
44. **后端测试**：pytest 单元测试，覆盖率目标 80%+。
45. **性能优化**：React.memo、useMemo、懒加载、虚拟列表（题库量大时）。

---

# 18 面试官最可能深挖的问题（100 道）

## 项目介绍（1-8）

### Q1：请用 3 分钟介绍这个项目。

**标准答案**：小老师 AI 是一个基于费曼学习法的儿童教育产品。核心创新是让孩子通过"教会 AI 小同学豆豆"来检验自己是否真正理解。产品包含幼儿园启蒙（汉字/英文/加减法）、小学数学（DeepSeek 智能讲题）、物理化学（前端规则版费曼闭环）三个模块。技术栈是 React + Vite 前端，FastAPI + DeepSeek 后端。最大亮点是追问策略引擎：后端规则层判断孩子讲清了什么，策略层选择下一步 goal，DeepSeek 只负责改写成自然语言，最后还有追问护栏自动修补。

**追问**：为什么不做 AI 答疑而做孩子教 AI？
**追问答案**：传统 AI 答疑解决的是"快"，但教育要解决的是"懂"。费曼学习法的核心是"以教促学"，教别人时暴露的理解漏洞是被动听课无法发现的。而且让孩子当"小老师"，角色反转能极大提升学习动机。

### Q2：这个项目的核心创新点是什么？

**标准答案**：三个创新：1. 从 AI Tutor 到 AI Learner 的角色反转；2. 从错题本到讲不清本的学习记录升级；3. 四层追问策略引擎（规则层→策略层→生成层→护栏层），让 DeepSeek 只负责"说人话"，不负责决定教学逻辑，保证 pedagogical correctness。

### Q3：目标用户是谁？为什么选择这个群体？

**标准答案**：4-8 岁儿童（幼儿园中班到小学二年级）。选择原因是：1. 这个年龄段开始形成表达能力，适合"讲题"；2. 乘法意义、简单物理化学等知识适合用费曼法；3. 儿童对卡通角色和游戏化机制响应好；4. 家长对"是否真懂"的关注度高，付费意愿强。

### Q4：如果让你继续做这个产品 3 个月，优先级最高的 3 件事是什么？

**标准答案**：1. 接入数据库实现学习记录持久化和用户画像；2. 把追问策略引擎从规则版升级为 LLM + RAG 混合版，让追问更自然、覆盖更多知识点；3. 接入后端 ASR/TTS，实现完整语音交互，降低低龄儿童使用门槛。

## React（9-20）

### Q9：App.jsx 有 2400+ 行，为什么不拆分？

**标准答案**：快速原型阶段，所有状态都在顶层，拆分成多个文件会增加 props drilling 或需要引入状态管理库。当前用 view state 做页面切换，子组件以内联函数形式存在（DoudouMascot、AnimatedLesson）。如果继续扩展，我会：1. 提取 Custom Hook（useSpeech、useStarGame）；2. 按页面拆分 `src/pages/`；3. 引入 Zustand 管理跨页面状态。

### Q10：为什么不用 React Router？

**标准答案**：当前页面数量少（<10），且大量状态需要在页面间共享（如 stars、learningRecord）。条件渲染让页面切换无刷新、状态不丢失。如果扩展到 20+ 页面，会引入 React Router + Context/Zustand。

### Q11：useRef 在项目中怎么用的？为什么需要它？

**标准答案**：三个场景：1. `lastAutoReadRef` 防止自动朗读重复触发；2. `speechRecognitionRef` 保存实例用于 abort/stop；3. 小游戏中的 `basketXRef`、`gameRunningRef`、`gameScoreRef`。第三个最关键：因为 setInterval/setTimeout 的回调会形成闭包，如果直接读取 state 会得到过时值。Ref 保证异步回调中始终拿到最新值。

### Q12：自动朗读的 useEffect 依赖数组为什么那么长？

**标准答案**：因为朗读内容取决于多个变量：`view`（当前页面）、`kindergartenStep`（幼儿园步骤）、`scienceStage`（科学阶段）、`latestAiMessage`（最新 AI 消息）。任何一个变化都可能触发新的朗读内容。用 `lastAutoReadRef` 做去重，避免同一内容反复朗读。

### Q13：为什么选择纯 CSS 而不是 Tailwind 或组件库？

**标准答案**：儿童产品需要独特的视觉风格（柔和渐变、大圆角、浮动动画、emoji 气泡），标准组件库无法满足。纯 CSS 变量 + 自定义 keyframes 能实现完全可控的视觉呈现，且不增加打包体积。

### Q14：小游戏的性能是怎么保证的？

**标准答案**：渲染相关状态（fallingStars、gameScore、gameTimeLeft）用 useState，逻辑相关值（basketX、gameRunning）用 useRef。setTimeout 回调中读 ref 保证最新值。星星列表用 filter 及时清理已消失的星星，避免内存泄漏。用 setInterval 而非 requestAnimationFrame，因为 15 秒小游戏对帧率要求不高，setInterval 实现更简单。

### Q15：如果要在幼儿园模块接入真实的 LLM 讲题，前端需要改什么？

**标准答案**：当前幼儿园是前端本地规则版（选择题费曼闭环）。接入 LLM 需要：1. 在 `kindergartenStep === 'explain'` 时增加开放输入框（或语音输入）；2. 新增 API 调用（类似 `llmChat` 但适配幼儿园语境）；3. 后端新增幼儿园专用的 `classify` 和 `goal_select` 逻辑（因为幼儿园的知识点是识字/单词/加减法，不是乘法意义）；4. 保留当前选择题作为 fallback。

### Q16：语音输入结果为什么不自动发送？

**标准答案**：三个原因：1. 浏览器语音识别有误差，给孩子检查和修改的机会；2. 教育场景下"准确性"比"速度"更重要；3. 自动发送可能把识别错误的尴尬内容直接发给 AI，影响孩子体验。

## FastAPI（21-30）

### Q21：为什么选择 FastAPI 而不是 Flask/Django？

**标准答案**：1. 自动 API 文档（/docs）方便前后端调试；2. Pydantic 做参数校验和类型提示；3. 异步原生支持（虽然当前用同步调用模型，但未来扩展方便）；4. 性能更好，适合 AI 接口这种 I/O 密集型场景；5. 对于原型项目，FastAPI 的声明式路由比 Flask 更简洁。

### Q22：main.py 只有 315 行，怎么做到的？

**标准答案**：遵循分层架构：main.py 只做路由注册和参数校验，所有业务逻辑下沉到 services/ 层。这样 main.py 保持简洁，新增接口只需在 main.py 加几行路由，在 services/ 加业务函数。

### Q23：CORS 怎么配置的？生产环境要注意什么？

**标准答案**：当前开发环境用 `CORSMiddleware` 允许 `localhost:5173` 和 `127.0.0.1:5173`。生产环境需要：1. 替换为真实前端域名；2. 不允许 `*` 通配（尤其带 cookie 时）；3. 限制 allow_methods 为实际需要的方法。

### Q24：后端怎么保证 API Key 不泄露？

**标准答案**：三层防护：1. `.env` 加入 `.gitignore`，不提交代码；2. `llm_client.py` 的 `_sanitize_error_message()` 把 error 中的 Key 替换为 `sk-****`；3. `/api/llm/status` 只返回 Key preview（前 3 后 4）。

## DeepSeek（31-42）

### Q31：为什么选择 DeepSeek？

**标准答案**：1. 中文能力优秀，适合教育场景；2. 支持 OpenAI-compatible API，接入成本低；3. 有 Pro/Flash 两种模型可选，成本和质量的平衡；4. 支持 `reasoning_effort` 和 `thinking` 参数，适合需要推理的教育场景。

### Q32：DeepSeek 空回复是怎么排查的？

**标准答案**：通过四个探针接口定位：1. `/api/llm/status` 确认配置正常；2. `/api/llm/ping` 确认模型可连通；3. `/api/llm/chat_probe` 用最简 prompt 测试是否能返回内容；4. `/api/llm/chat_prompt_test` 对比不同 prompt 变体。最终发现复杂 system prompt + 英文 prompt + 较低 max_tokens 容易触发 `finish_reason=length` 但 `content=empty`。修复策略是把 prompt 收窄为中文短句，阶段判断由后端规则控制。

### Q33：temperature 为什么固定 1.0？

**标准答案**：教育场景需要一定多样性，避免 DeepSeek 总是用同一种句式（如总是"没关系，我们慢慢来"），否则孩子会觉得机械。但 1.0 又不会太高，避免产生不符合儿童认知的表达。

### Q34：如果 DeepSeek 调用超时怎么办？

**标准答案**：`llm_client.py` 中用 `ThreadPoolExecutor` + `future.result(timeout=105)` 做超时控制。超时后取消 future 并返回错误。上层 `llm_chat_service.py` 捕获异常后 fallback 到规则草稿。

## Prompt（43-52）

### Q43：Prompt 是怎么设计的？核心原则是什么？

**标准答案**：核心原则是"给框架，不给台词"。Prompt 包含：角色设定（豆豆是二年级学生）、约束条件（不能给答案、每次只问一个问题、1-2 句）、费曼目标、题目信息、concept_state、历史对话、追问目标、风格示例。但风格示例只是参考句式，不限制模型自由发挥。

### Q44：为什么用单条 user message 而不是 system + user？

**标准答案**：测试发现 DeepSeek 对复杂 system prompt 可能出现空回复。把全部信息放在单条 user message 中，模型输出更稳定。而且教育场景的 prompt 需要大量动态拼接，单条 message 更容易管理。

### Q45：Prompt 中的"历史对话"是怎么压缩的？

**标准答案**：`build_compact_dialogue_context()` 函数做三件事：1. 只保留最近 8 轮；2. 单条超过 90 字符截断；3. 角色名转为"豆豆"和"用户"（更自然）。这样既能给模型上下文，又不会让 prompt 过长。

## History（53-58）

### Q53：为什么要注入历史？不注入会怎样？

**标准答案**：不注入时，DeepSeek 每轮只看用户最新输入，会重复问已经讲过的问题（如孩子已经说了 4+4+4，还问"能写成重复加法吗"）。注入历史后，模型知道"前面已经讲过什么"，追问更连贯。

### Q54：历史注入的最大挑战是什么？

**标准答案**：Prompt 长度限制。如果历史太长，会挤占其他信息的空间，甚至超过模型上下文上限。我们的解决方案是：8 轮限制 + 90 字符截断 + 自然语言压缩格式。

## Feynman（59-68）

### Q59：什么是费曼学习法？你们怎么产品化的？

**标准答案**：费曼学习法四步：选概念→教给小学生→发现缺口→回顾简化。我们的产品化：1. "选概念"→选题目；2. "教给小学生"→教给豆豆（二年级水平）；3. "发现缺口"→豆豆暴露典型误区并追问；4. "回顾简化"→孩子纠正后豆豆复述确认。额外增加了变式迁移和诊断报告，形成完整闭环。

### Q60：追问策略引擎是怎么工作的？

**标准答案**：四层架构：1. 规则层通过正则和关键词判断孩子讲清了哪些概念（concept_state）和讲解质量（quality）；2. 策略层根据 concept_state 和 quality 选择下一步追问目标（goal_type）；3. 生成层让 DeepSeek 把 goal 改写成自然、可爱的豆豆语言；4. 护栏层检查 DeepSeek 输出，漏掉关键追问时自动修补。

### Q61：为什么不让 DeepSeek 自己决定阶段推进？

**标准答案**：教育场景对"阶段正确性"要求极高。如果让模型自由推进，可能出现"假装听懂"（孩子只说了答案就进入复述）或"跳过关键步骤"（没讲清重复加法就直接问变式）。规则层保证 pedagogical correctness，模型层保证 naturalness，两者分离是工程上最稳健的做法。

### Q62：concept_state 的 6 个字段是怎么设计的？

**标准答案**：基于小学二年级乘法教学的认知路径：1. 先说出答案；2. 找到有几组（groups）；3. 找到每组几个（each_group）；4. 说出重复加法（repeated_addition）；5. 解释乘法意义（multiplication_meaning）；6. 区分变式（variant_transfer）。这是从具体到抽象、从单一到迁移的认知阶梯。

## Web Speech API（69-74）

### Q69：浏览器语音支持情况怎么样？

**标准答案**：SpeechSynthesis（TTS）支持较好，主流浏览器都支持。SpeechRecognition（STT）支持参差不齐：Chrome/Edge 完整支持（基于 Google 云），Safari 支持 webkit 前缀，Firefox 不支持。这是草案 API，不是正式标准。

### Q70：如果浏览器不支持语音，怎么保证体验？

**标准答案**：检测前显示/隐藏语音按钮；不支持时显示"当前浏览器暂不支持语音输入，可以先用键盘输入"；TTS 不支持时显示"可以让家长帮忙读一读"。核心学习流程完全不依赖语音。

## 动画（75-80）

### Q75：动画是用什么实现的？

**标准答案**：纯 CSS keyframes 动画，没有使用 GSAP 或 Framer Motion。因为项目刻意控制依赖量，且动画需求不复杂（浮动、脉冲、弹出、抖动）。CSS 变量管理配色和圆角，保证视觉一致性。

### Q76：小游戏的下落动画是怎么实现的？

**标准答案**：CSS `@keyframes fall` 控制从顶部到底部的位移，`animation-duration: 2.7s`。同时用 `setTimeout(..., 2700)` 在落到底部时做碰撞检测。这种"视觉动画 + JS 定时检测"的分离方式，比用 requestAnimationFrame 更简单可靠。

## 游戏（81-86）

### Q81：小游戏为什么设计为 15 秒？

**标准答案**：符合幼儿注意力特点（持续注意力通常 5-15 分钟，但小游戏应该更短）。15 秒刚好能接到 5-10 颗星星，有成就感又不疲劳。

### Q82：炸弹机制是怎么设计的？为什么有炸弹？

**标准答案**：22% 概率生成炸弹。适度风险增加游戏刺激感，但接到炸弹只是游戏结束，没有严厉惩罚（不会扣星星）。这符合儿童游戏的"正向激励为主"原则。

## 状态管理（87-92）

### Q87：当前状态管理的最大问题是什么？

**标准答案**：所有状态集中在 App.jsx，50+ 个 useState 导致：1. 文件过长；2. 相关状态散落在各处，难以追踪；3. 没有类型安全（JS 项目）。

### Q88：如果重构，你会怎么改？

**标准答案**：1. 按领域提取 Zustand store（authStore、gameStore、chatStore、kindergartenStore）；2. 按页面拆分组件到 `src/pages/`；3. 提取 Custom Hook：`useSpeech()`、`useStarGame()`、`useFeynmanChat()`；4. 迁移到 TypeScript。

## API（93-96）

### Q93：为什么 mock 和 llm 接口分开设计？

**标准答案**：分离保证稳定性。教育产品不能因为模型故障就中断学习。Mock 接口提供稳定的演示 fallback，LLM 接口在模型可用时提供更自然的交互。前端根据 status 做轻微提示，但不影响主流程。

### Q94：Fallback 时用户知道吗？

**标准答案**：儿童主界面只显示"豆豆打了个小嗝"的友好提示，技术细节（fallback_reason、error）完全保留在折叠的调试面板中。这是儿童产品设计的核心原则：技术故障不要吓倒孩子。

## 架构设计（97-100）

### Q97：如果日活从 100 涨到 100 万，架构要怎么改？

**标准答案**：1. 前端：CDN + SSR/SSG 预渲染首页；2. 后端：Uvicorn 多 worker + Gunicorn + Nginx 负载均衡；3. 数据库：PostgreSQL 主从 + Redis 缓存热点题目；4. LLM：接入多个模型供应商做负载均衡和故障转移；5. 异步化：讲题请求入消息队列（RabbitMQ/Celery），避免阻塞；6. 监控：Prometheus + Grafana 监控 QPS、延迟、fallback 率。

### Q98：这个项目最大的技术债务是什么？

**标准答案**：1. App.jsx 过大，需要组件化拆分；2. 讲不清本和学习记录存内存，需要持久化；3. llm_chat_service.py 的 Prompt 是内联字符串，后续需要用模板引擎管理；4. 缺少单元测试和 E2E 测试。

### Q99：为什么不做数据库？

**标准答案**：当前阶段是本地原型验证，优先级是跑通产品闭环和验证儿童体验。README 明确把数据库、登录、部署列为"尚未实现"和"下一阶段"。这是一种**精益开发**策略：先验证核心价值，再补基础设施。

### Q100：这个项目的护城河是什么？

**标准答案**：不是技术，而是** pedagogical design**（教学设计）。追问策略引擎中的 concept_state 定义、goal_type 映射、质量分类规则，是基于教育心理学和小学数学教学论的深度设计。模型可以换（DeepSeek/GPT/Claude），但"什么时机问什么问题"的教学逻辑是核心竞争力。未来护城河还包括：积累的学生讲题数据、个性化的知识图谱、家长信任的品牌。

---

# 19 项目三分钟介绍（面试版）

> 适用于校招/社招 AI 全栈岗位面试开场。

"面试官您好，我来介绍一下小老师 AI 这个项目。

**一句话定位**：这是一个基于费曼学习法的儿童教育产品，核心创新是让孩子通过'教会 AI 小同学'来检验自己是否真正理解，而不是让 AI 直接讲答案。

**解决的问题**：传统学习孩子能靠记忆得到正确答案，但不一定真懂。我们的产品是'AI Learner'——AI 被设计成需要被教会的小学生，孩子在教的过程中暴露理解漏洞。

**技术栈**：前端 React 19 + Vite，后端 FastAPI + DeepSeek，纯 CSS 实现儿童视觉风格。

**核心亮点**：我设计了一个**四层追问策略引擎**——规则层判断孩子讲清什么，策略层选择下一步追问目标，DeepSeek 只负责改写成自然语言，最后还有追问护栏自动修补漏掉的追问。这样即使模型能力有限，也能保证教学逻辑正确。

**成果**：完整实现了幼儿园启蒙、小学数学 DeepSeek 智能讲题、物理化学规则版费曼闭环三个模块，支持语音输入、动画讲解、星星奖励和小游戏。

**最大挑战**：DeepSeek 空回复的排查和修复。我们通过精简 Prompt、重试机制、规则兜底三层方案解决了这个问题，并建立了回归测试脚本保证稳定性。

谢谢！"

---

# 20 项目十分钟深度介绍（面试版）

> 适用于技术主管/架构师岗位，或面试官要求"详细讲讲"。

## 背景（1 分钟）

"这个项目来自一个 AI 教育赛题，要求把费曼学习法产品化。我们选择小学低年级数学作为首版场景，因为乘法意义（'几组几个'）是非常适合用'讲给别人听'来检验理解的知识点。产品核心不是'快'，而是'懂'。"

## 架构（2 分钟）

"整体是前后端分离架构。前端 React + Vite，刻意没有引入 UI 组件库，因为儿童产品需要独特的视觉风格——柔和渐变、大圆角、emoji 气泡、浮动动画，这些用纯 CSS 变量和 keyframes 实现。后端 FastAPI，main.py 只做路由，业务逻辑全部分层到 services/ 目录。模型调用统一走 llm_client.py，支持配置读取、超时控制、错误脱敏、模型切换。"

## 技术（3 分钟）

"最复杂的是后端追问策略引擎，文件 1586 行。我把孩子输入的讲解先做质量分类——空输入、跑题、只说答案、概念混乱、部分讲解、完整讲解，共 7 种。同时通过正则匹配构建 concept_state，判断孩子是否讲清了'有几组''每组几个''重复加法''乘法意义''变式区别'这 6 个概念点。

然后 select_question_goal 函数根据 concept_state 和 quality 选择下一步追问目标，比如'孩子说 4+4+4 了，接下来应该问为什么不能 3+4'，而不是继续问重复加法。这个决策由规则层控制，DeepSeek 只负责把目标改写成自然、可爱的豆豆语言。

最后还有追问护栏：如果 DeepSeek 漏掉了关键追问，比如 goal 是 misconception_check 但回复里没有问'为什么不能 3+4'，系统会自动追加。如果回复过长或出现成人语气，直接降级到规则草稿。"

## 创新（2 分钟）

"产品创新是'孩子教 AI'的反向学习范式。技术创新是'规则层控制教学逻辑，模型层控制语言表达'的分离架构。这种分离让产品不依赖单一模型，DeepSeek 不可用时 Mock 规则能无缝兜底，儿童主界面只显示'豆豆打了个小嗝'，不打断学习流程。"

## 难点（1.5 分钟）

"最大的难点是 DeepSeek 空回复。我们通过 status/ping/probe/prompt_test 四个探针接口定位问题，发现复杂 system prompt 和低 max_tokens 容易触发空内容。修复策略是把 prompt 收窄为中文短句，阶段判断完全由后端规则控制。另一个难点是历史上下文管理——注入太少会重复追问，注入太多会挤占 prompt 空间。我们用 8 轮限制 + 90 字符截断 + 自然语言压缩找到了平衡。"

## 优化与未来（0.5 分钟）

"后续规划：接入数据库存储学习记录，实现长期学习画像；接入后端 ASR/TTS 实现完整语音交互；扩展题库到更多年级学科；把追问策略从规则版升级为 LLM+RAG 混合版。"

---

# 21 一句话总结每个模块

## 前端核心文件

| 文件/模块 | 一句话总结 |
|---|---|
| **App.jsx** | 整个应用的状态调度中心和页面路由器，2416 行撑起全部儿童学习体验。 |
| **api/client.js** | 前后端通信的唯一出口，14 个接口的 fetch 封装。 |
| **data/kindergartenActivities.js** | 幼儿园启蒙的本地题库工厂，4 年龄段 × 3 模式 × 5 题的费曼闭环数据。 |
| **data/advancedScienceActivities.js** | 进阶 STEM 的本地题库工厂，3 年级 × 3 学科的生活场景费曼数据。 |
| **utils/speech.js** | 浏览器语音 API 的温和封装，TTS 适配儿童语速和音高。 |
| **App.css** | 3800+ 行纯 CSS 打造儿童视觉世界：渐变、圆角、浮动、爆炸、抖动。 |
| **main.jsx** | React 应用挂载点，StrictMode 下渲染 App。 |
| **vite.config.js** | 极简 Vite 配置，仅引入 React 插件。 |

## 后端核心文件

| 文件/模块 | 一句话总结 |
|---|---|
| **main.py** | FastAPI 路由层，315 行注册 14+ 接口，零业务逻辑。 |
| **llm_client.py** | DeepSeek 调用基础设施，封装配置读取、超时控制、错误脱敏、模型切换。 |
| **services/llm_chat_service.py** | 项目最复杂模块（1586 行），四层追问策略引擎的核心实现。 |
| **services/mock_chat_service.py** | 稳定演示模式的讲题对话，DeepSeek 故障时的无缝兜底。 |
| **services/evaluation_service.py** | Mock 费曼诊断报告生成器，基于规则的五维评分。 |
| **services/llm_evaluation_service.py** | DeepSeek 诊断接口，当前简化为 mock + 一句话总结。 |
| **services/task_service.py** | 题目数据管理层，JSON 加载 + LRU 缓存 + 任务卡片组装。 |
| **services/recommendation_service.py** | 规则版下一题推荐器，基于 unclear_points 字符串匹配。 |
| **services/unclear_book_service.py** | 讲不清本内存存储，自动去重，服务重启清空。 |
| **data/questions.json** | 8 道小学二年级数学结构化题库，每道题绑定典型误区和关键概念。 |
| **tests/run_llm_regression.py** | DeepSeek 稳定性回归测试脚本，15+ case 覆盖质量分类和阶段推进。 |
| **tests/llm_cases.json** | 回归测试用例集，定义预期状态、goal_type、禁用词等断言。 |

## 核心组件（App.jsx 内联）

| 组件 | 一句话总结 |
|---|---|
| **DoudouMascot** | 用 emoji + CSS 绘制的 8 状态卡通形象，是儿童情感交互的核心触点。 |
| **AnimatedLesson** | 步骤化动画讲解面板，支持语音同步、进度点、自由进退。 |
| **NextStepHint** | 带箭头的下一步提示气泡，降低儿童在流程中的迷失感。 |
| **ReadButton** | 随处可见的 🔊 按钮，让不识字的孩子也能"听"懂内容。 |

## 核心流程

| 流程/机制 | 一句话总结 |
|---|---|
| **费曼学习闭环** | 看动画→讲题→豆豆追问→补充讲解→豆豆复述→变式迁移→诊断报告→奖励。 |
| **追问策略引擎** | 规则层判概念→策略层选目标→DeepSeek 说人话→护栏层补漏洞。 |
| **历史感知机制** | 压缩最近 8 轮对话注入 Prompt，让豆豆记得前面说过什么。 |
| **Fallback 机制** | DeepSeek 故障时自动降级到 Mock/规则，儿童侧只显示"豆豆打了个小嗝"。 |
| **游戏化激励** | 学习赚星→星解锁游戏→游戏正向反馈→驱动继续学习。 |

---

# 附录 A：文件清单与读取确认

本文档基于对以下文件的完整只读分析生成：

**根目录与文档**：
- `README.md`（1770 行）
- `PRODUCT PLAN.md`（1003 行）

**前端全部源码**：
- `frontend/src/App.jsx`（2416 行）
- `frontend/src/main.jsx`
- `frontend/src/index.css`
- `frontend/src/App.css`（3807 行）
- `frontend/src/api/client.js`
- `frontend/src/utils/speech.js`
- `frontend/src/data/kindergartenActivities.js`（815 行）
- `frontend/src/data/advancedScienceActivities.js`（519 行）
- `frontend/vite.config.js`
- `frontend/package.json`

**后端全部源码**：
- `backend/main.py`（315 行）
- `backend/llm_client.py`（295 行）
- `backend/services/llm_chat_service.py`（1586 行）
- `backend/services/mock_chat_service.py`
- `backend/services/evaluation_service.py`
- `backend/services/llm_evaluation_service.py`
- `backend/services/task_service.py`
- `backend/services/recommendation_service.py`
- `backend/services/unclear_book_service.py`
- `backend/data/questions.json`（266 行）
- `backend/tests/run_llm_regression.py`（458 行）
- `backend/tests/llm_cases.json`（407 行）
- `backend/requirements.txt`

**总代码阅读量**：约 12,000+ 行。

---

# 附录 B：项目启动命令速查

```bash
# 后端
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 前端
cd frontend
npm install
npm run dev

# 浏览器访问
http://localhost:5173
```

---

> **文档结束**。本文档严格基于项目源码的只读分析生成，未修改任何代码或文件。如有遗漏或需补充，请根据实际代码更新。
