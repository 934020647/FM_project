import { useEffect, useMemo, useRef, useState } from 'react'
import {
  API_BASE_URL,
  checkHealth,
  clearUnclearBook,
  getLlmStatus,
  getModes,
  getNextTask,
  getTasks,
  getUnclearBook,
  llmChat,
  llmEvaluate,
  pingLlm,
  startTask,
} from './api/client'
import {
  kindergartenActivities,
  kindergartenLevelInfo,
  kindergartenModeInfo,
} from './data/kindergartenActivities'
import {
  advancedStemActivities,
  advancedStemLevelInfo,
  advancedSubjectInfo,
} from './data/advancedScienceActivities'
import {
  isSpeechSynthesisSupported,
  speakText,
  stopSpeaking,
} from './utils/speech'
import './App.css'

const STAR_GAME_DURATION = 15
const RECORD_UNLOCK_COUNT = 100
const MATH_MODE = 'math_grade_2'
const MATH_LEVEL_ONE_ANIMATION = [
  { visual: '📦📦📦', text: '这里有 3 盒彩笔。', highlight: '3 盒', action: 'show' },
  { visual: '🖍️🖍️🖍️🖍️', text: '每盒里面有 4 支。', highlight: '每盒 4 支', action: 'count' },
  { visual: '4 + 4 + 4', text: '所以要把 4 加 3 次。', highlight: '4+4+4', action: 'count' },
  { visual: '不是 3 + 4', text: '3 表示盒数，4 表示每盒数量，不能直接相加。', highlight: '不是 3+4', action: 'compare' },
]

const mascotFaces = {
  idle: '😊',
  thinking: '🤔',
  happy: '😄',
  confused: '😕',
  speaking: '😮',
  celebrating: '🤩',
  oops: '😵',
  curious: '🧒',
}

function DoudouMascot({
  mood = 'idle',
  speech = '',
  size = 'medium',
  showSpeech = true,
  onSpeak,
}) {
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

function AnimatedLesson({
  lessonSteps = [],
  title = '豆豆老师动画讲解',
  stepIndex = 0,
  onStepChange,
  onClose,
  autoReadEnabled,
  onSpeak,
}) {
  if (!lessonSteps.length) return null
  const step = lessonSteps[stepIndex] || lessonSteps[0]
  const isLast = stepIndex >= lessonSteps.length - 1
  const goToStep = (next) => {
    const bounded = Math.max(0, Math.min(next, lessonSteps.length - 1))
    stopSpeaking()
    onStepChange(bounded)
    if (autoReadEnabled) {
      window.setTimeout(() => onSpeak?.(lessonSteps[bounded]?.text, { silentUnsupported: true }), 60)
    }
  }
  const closeLesson = () => {
    stopSpeaking()
    onClose()
  }

  return (
    <div className="animated-lesson-panel" aria-label={title}>
      <div className="animated-lesson-header">
        <div>
          <p className="stage">动画讲解</p>
          <h3>{title}</h3>
        </div>
        <button type="button" className="secondary-button" onClick={onClose}>先不看</button>
      </div>
      <div className={`animated-lesson-stage action-${step.action || 'show'}`}>
        <DoudouMascot mood={isLast ? 'celebrating' : 'speaking'} speech={step.text} size="small" onSpeak={() => onSpeak?.(step.text)} />
        <div className="animated-visual-wrap">
          <div className="animated-main-visual">{step.visual}</div>
          {step.highlight && <div className="animated-highlight">{step.highlight}</div>}
        </div>
      </div>
      <p className="animated-lesson-text">{step.text}</p>
      <div className="lesson-progress-dots">
        {lessonSteps.map((item, index) => (
          <button
            type="button"
            aria-label={`第 ${index + 1} 步`}
            className={index === stepIndex ? 'active-dot' : ''}
            onClick={() => goToStep(index)}
            key={`${item.text}-${index}`}
          />
        ))}
      </div>
      <div className="chat-actions">
        <button type="button" className="secondary-button" onClick={() => goToStep(stepIndex - 1)} disabled={stepIndex === 0}>上一步</button>
        <button type="button" onClick={() => onSpeak?.(step.text)}>再听一遍</button>
        <button type="button" onClick={() => (isLast ? closeLesson() : goToStep(stepIndex + 1))}>
          {isLast ? '我们回去试一试吧！' : '下一步'}
        </button>
      </div>
    </div>
  )
}

function NextStepHint({ text, mood = 'curious', onSpeak }) {
  if (!text) return null
  return (
    <div className="next-step-hint">
      <DoudouMascot mood={mood} speech={text} size="small" onSpeak={onSpeak ? () => onSpeak(text) : undefined} />
      <span className="hint-arrow" aria-hidden="true">➜</span>
    </div>
  )
}

const defaultConceptState = {
  answer_given: false,
  groups_identified: false,
  each_group_identified: false,
  repeated_addition_given: false,
  multiplication_meaning_explained: false,
  variant_transfer_checked: false,
}

const mathLevelTitles = [
  '第 1 关：帮豆豆分清“3 个 4”',
  '第 2 关：几组几个',
  '第 3 关：什么时候用乘法',
  '第 4 关：3×4 和 4×3 的故事',
  '第 5 关：买文具的小问题',
  '第 6 关：分组小挑战',
  '第 7 关：几倍的秘密',
  '第 8 关：综合思考关',
]

const getMathSeriesMeta = (index) => {
  if (index < 4) {
    return { title: '乘法意义系列', step: index + 1, total: 4 }
  }
  return { title: '生活应用系列', step: index - 3, total: 4 }
}

const coverWelcomeOptions = [
  '你好呀～\n点一下，\n我们一起开始学习吧！',
  '今天一起拿星星吧！',
  '准备好了吗？',
  '讲给豆豆听吧！',
  '我会一直陪着你！',
]

function App() {
  const [view, setView] = useState('cover')
  const [showDebugPanel, setShowDebugPanel] = useState(false)
  const [showParentGuide, setShowParentGuide] = useState(false)
  const [showLearningRecord, setShowLearningRecord] = useState(false)
  const [showParentLock, setShowParentLock] = useState(false)
  const [modelPreference, setModelPreference] = useState(() => localStorage.getItem('fm_model_preference') || 'pro')
  const [gameEnabled, setGameEnabled] = useState(() => localStorage.getItem('fm_game_enabled') !== 'false')
  const [coverWelcome, setCoverWelcome] = useState(coverWelcomeOptions[0])

  const [health, setHealth] = useState(null)
  const [healthLoading, setHealthLoading] = useState(false)
  const [healthError, setHealthError] = useState('')
  const [llmStatus, setLlmStatus] = useState(null)
  const [llmStatusLoading, setLlmStatusLoading] = useState(false)
  const [llmStatusError, setLlmStatusError] = useState('')
  const [llmPing, setLlmPing] = useState(null)
  const [llmPingLoading, setLlmPingLoading] = useState(false)
  const [llmPingError, setLlmPingError] = useState('')

  const [autoReadEnabled, setAutoReadEnabled] = useState(true)
  const [readSupported, setReadSupported] = useState(false)
  const [readMessage, setReadMessage] = useState('')
  const [mascotMood, setMascotMood] = useState('idle')
  const lastAutoReadRef = useRef('')

  const [learningRecord, setLearningRecord] = useState({
    correctAnswers: 0,
    recognizedChineseChars: 0,
    masteredKnowledgePoints: 0,
  })

  const [kindergartenLevel, setKindergartenLevel] = useState(null)
  const [kindergartenMode, setKindergartenMode] = useState(null)
  const [kindergartenIndex, setKindergartenIndex] = useState(0)
  const [kindergartenStep, setKindergartenStep] = useState('answer')
  const [kindergartenFeedback, setKindergartenFeedback] = useState(null)
  const [kindergartenExplanationFeedback, setKindergartenExplanationFeedback] = useState(null)
  const [kindergartenTransferFeedback, setKindergartenTransferFeedback] = useState(null)
  const [kindergartenStars, setKindergartenStars] = useState(0)
  const [kindergartenCorrect, setKindergartenCorrect] = useState(0)
  const [kindergartenRewardedActivityId, setKindergartenRewardedActivityId] = useState(null)
  const [completedKindergartenIds, setCompletedKindergartenIds] = useState([])
  const [gameTickets, setGameTickets] = useState(0)
  const [showMiniLesson, setShowMiniLesson] = useState(false)
  const [miniLessonStep, setMiniLessonStep] = useState(0)

  const [advancedLevel, setAdvancedLevel] = useState(null)
  const [advancedSubject, setAdvancedSubject] = useState(null)
  const [modes, setModes] = useState([])
  const [tasks, setTasks] = useState([])
  const [taskLoading, setTaskLoading] = useState(false)
  const [taskError, setTaskError] = useState('')

  const [scienceSelectedActivity, setScienceSelectedActivity] = useState(null)
  const [scienceStage, setScienceStage] = useState('choice')
  const [scienceSelectedAnswer, setScienceSelectedAnswer] = useState('')
  const [scienceFeedback, setScienceFeedback] = useState(null)
  const [scienceExplanation, setScienceExplanation] = useState('')
  const [scienceDoudouReply, setScienceDoudouReply] = useState('')
  const [scienceTransferFeedback, setScienceTransferFeedback] = useState(null)
  const [showScienceLesson, setShowScienceLesson] = useState(false)
  const [scienceLessonStep, setScienceLessonStep] = useState(0)
  const [scienceSummary, setScienceSummary] = useState(null)
  const [completedScienceIds, setCompletedScienceIds] = useState([])

  const [completedTaskIds, setCompletedTaskIds] = useState([])
  const [stars, setStars] = useState(0)
  const [selectedTask, setSelectedTask] = useState(null)
  const [showMathLesson, setShowMathLesson] = useState(false)
  const [mathLessonStep, setMathLessonStep] = useState(0)
  const [chatMessages, setChatMessages] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [chatStage, setChatStage] = useState('explain')
  const [chatProgress, setChatProgress] = useState(20)
  const [chatLoading, setChatLoading] = useState(false)
  const [chatError, setChatError] = useState('')
  const [conceptState, setConceptState] = useState(defaultConceptState)
  const [lastChatMeta, setLastChatMeta] = useState(null)
  const [fallbackNotice, setFallbackNotice] = useState('')

  const [report, setReport] = useState(null)
  const [showReport, setShowReport] = useState(false)
  const [reportLoading, setReportLoading] = useState(false)
  const [reportError, setReportError] = useState('')
  const [unclearBook, setUnclearBook] = useState([])
  const [showUnclearBook, setShowUnclearBook] = useState(false)
  const [unclearLoading, setUnclearLoading] = useState(false)
  const [unclearError, setUnclearError] = useState('')
  const [recommendation, setRecommendation] = useState(null)
  const [recommendationLoading, setRecommendationLoading] = useState(false)
  const [recommendationError, setRecommendationError] = useState('')

  const [speechInputSupported, setSpeechInputSupported] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [speechMessage, setSpeechMessage] = useState('')
  const speechRecognitionRef = useRef(null)

  const [basketX, setBasketX] = useState(50)
  const basketXRef = useRef(50)
  const gameStageRef = useRef(null)
  const [isDraggingBasket, setIsDraggingBasket] = useState(false)
  const [fallingStars, setFallingStars] = useState([])
  const [gameScore, setGameScore] = useState(0)
  const gameScoreRef = useRef(0)
  const [gameTimeLeft, setGameTimeLeft] = useState(STAR_GAME_DURATION)
  const [gameRunning, setGameRunning] = useState(false)
  const gameRunningRef = useRef(false)
  const [gameResult, setGameResult] = useState(null)
  const [starGameFeedback, setStarGameFeedback] = useState('')
  const [starGameCompleted, setStarGameCompleted] = useState(false)
  const [scorePop, setScorePop] = useState(false)
  const [explosion, setExplosion] = useState(null)
  const [gameEndedByBomb, setGameEndedByBomb] = useState(false)
  const spawnTimerRef = useRef(null)
  const countdownTimerRef = useRef(null)
  const starTimeoutsRef = useRef([])
  const starIdRef = useRef(0)

  const currentKindergartenActivity = useMemo(() => {
    if (!kindergartenLevel || !kindergartenMode) return null
    const list = kindergartenActivities[kindergartenLevel]?.[kindergartenMode] || []
    return list[kindergartenIndex] || null
  }, [kindergartenLevel, kindergartenMode, kindergartenIndex])

  const currentStemActivities = advancedStemActivities[advancedLevel]?.[advancedSubject] || []
  const latestAiMessage = [...chatMessages].reverse().find((message) => message.role === 'ai_student')

  useEffect(() => {
    localStorage.setItem('fm_model_preference', modelPreference)
  }, [modelPreference])

  useEffect(() => {
    localStorage.setItem('fm_game_enabled', String(gameEnabled))
  }, [gameEnabled])

  useEffect(() => {
    setReadSupported(isSpeechSynthesisSupported())
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    setSpeechInputSupported(Boolean(SpeechRecognition))
    return () => {
      speechRecognitionRef.current?.abort()
      stopSpeaking()
      clearStarGameTimers()
    }
  }, [])

  useEffect(() => {
    if (!autoReadEnabled) return

    let text = ''
    if (view === 'kindergartenActivity' && currentKindergartenActivity) {
      if (kindergartenStep === 'answer') text = currentKindergartenActivity.prompt
      if (kindergartenStep === 'explain') text = currentKindergartenActivity.feynmanQuestion
      if (kindergartenStep === 'restate') text = currentKindergartenActivity.doudouRestate
      if (kindergartenStep === 'transfer') text = currentKindergartenActivity.transferQuestion
      if (kindergartenStep === 'reward') text = '你教会豆豆啦！你得到一颗小星星。'
    }
    if (view === 'taskCard' && latestAiMessage) {
      text = latestAiMessage.content
    }
    if (view === 'advancedStem' && scienceSelectedActivity) {
      if (scienceStage === 'choice') text = `${scienceSelectedActivity.scene} ${scienceSelectedActivity.question}`
      if (scienceDoudouReply) text = scienceDoudouReply
    }
    if (view === 'cover') {
      text = coverWelcome
    }

    const key = `${view}:${kindergartenStep}:${scienceStage}:${text}`
    if (text && key !== lastAutoReadRef.current) {
      lastAutoReadRef.current = key
      handleSpeak(text, { silentUnsupported: true })
    }
  }, [
    autoReadEnabled,
    view,
    currentKindergartenActivity,
    kindergartenStep,
    latestAiMessage,
    scienceSelectedActivity,
    scienceStage,
    scienceDoudouReply,
    coverWelcome,
  ])

  useEffect(() => {
    stopSpeaking()
    if (speechRecognitionRef.current) {
      speechRecognitionRef.current.abort()
      speechRecognitionRef.current = null
    }
    setIsListening(false)
  }, [view])

  const handleSpeak = (text, options = {}) => {
    setReadMessage('')
    const previousMood = mascotMood
    const ok = speakText(text, {
      ...options,
      onStart: () => {
        setMascotMood('speaking')
        setReadMessage('正在读给你听。')
        options.onStart?.()
      },
      onEnd: () => {
        setMascotMood(previousMood === 'speaking' ? 'idle' : previousMood)
        setReadMessage('朗读结束。')
        options.onEnd?.()
      },
      onError: () => {
        setMascotMood(previousMood === 'speaking' ? 'idle' : previousMood)
        setReadMessage('朗读暂时失败，可以再点一次。')
        options.onError?.()
      },
    })
    if (!ok && !options.silentUnsupported) {
      setReadMessage('当前浏览器暂不支持朗读，可以让家长帮忙读一读。')
    }
  }

  const handleCoverSpeak = () => {
    const next = coverWelcomeOptions[Math.floor(Math.random() * coverWelcomeOptions.length)]
    setCoverWelcome(next)
    handleSpeak(next)
  }

  const ReadButton = ({ text, label = '🔊' }) => (
    <span
      role="button"
      tabIndex={0}
      className="read-button"
      onClick={(event) => {
        event.stopPropagation()
        handleSpeak(text)
      }}
      onKeyDown={(event) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          event.stopPropagation()
          handleSpeak(text)
        }
      }}
      aria-disabled={!readSupported}
      title={readSupported ? '朗读这一段' : '当前浏览器暂不支持朗读'}
      aria-label="朗读"
    >
      {label}
    </span>
  )

  const updateLearningRecord = (patch) => {
    setLearningRecord((current) => ({
      correctAnswers: current.correctAnswers + (patch.correctAnswers || 0),
      recognizedChineseChars: current.recognizedChineseChars + (patch.recognizedChineseChars || 0),
      masteredKnowledgePoints: current.masteredKnowledgePoints + (patch.masteredKnowledgePoints || 0),
    }))
  }

  const summarizeText = (text, maxLength = 180) => {
    if (!text) return ''
    return text.length > maxLength ? `${text.slice(0, maxLength)}...` : text
  }

  const handleHealthCheck = async () => {
    setHealthLoading(true)
    setHealthError('')
    setHealth(null)
    try {
      setHealth(await checkHealth())
    } catch (error) {
      setHealthError(error.message || '无法连接后端服务，请确认 FastAPI 已启动。')
    } finally {
      setHealthLoading(false)
    }
  }

  const handleCheckLlmStatus = async () => {
    setLlmStatusLoading(true)
    setLlmStatusError('')
    setLlmStatus(null)
    try {
      setLlmStatus(await getLlmStatus())
    } catch (error) {
      setLlmStatusError(error.message || '无法读取 DeepSeek 配置状态。')
    } finally {
      setLlmStatusLoading(false)
    }
  }

  const handlePingLlm = async () => {
    setLlmPingLoading(true)
    setLlmPingError('')
    setLlmPing(null)
    try {
      setLlmPing(await pingLlm('请用一句话回复：DeepSeek 连接正常。'))
    } catch (error) {
      setLlmPingError(error.message || 'DeepSeek 连接测试失败。')
    } finally {
      setLlmPingLoading(false)
    }
  }

  const loadMathTasks = async () => {
    setTaskLoading(true)
    setTaskError('')
    try {
      const [modesData, tasksData] = await Promise.all([
        getModes(),
        getTasks(MATH_MODE),
      ])
      setModes(modesData.modes || [])
      setTasks(tasksData.tasks || [])
    } catch (error) {
      setTaskError(error.message || '无法加载数学关卡，请确认后端已启动。')
    } finally {
      setTaskLoading(false)
    }
  }

  const resetScienceLoop = () => {
    setScienceSelectedActivity(null)
    setScienceStage('choice')
    setScienceSelectedAnswer('')
    setScienceFeedback(null)
    setScienceExplanation('')
    setScienceDoudouReply('')
    setScienceTransferFeedback(null)
    setShowScienceLesson(false)
    setScienceLessonStep(0)
    setScienceSummary(null)
    setMascotMood('idle')
  }

  const handleOpenAdvancedStem = async () => {
    setAdvancedLevel(null)
    setAdvancedSubject(null)
    resetScienceLoop()
    setView('advancedStem')
  }

  const handleSelectAdvancedLevel = async (level) => {
    setAdvancedLevel(level)
    setAdvancedSubject(null)
    resetScienceLoop()
  }

  const handleSelectAdvancedSubject = async (subject) => {
    setAdvancedSubject(subject)
    resetScienceLoop()
    if (subject === 'math' && advancedLevel === 'grade2' && tasks.length === 0) {
      await loadMathTasks()
    }
  }

  const resetKindergartenLoop = () => {
    setKindergartenStep('answer')
    setKindergartenFeedback(null)
    setKindergartenExplanationFeedback(null)
    setKindergartenTransferFeedback(null)
    setKindergartenRewardedActivityId(null)
    setShowMiniLesson(false)
    setMiniLessonStep(0)
    setMascotMood('idle')
  }

  const handleOpenKindergarten = () => {
    setKindergartenLevel(null)
    setKindergartenMode(null)
    setKindergartenIndex(0)
    resetKindergartenLoop()
    setView('kindergartenHome')
  }

  const handleSelectKindergartenLevel = (level) => {
    setKindergartenLevel(level)
    setKindergartenMode(null)
    setKindergartenIndex(0)
    resetKindergartenLoop()
  }

  const handleChooseKindergartenMode = (mode) => {
    setKindergartenMode(mode)
    setKindergartenIndex(0)
    resetKindergartenLoop()
    setView('kindergartenActivity')
  }

  const handleKindergartenAnswer = (option) => {
    const activity = currentKindergartenActivity
    if (!activity || kindergartenStep !== 'answer') return

    if (option === activity.answer) {
      setMascotMood('happy')
      setKindergartenFeedback({
        correct: true,
        selected: option,
        message: activity.success,
        companionLine: '答对啦！豆豆老师还想听你说一点点原因。',
      })
      setKindergartenStep('explain')
      return
    }

    setMascotMood('oops')
    setKindergartenFeedback({
      correct: false,
      selected: option,
      message: '没关系，再看一遍图，我们再试一次。',
      companionLine: '豆豆老师陪你看动画讲解，不着急。',
    })
    setShowMiniLesson(true)
    setMiniLessonStep(0)
  }

  const handleKindergartenExplanation = (option) => {
    const activity = currentKindergartenActivity
    if (!activity || kindergartenStep !== 'explain') return

    if (option !== activity.explanationAnswer) {
      setMascotMood('confused')
      setKindergartenExplanationFeedback({
        correct: false,
        selected: option,
        message: '差一点点。再想想，哪个原因和图片最像？',
      })
      setShowMiniLesson(true)
      setMiniLessonStep(0)
      return
    }

    setMascotMood('speaking')
    setKindergartenExplanationFeedback({
      correct: true,
      selected: option,
      message: '说得对！豆豆老师准备复述啦。',
    })
    setKindergartenStep('restate')
  }

  const handleKindergartenTransfer = (option) => {
    const activity = currentKindergartenActivity
    if (!activity || kindergartenStep !== 'transfer') return

    if (option !== activity.transferAnswer) {
      setMascotMood('confused')
      setKindergartenTransferFeedback({
        correct: false,
        selected: option,
        message: '差一点，再看一遍动画，帮豆豆换个场景想一想。',
      })
      setShowMiniLesson(true)
      setMiniLessonStep(0)
      return
    }

    setMascotMood('celebrating')
    setKindergartenTransferFeedback({
      correct: true,
      selected: option,
      message: activity.transferRestate,
    })
  }

  const handleClaimKindergartenReward = () => {
    const activity = currentKindergartenActivity
    if (
      !activity
      || (kindergartenStep !== 'reward' && !kindergartenTransferFeedback?.correct)
    ) return

    const alreadyCompleted = completedKindergartenIds.includes(activity.id)
    setKindergartenRewardedActivityId(activity.id)
    setKindergartenStep('reward')
    setKindergartenFeedback((current) => ({
      ...(current || {}),
      correct: true,
      message: `你教会豆豆啦！${activity.success}`,
      companionLine: '豆豆听懂啦！你得到一颗小星星。',
    }))
    if (alreadyCompleted) return

    setKindergartenStars((currentStars) => {
      const nextStars = currentStars + 1
      if (gameEnabled && nextStars % 5 === 0) {
        setGameTickets((tickets) => tickets + 1)
      }
      return nextStars
    })
    setKindergartenCorrect((count) => count + 1)

    if (!completedKindergartenIds.includes(activity.id)) {
      setCompletedKindergartenIds((ids) => [...ids, activity.id])
      updateLearningRecord({
        correctAnswers: 1,
        recognizedChineseChars: kindergartenMode === 'chinese' ? 1 : 0,
        masteredKnowledgePoints: 1,
      })
    }
  }

  const handleNextKindergartenActivity = () => {
    const list = kindergartenActivities[kindergartenLevel]?.[kindergartenMode] || []
    if (!list.length) return
    setKindergartenIndex((index) => (index + 1) % list.length)
    resetKindergartenLoop()
  }

  const handleAddKindergartenTestStars = () => {
    setKindergartenStars((starsCount) => starsCount + 5)
    if (gameEnabled) setGameTickets((tickets) => tickets + 1)
  }

  const clearStarGameTimers = () => {
    if (spawnTimerRef.current) window.clearInterval(spawnTimerRef.current)
    if (countdownTimerRef.current) window.clearInterval(countdownTimerRef.current)
    starTimeoutsRef.current.forEach((timerId) => window.clearTimeout(timerId))
    spawnTimerRef.current = null
    countdownTimerRef.current = null
    starTimeoutsRef.current = []
  }

  const finishStarGame = (finalScore, result = 'done') => {
    clearStarGameTimers()
    gameRunningRef.current = false
    setGameRunning(false)
    setGameTimeLeft(0)
    setFallingStars([])
    setStarGameCompleted(true)
    setIsDraggingBasket(false)

    if (result === 'bomb') {
      setGameResult('bomb')
      setGameEndedByBomb(true)
      setStarGameFeedback('砰！接到炸弹啦，游戏结束。没关系，下次躲开炸弹就更棒啦！')
      return
    }

    setGameEndedByBomb(false)
    setGameResult(finalScore >= 5 ? 'win' : 'done')
    setStarGameFeedback(finalScore >= 5 ? `太棒啦！你接住了 ${finalScore} 颗小星星！` : `这次接住了 ${finalScore} 颗星星，下次一定更多！`)
  }

  const spawnFallingStar = () => {
    if (!gameRunningRef.current) return
    const item = {
      id: `${Date.now()}-${starIdRef.current}`,
      type: Math.random() < 0.22 ? 'bomb' : 'star',
      x: Math.round(8 + Math.random() * 84),
    }
    starIdRef.current += 1
    setFallingStars((items) => [...items, item])

    const timerId = window.setTimeout(() => {
      if (!gameRunningRef.current) return
      const caught = Math.abs(item.x - basketXRef.current) < 12

      if (caught && item.type === 'bomb') {
        setExplosion({ id: item.id, x: item.x, y: 76 })
        finishStarGame(gameScoreRef.current, 'bomb')
        return
      }
      if (caught) {
        setGameScore((score) => {
          const next = score + 1
          gameScoreRef.current = next
          return next
        })
        setScorePop(true)
        window.setTimeout(() => setScorePop(false), 280)
        setStarGameFeedback('接住啦！+1 ⭐')
      }
      setFallingStars((items) => items.filter((star) => star.id !== item.id))
    }, 2700)
    starTimeoutsRef.current.push(timerId)
  }

  const startStarGameRound = () => {
    if (!gameEnabled || gameTickets <= 0 || gameRunningRef.current) return
    clearStarGameTimers()
    setGameTickets((tickets) => Math.max(0, tickets - 1))
    setBasketX(50)
    basketXRef.current = 50
    setFallingStars([])
    setGameScore(0)
    gameScoreRef.current = 0
    setGameTimeLeft(STAR_GAME_DURATION)
    setGameResult(null)
    setExplosion(null)
    setGameEndedByBomb(false)
    setScorePop(false)
    setStarGameCompleted(false)
    setStarGameFeedback('拖动小篮子接住星星，看到炸弹要躲开！')
    setGameRunning(true)
    gameRunningRef.current = true

    spawnFallingStar()
    spawnTimerRef.current = window.setInterval(spawnFallingStar, 1200)

    let secondsLeft = STAR_GAME_DURATION
    countdownTimerRef.current = window.setInterval(() => {
      secondsLeft -= 1
      setGameTimeLeft(secondsLeft)
      if (secondsLeft <= 0) finishStarGame(gameScoreRef.current)
    }, 1000)
  }

  const handleOpenStarGame = () => {
    if (!gameEnabled || gameTickets <= 0) return
    setView('kindergartenGame')
    window.setTimeout(startStarGameRound, 80)
  }

  const updateBasketPositionFromPointer = (event) => {
    if (!gameStageRef.current) return
    const rect = gameStageRef.current.getBoundingClientRect()
    const nextX = Math.max(6, Math.min(94, ((event.clientX - rect.left) / rect.width) * 100))
    setBasketX(nextX)
    basketXRef.current = nextX
  }

  const handleBasketPointerDown = (event) => {
    if (!gameRunningRef.current || starGameCompleted) return
    event.preventDefault()
    setIsDraggingBasket(true)
    updateBasketPositionFromPointer(event)
  }

  const handleBasketPointerMove = (event) => {
    if (!isDraggingBasket || !gameRunningRef.current) return
    updateBasketPositionFromPointer(event)
  }

  const handleBasketPointerUp = () => setIsDraggingBasket(false)

  const handleOpenScienceLevel = (activity) => {
    setScienceSelectedActivity(activity)
    setScienceStage('choice')
    setScienceSelectedAnswer('')
    setScienceFeedback(null)
    setScienceExplanation('')
    setScienceDoudouReply('')
    setScienceTransferFeedback(null)
    setScienceLessonStep(0)
    setShowScienceLesson(false)
    setScienceSummary(null)
    setMascotMood('idle')
  }

  const handleScienceAnswer = (activity, option) => {
    const correct = option === activity.answer
    setScienceSelectedAnswer(option)
    setMascotMood(correct ? 'happy' : 'confused')
    setScienceFeedback({
      selected: option,
      correct,
      message: correct ? '答对啦！会选还不够，接下来把原因讲给豆豆听。' : '差一点。再看一看生活场景，重新选一次。',
    })
    if (correct) setScienceStage('explain')
  }

  const handleScienceExplain = () => {
    if (!scienceSelectedActivity || !scienceExplanation.trim()) {
      setMascotMood('confused')
      setScienceDoudouReply('豆豆还没听到你的解释。你可以用一句话告诉我为什么。')
      return
    }
    const explanation = scienceExplanation.trim()
    const extraKeywords = {
      physics: ['light', 'block', 'shadow', 'magnet', 'iron', 'float', 'sink'],
      chemistry: ['ice', 'water', 'melt', 'cold', 'hot', 'sugar', 'dissolve', 'mix'],
      math: ['count', 'add', 'plus', 'same'],
    }
    const keywords = [
      ...(scienceSelectedActivity.keyIdea || '').split(/[，。、“”\s]+/),
      ...(scienceSelectedActivity.feynmanFocus || []),
      ...(scienceSelectedActivity.topic || '').split(/[，。、“”\s]+/),
      ...(extraKeywords[advancedSubject] || []),
    ].filter((item) => item && item.length >= 1)
    const lowerExplanation = explanation.toLowerCase()
    const matched = keywords.some((keyword) => lowerExplanation.includes(String(keyword).toLowerCase()))
    const exampleHints = {
      physics: '你可以说一说“光被谁挡住了”，或者“为什么会有影子”。',
      chemistry: '你可以说一说“冰为什么会变成水”，或者“什么东西溶进水里了”。',
      math: '你可以说一说“你是怎么数出来的”，或者“哪里表示一共有几组”。',
    }
    if (explanation.length < 6 || !matched) {
      setMascotMood('thinking')
      setScienceDoudouReply(`豆豆还没完全听懂。${exampleHints[advancedSubject] || '你能用题目里的关键词，再说清楚一点吗？'}`)
      return
    }
    setMascotMood('speaking')
    setScienceDoudouReply(`豆豆听懂一点啦！${scienceSelectedActivity.keyIdea} 那我再想一想：${scienceSelectedActivity.transferQuestion}`)
    setScienceStage('restate')
  }

  const handleCompleteScienceLoop = () => {
    if (!scienceSelectedActivity) return
    setMascotMood('thinking')
    setScienceStage('transfer')
  }

  const handleScienceTransfer = (option) => {
    if (!scienceSelectedActivity || scienceStage !== 'transfer') return
    const correct = option === scienceSelectedActivity.transferAnswer
    setScienceTransferFeedback({
      selected: option,
      correct,
      message: correct ? scienceSelectedActivity.transferRestate : '差一点。换一换时，也要用刚才讲清楚的道理来想。',
    })
    if (!correct) {
      setMascotMood('confused')
      return
    }
    setMascotMood('celebrating')
    setScienceSummary({
      title: '豆豆学到啦',
      points: ['你选出了正确现象', '你用自己的话讲了原因', '你完成了换一换迁移题', '豆豆能用自己的话复述出来'],
    })
    setScienceStage('summary')
    if (!completedScienceIds.includes(scienceSelectedActivity.id)) {
      setCompletedScienceIds((ids) => [...ids, scienceSelectedActivity.id])
      updateLearningRecord({ correctAnswers: 1, masteredKnowledgePoints: 1 })
    }
  }

  const resetReportState = () => {
    setReport(null)
    setShowReport(false)
    setReportLoading(false)
    setReportError('')
    setUnclearBook([])
    setShowUnclearBook(false)
    setUnclearLoading(false)
    setUnclearError('')
    setRecommendation(null)
    setRecommendationLoading(false)
    setRecommendationError('')
    setFallbackNotice('')
    setLastChatMeta(null)
  }

  const resetMathChat = (task) => {
    setChatMessages([
      { role: 'ai_student', content: task.ai_student_intro },
      { role: 'ai_student', content: task.initial_misconception },
    ])
    setChatInput('')
    setChatStage('explain')
    setChatProgress(20)
    setChatError('')
    setConceptState(defaultConceptState)
    setShowMathLesson(false)
    setMathLessonStep(0)
    setMascotMood('idle')
  }

  const handleStartTask = async (taskId) => {
    setTaskLoading(true)
    setTaskError('')
    try {
      const data = await startTask(taskId)
      setSelectedTask(data.task)
      resetReportState()
      resetMathChat(data.task)
      setShowDebugPanel(false)
      setView('taskCard')
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (error) {
      setTaskError(error.message || '无法开始这道题。')
    } finally {
      setTaskLoading(false)
    }
  }

  const handleBackToTasks = async () => {
    setSelectedTask(null)
    setChatMessages([])
    resetReportState()
    setView('advancedStem')
    setAdvancedLevel('grade2')
    setAdvancedSubject('math')
    if (tasks.length === 0) await loadMathTasks()
  }

  const updateChatMeta = (data) => {
    const trace = data.llm_trace || {}
    setLastChatMeta({
      status: data.status,
      finalReply: data.reply,
      retryUsed: trace.retry_used || false,
      llmTrace: trace,
      debug: data.debug || {},
      goalText: data.goal_text || data.debug?.goal_text || '',
      goalType: data.goal_type || data.debug?.goal_type || '',
    })
  }

  const handleSendExplanation = async () => {
    if (!selectedTask || !chatInput.trim()) return
    const userMessage = { role: 'student_teacher', content: chatInput.trim() }
    const outgoingMessages = [...chatMessages, userMessage]
    setChatMessages(outgoingMessages)
    setChatInput('')
    setChatLoading(true)
    setChatError('')
    setMascotMood('thinking')
    setFallbackNotice('')

    try {
      const data = await llmChat({
        task_id: selectedTask.id,
        stage: chatStage,
        messages: outgoingMessages.map((message) => ({ role: message.role, content: message.content })),
        model_preference: modelPreference,
      })
      setChatMessages((messages) => [...messages, { role: 'ai_student', content: data.reply }])
      setMascotMood('speaking')
      setChatStage(data.next_stage || chatStage)
      setChatProgress(data.progress || chatProgress)
      if (data.debug?.concept_state) setConceptState(data.debug.concept_state)
      if (data.status !== 'llm') setFallbackNotice('DeepSeek 暂时不可用，已使用本地规则引导。')
      updateChatMeta(data)
    } catch (error) {
      setMascotMood('confused')
      setChatError(error.message || '豆豆暂时没有回应，请稍后再试。')
    } finally {
      setChatLoading(false)
    }
  }

  const handleCompleteTask = () => {
    if (!selectedTask || chatLoading || chatStage === 'complete') return
    const confirmMessage = { role: 'student_teacher', content: '豆豆学会了' }
    const outgoingMessages = [...chatMessages, confirmMessage]
    setChatMessages([
      ...outgoingMessages,
      {
        role: 'ai_student',
        content: '谢谢小老师，我学会啦！我会先看清楚有几组、每组几个，再想是不是几个相同的数相加。',
      },
    ])
    setChatError('')
    setFallbackNotice('')
    setChatStage('complete')
    setChatProgress(100)
    setMascotMood('celebrating')
    setConceptState((state) => ({
      ...state,
      answer_given: true,
      multiplication_meaning_explained: true,
    }))
    if (!completedTaskIds.includes(selectedTask.id)) {
      setCompletedTaskIds((ids) => [...ids, selectedTask.id])
      setStars((count) => count + 1)
      updateLearningRecord({ correctAnswers: 1, masteredKnowledgePoints: 1 })
    }
  }

  const handleTeachAgain = () => {
    if (!selectedTask) return
    resetMathChat(selectedTask)
    resetReportState()
  }

  const handleStartSpeechInput = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      setSpeechMessage('当前浏览器暂不支持语音输入，可以先用键盘输入。')
      return
    }
    if (isListening) {
      speechRecognitionRef.current?.stop()
      return
    }
    if (speechRecognitionRef.current) {
      speechRecognitionRef.current.abort()
      speechRecognitionRef.current = null
    }

    const recognition = new SpeechRecognition()
    speechRecognitionRef.current = recognition
    recognition.lang = 'zh-CN'
    recognition.interimResults = false
    recognition.maxAlternatives = 1
    let heardText = false
    let hadSpeechError = false
    recognition.onstart = () => {
      setIsListening(true)
      setSpeechMessage('正在听你说……')
    }
    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map((result) => result[0]?.transcript || '')
        .join('')
        .trim()
      if (!transcript) {
        setSpeechMessage('没有听清楚，可以再说一次。')
        return
      }
      heardText = true
      setChatInput((current) => `${current}${current ? ' ' : ''}${transcript}`.trim())
      setSpeechMessage('已放进输入框，检查后再发送。')
    }
    recognition.onerror = (event) => {
      hadSpeechError = true
      if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
        setSpeechMessage('需要允许麦克风权限，才能使用语音输入。')
      } else if (event.error === 'no-speech') {
        setSpeechMessage('没有听清楚，可以再说一次。')
      } else {
        setSpeechMessage('语音输入暂时失败，可以先用键盘输入。')
      }
    }
    recognition.onend = () => {
      setIsListening(false)
      speechRecognitionRef.current = null
      if (!heardText && !hadSpeechError) {
        setSpeechMessage('没有听清楚，可以再说一次。')
      }
    }
    try {
      recognition.start()
    } catch {
      speechRecognitionRef.current = null
      setIsListening(false)
      setSpeechMessage('语音输入暂时没有启动，可以先用键盘输入。')
    }
  }

  const handleGenerateReport = async () => {
    if (!selectedTask) return
    setReportLoading(true)
    setReportError('')
    try {
      const data = await llmEvaluate({
        task_id: selectedTask.id,
        messages: chatMessages.map((message) => ({ role: message.role, content: message.content })),
        model_preference: modelPreference,
      })
      setReport(data.report)
      setShowReport(true)
    } catch (error) {
      setReportError(error.message || '报告生成失败。')
    } finally {
      setReportLoading(false)
    }
  }

  const handleLoadUnclearBook = async () => {
    setUnclearLoading(true)
    setUnclearError('')
    try {
      const data = await getUnclearBook()
      setUnclearBook(data.items || [])
      setShowUnclearBook(true)
    } catch (error) {
      setUnclearError(error.message || '继续练习加载失败。')
    } finally {
      setUnclearLoading(false)
    }
  }

  const handleClearUnclearBook = async () => {
    setUnclearLoading(true)
    setUnclearError('')
    try {
      await clearUnclearBook()
      setUnclearBook([])
      setShowUnclearBook(true)
    } catch (error) {
      setUnclearError(error.message || '清空练习记录失败。')
    } finally {
      setUnclearLoading(false)
    }
  }

  const handleRecommendNextTask = async () => {
    if (!selectedTask || !report) return
    setRecommendationLoading(true)
    setRecommendationError('')
    setRecommendation(null)
    try {
      const data = await getNextTask({
        current_task_id: selectedTask.id,
        report: {
          knowledge_point: report.knowledge_point,
          unclear_points: report.unclear_points || [],
          next_suggestion: report.next_suggestion || '',
        },
      })
      setRecommendation(data.recommendation)
    } catch (error) {
      setRecommendationError(error.message || '推荐下一题失败。')
    } finally {
      setRecommendationLoading(false)
    }
  }

  const handleStartRecommendedTask = async () => {
    if (recommendation?.task?.id) {
      await handleStartTask(recommendation.task.id)
    }
  }

  const getStageLabel = () => {
    if (chatStage === 'follow_up') return '豆豆追问：补充讲清楚'
    if (chatStage === 'restate') return '豆豆复述：请你确认'
    if (chatStage === 'complete') return '闭环完成'
    return '第一次讲题：先说你的想法'
  }

  const getCurrentLearningGoal = () => {
    if (chatStage === 'follow_up') return '为什么不能直接把两个数相加'
    if (chatStage === 'restate') return '豆豆复述自己听懂的步骤'
    if (chatStage === 'complete') return '本题已经教会豆豆'
    return '先听你讲清题目里的数量关系'
  }

  const renderDoudouTeacher = ({ bubble, compact = false, mood = 'curious' } = {}) => (
    <div className={compact ? 'doudou-teacher compact' : 'doudou-teacher'}>
      <DoudouMascot
        mood={mascotMood === 'speaking' ? 'speaking' : mood}
        speech={bubble}
        size={compact ? 'small' : 'medium'}
        showSpeech={Boolean(bubble)}
        onSpeak={bubble ? () => handleSpeak(bubble) : undefined}
      />
    </div>
  )

  const renderThinkingBubble = () => (
    <div className="thinking-bubble">
      <strong>豆豆</strong>
      <span>正在认真想</span>
      <div className="thinking-dots" aria-hidden="true">
        <span className="dot" />
        <span className="dot" />
        <span className="dot" />
      </div>
    </div>
  )

  const renderSpeechControls = () => (
    <div className="speech-control-panel">
      <button
        type="button"
        className={autoReadEnabled ? 'active-stem-tab' : 'secondary-button'}
        onClick={() => setAutoReadEnabled((enabled) => !enabled)}
      >
        自动朗读：{autoReadEnabled ? '开' : '关'}
      </button>
      <button type="button" className="secondary-button" onClick={stopSpeaking} disabled={!readSupported}>
        停止朗读
      </button>
      {!readSupported && <span>当前浏览器暂不支持朗读，可以让家长帮忙读一读。</span>}
      {readMessage && <span>{readMessage}</span>}
    </div>
  )

  const renderLearningRecordEntry = () => (
    <section className="home-utility-row" aria-label="学习工具">
      <button type="button" className="record-entry-card" onClick={() => setShowLearningRecord(true)}>
        <span>📘</span>
        <strong>学习记录</strong>
        <small>已完成 {learningRecord.correctAnswers} 题 · 小星星 {kindergartenStars + stars} 颗</small>
      </button>
      <button type="button" className="record-entry-card parent-entry-card" onClick={() => setShowParentLock(true)}>
        <span>🔒</span>
        <strong>家长控制</strong>
        <small>{gameEnabled ? '小游戏已开启' : '小游戏已关闭'} · {modelPreference === 'pro' ? 'Pro 模型' : 'Flash 模型'}</small>
      </button>
    </section>
  )

  const renderParentLockPanel = () => {
    if (!showParentLock) return null
    return (
      <section className="modal-backdrop" aria-label="家长控制">
        <div className="parent-lock-panel">
          <div className="section-header">
            <div>
              <p className="stage">家长设置</p>
              <h2>家长控制</h2>
              <p>本地开发版设置只保存在当前浏览器。</p>
            </div>
            <button type="button" className="secondary-button" onClick={() => setShowParentLock(false)}>关闭</button>
          </div>
          <div className="parent-setting-row">
            <div>
              <strong>小游戏机制</strong>
              <p>关闭后仍可学习和得星，但不会进入接星星小游戏。</p>
            </div>
            <button
              type="button"
              className={gameEnabled ? 'active-model' : 'secondary-button'}
              onClick={() => setGameEnabled((enabled) => !enabled)}
            >
              {gameEnabled ? '已开启' : '已关闭'}
            </button>
          </div>
          <div className="parent-setting-row">
            <div>
              <strong>DeepSeek 模型</strong>
              <p>Pro 更重质量，Flash 更快；会影响讲题和诊断接口。</p>
            </div>
            <div className="model-switcher compact">
              <button type="button" className={modelPreference === 'pro' ? 'active-model' : 'secondary-button'} onClick={() => setModelPreference('pro')}>Pro</button>
              <button type="button" className={modelPreference === 'flash' ? 'active-model' : 'secondary-button'} onClick={() => setModelPreference('flash')}>Flash</button>
            </div>
          </div>
        </div>
      </section>
    )
  }

  const renderLearningRecord = () => {
    const unlocked = learningRecord.correctAnswers >= RECORD_UNLOCK_COUNT
    if (!showLearningRecord) return null
    return (
      <section className="assessment-panel personal-record-panel" aria-labelledby="record-title">
        <div>
          <p className="stage">本地记录</p>
          <h2 id="record-title">个人学习记录</h2>
          <small>刷新页面后会清空，后续可接入本地持久化。</small>
          <div className="record-grid">
            <strong>已答对：{learningRecord.correctAnswers} 题</strong>
            <strong>已认识：{learningRecord.recognizedChineseChars} 个汉字</strong>
            <strong>已学会：{learningRecord.masteredKnowledgePoints} 个知识点</strong>
          </div>
          <p>答对 100 道题后，解锁专项思维测评。</p>
          <NextStepHint text="下一步：继续选入口" mood="curious" onSpeak={handleSpeak} />
        </div>
        <button type="button" className={unlocked ? '' : 'secondary-button'} disabled={!unlocked}>
          {unlocked ? '查看专项思维测评' : '继续学习，积累记录'}
        </button>
        <button type="button" className="secondary-button" onClick={() => setShowLearningRecord(false)}>关闭</button>
      </section>
    )
  }

  const renderHomeDebugPanel = () => (
    <section className="debug-panel" aria-labelledby="debug-title">
      <button type="button" className="debug-toggle" onClick={() => setShowDebugPanel((open) => !open)}>
        {showDebugPanel ? '收起开发调试' : '开发调试'}
      </button>
      {showDebugPanel && (
        <div className="debug-content">
          <div className="section-header">
            <div>
              <h2 id="debug-title">本地调试面板</h2>
              <p>检查后端、DeepSeek 配置和真实连接状态。</p>
            </div>
            <div className="debug-mode-pill">Smart Doudou Trace</div>
          </div>
          <div className="model-switcher" aria-label="DeepSeek model selector">
            <span>模型模式</span>
            <button
              type="button"
              className={modelPreference === 'pro' ? 'active-model' : 'secondary-button'}
              onClick={() => setModelPreference('pro')}
            >
              高质量 Pro
            </button>
            <button
              type="button"
              className={modelPreference === 'flash' ? 'active-model' : 'secondary-button'}
              onClick={() => setModelPreference('flash')}
            >
              快速 Flash
            </button>
          </div>
          <div className="debug-actions">
            <button type="button" onClick={handleHealthCheck} disabled={healthLoading}>
              {healthLoading ? '检查中...' : '检查后端连接'}
            </button>
            <button type="button" onClick={handleCheckLlmStatus} disabled={llmStatusLoading}>
              {llmStatusLoading ? '检查中...' : '检查 DeepSeek 配置'}
            </button>
            <button type="button" className="secondary-button" onClick={handlePingLlm} disabled={llmPingLoading}>
              {llmPingLoading ? '测试中...' : '测试 DeepSeek 连接'}
            </button>
          </div>
          <p className="api-base">API 地址：{API_BASE_URL}</p>
          {healthError && <p className="result error">{healthError}</p>}
          {health && <pre className="result success">{JSON.stringify(health, null, 2)}</pre>}
          {llmStatusError && <p className="result error">{llmStatusError}</p>}
          {llmStatus && (
            <div className="debug-grid">
              <div><span>配置状态</span><strong>{llmStatus.status}</strong></div>
              <div><span>API Key</span><strong>{llmStatus.config.has_api_key ? '已读取' : '未读取'}</strong></div>
              <div><span>Model</span><strong>{llmStatus.config.model_name || '未配置'}</strong></div>
              <div><span>Base URL</span><strong>{llmStatus.config.base_url || '未配置'}</strong></div>
              <div><span>Key preview</span><strong>{llmStatus.config.api_key_preview || '-'}</strong></div>
            </div>
          )}
          {llmPingError && <p className="result error">{llmPingError}</p>}
          {llmPing && (
            <div className={llmPing.status === 'llm' ? 'result success' : 'result error'}>
              <p><strong>Ping 状态：</strong>{llmPing.status}</p>
              {llmPing.reply && <p><strong>DeepSeek 回复：</strong>{llmPing.reply}</p>}
              {llmPing.error && <p><strong>错误原因：</strong>{summarizeText(llmPing.error)}</p>}
            </div>
          )}
        </div>
      )}
    </section>
  )

  const renderKindergartenRewardPanel = () => (
    <div className="kindergarten-reward-panel">
      <div>
        <strong>小游戏机会：{gameTickets}</strong>
        <p>{gameTickets > 0 ? '可以玩一次“接住小星星”。' : '再获得几颗小星星，就能玩小游戏啦！'}</p>
      </div>
      {gameTickets > 0 && <button type="button" className="warm-primary" onClick={handleOpenStarGame}>玩一次接住小星星</button>}
      <button type="button" className="testing-button" onClick={handleAddKindergartenTestStars}>
        仅测试：增加 5 颗星
      </button>
    </div>
  )

  const renderKindergartenHome = () => (
    <section className="kindergarten-shell" aria-labelledby="kindergarten-title">
      <div className="kindergarten-hero kindergarten-teacher-hero">
        <button type="button" className="secondary-button" onClick={() => setView('home')}>返回首页</button>
        <div>
          <p className="stage">幼儿园启蒙</p>
          <h1 id="kindergarten-title">豆豆老师陪你玩一会儿</h1>
        </div>
        <div className="kindergarten-score">
          <span>答对 {kindergartenCorrect} 次</span>
          <span>小星星 {kindergartenStars} 颗</span>
          <span>小游戏机会 {gameTickets} 次</span>
        </div>
      </div>

      {renderSpeechControls()}

      {!kindergartenLevel && (
        <>
          {renderDoudouTeacher({ mood: 'happy', bubble: '先选年龄阶段，再选学习内容。' })}
          <NextStepHint text="下一步：先选年龄阶段" mood="curious" onSpeak={handleSpeak} />
          <div className="level-card-grid">
            {Object.entries(kindergartenLevelInfo).map(([level, info]) => (
              <button type="button" className="level-card" onClick={() => handleSelectKindergartenLevel(level)} key={level}>
                <span aria-hidden="true">{info.emoji}</span>
                <strong>{info.label}</strong>
                <small>{info.subtitle}</small>
                <small>适合当前阶段小朋友</small>
              </button>
            ))}
          </div>
        </>
      )}

      {kindergartenLevel && (
        <>
          <div className="section-header">
            <div>
              <p className="stage">{kindergartenLevelInfo[kindergartenLevel].emoji} 当前阶段</p>
              <h2>{kindergartenLevelInfo[kindergartenLevel].label}</h2>
              <p>{kindergartenLevelInfo[kindergartenLevel].subtitle}</p>
            </div>
            <button type="button" className="secondary-button" onClick={() => setKindergartenLevel(null)}>重新选阶段</button>
          </div>
          {renderDoudouTeacher({ mood: 'happy', bubble: '今天我们一起玩什么？选一个小任务吧！' })}
          <NextStepHint text="下一步：选想玩的内容" mood="happy" onSpeak={handleSpeak} />
          <div className="kindergarten-mode-grid">
            {Object.entries(kindergartenModeInfo).map(([mode, info]) => (
              <button type="button" className={`kindergarten-mode-card dialogue-entry ${mode}`} onClick={() => handleChooseKindergartenMode(mode)} key={mode}>
                <span aria-hidden="true">{info.emoji}</span>
                <strong>{info.title}</strong>
                <small>{info.subtitle}</small>
                <small>{info.description}</small>
              </button>
            ))}
          </div>
        </>
      )}

      {renderKindergartenRewardPanel()}
    </section>
  )

  const renderMiniLesson = (activity) => {
    if (!showMiniLesson || !activity?.miniLesson?.length) return null
    return (
      <AnimatedLesson
        title="豆豆老师动画讲解"
        lessonSteps={activity.miniLesson}
        stepIndex={miniLessonStep}
        onStepChange={setMiniLessonStep}
        onClose={() => {
          setShowMiniLesson(false)
          setMiniLessonStep(0)
        }}
        autoReadEnabled={autoReadEnabled}
        onSpeak={handleSpeak}
      />
    )
  }

  const renderKindergartenActivity = () => {
    const activity = currentKindergartenActivity
    const modeInfo = kindergartenModeInfo[kindergartenMode]
    const levelInfo = kindergartenLevelInfo[kindergartenLevel]
    const kindergartenList = kindergartenActivities[kindergartenLevel]?.[kindergartenMode] || []
    if (!activity || !modeInfo || !levelInfo) return renderKindergartenHome()

    return (
      <section className="kindergarten-shell" aria-labelledby="kindergarten-activity-title">
        <div className="kindergarten-activity-header">
          <button type="button" className="secondary-button" onClick={() => setView('kindergartenHome')}>返回启蒙选择</button>
          <div>
            <p className="stage">{levelInfo.label} · {modeInfo.title}</p>
            <p className="breadcrumb-line">幼儿园启蒙 / {levelInfo.label} / {modeInfo.title}</p>
            <p className="series-line">启蒙小关卡：第 {kindergartenIndex + 1}/{kindergartenList.length} 关</p>
            <h1 id="kindergarten-activity-title">{activity.prompt} <ReadButton text={activity.prompt} /></h1>
          </div>
          <div className="kindergarten-score compact"><span>⭐ {kindergartenStars}</span></div>
        </div>

        {renderSpeechControls()}

        <div className="kindergarten-activity-card">
          {kindergartenStep === 'reward' && (
            <div className="celebration-overlay" aria-hidden="true">
              <span className="star-pop one">⭐</span>
              <span className="star-pop two">🌟</span>
              <span className="star-pop three">✨</span>
            </div>
          )}

          <DoudouMascot
            mood={kindergartenStep === 'reward' ? 'celebrating' : mascotMood}
            speech={kindergartenFeedback?.companionLine || '我陪你一起看图，先选一个答案。'}
            onSpeak={() => handleSpeak(kindergartenFeedback?.companionLine || '我陪你一起看图，先选一个答案。')}
          />
          {kindergartenStep === 'answer' && <NextStepHint text="下一步：点一个答案" mood="curious" onSpeak={handleSpeak} />}
          {kindergartenStep === 'explain' && <NextStepHint text="下一步：说说为什么" mood="happy" onSpeak={handleSpeak} />}
          {kindergartenStep === 'transfer' && <NextStepHint text="下一步：换一题试试" mood="thinking" onSpeak={handleSpeak} />}
          {kindergartenStep === 'reward' && <NextStepHint text="下一步：领取小星星" mood="celebrating" onSpeak={handleSpeak} />}

          <div className="kindergarten-visual" aria-hidden="true">{activity.visual}</div>
          <button type="button" className="secondary-button" onClick={() => { setShowMiniLesson(true); setMiniLessonStep(0) }}>
            看动画讲解
          </button>
          {renderMiniLesson(activity)}

          <div className="kindergarten-step-pill">
            {kindergartenStep === 'answer' && '第一步：看图点答案'}
            {kindergartenStep === 'explain' && '第二步：告诉豆豆为什么'}
            {kindergartenStep === 'restate' && '第三步：听豆豆复述'}
            {kindergartenStep === 'transfer' && '第四步：换一换试试看'}
            {kindergartenStep === 'reward' && '完成：领取小星星'}
          </div>

          {kindergartenStep === 'answer' && (
            <div className="kindergarten-options">
              {activity.options.map((option) => (
                <button
                  type="button"
                  className={[
                    'kindergarten-option',
                    kindergartenFeedback?.selected === option ? 'selected' : '',
                    kindergartenFeedback?.correct && option === activity.answer ? 'correct-choice' : '',
                  ].join(' ').trim()}
                  onClick={() => handleKindergartenAnswer(option)}
                  key={option}
                >
                  {option} <ReadButton text={option} />
                </button>
              ))}
            </div>
          )}

          {kindergartenFeedback && kindergartenStep === 'answer' && (
            <div className={kindergartenFeedback.correct ? 'kindergarten-feedback-card correct' : 'kindergarten-feedback-card'}>
              <span aria-hidden="true">{kindergartenFeedback.correct ? '🎉' : '💛'}</span>
              <div>
                <strong>{kindergartenFeedback.correct ? '答对啦！' : '再试一次'}</strong>
                <p>{kindergartenFeedback.message} <ReadButton text={kindergartenFeedback.message} /></p>
              </div>
            </div>
          )}

          {kindergartenStep === 'explain' && (
            <div className="kindergarten-feynman-panel">
              <h2>豆豆老师的小问题 <ReadButton text={activity.feynmanQuestion} /></h2>
              <p>{activity.feynmanQuestion}</p>
              <div className="kindergarten-options">
                {activity.explanationOptions.map((option) => (
                  <button
                    type="button"
                    className={[
                      'kindergarten-option',
                      kindergartenExplanationFeedback?.selected === option ? 'selected' : '',
                      kindergartenExplanationFeedback?.correct && option === activity.explanationAnswer ? 'correct-choice' : '',
                    ].join(' ').trim()}
                    onClick={() => handleKindergartenExplanation(option)}
                    key={option}
                  >
                    {option} <ReadButton text={option} />
                  </button>
                ))}
              </div>
              {kindergartenExplanationFeedback && (
                <p className={kindergartenExplanationFeedback.correct ? 'result success' : 'result error'}>
                  {kindergartenExplanationFeedback.message} <ReadButton text={kindergartenExplanationFeedback.message} />
                </p>
              )}
            </div>
          )}

          {kindergartenStep === 'restate' && (
            <div className="kindergarten-feedback-card correct">
              <span aria-hidden="true">🧒</span>
              <div>
                <strong>豆豆听懂啦！</strong>
                <p>{activity.doudouRestate} <ReadButton text={activity.doudouRestate} /></p>
              </div>
              <button type="button" className="kindergarten-next ready" onClick={() => setKindergartenStep('transfer')}>去换一换</button>
            </div>
          )}

          {kindergartenStep === 'transfer' && (
            <div className="kindergarten-feynman-panel transfer-panel">
              <h2>换一换小问题 <ReadButton text={activity.transferQuestion} /></h2>
              <p>{activity.transferQuestion}</p>
              <div className="kindergarten-options">
                {activity.transferOptions.map((option) => (
                  <button
                    type="button"
                    className={[
                      'kindergarten-option',
                      kindergartenTransferFeedback?.selected === option ? 'selected' : '',
                      kindergartenTransferFeedback?.correct && option === activity.transferAnswer ? 'correct-choice' : '',
                    ].join(' ').trim()}
                    onClick={() => handleKindergartenTransfer(option)}
                    key={option}
                  >
                    {option} <ReadButton text={option} />
                  </button>
                ))}
              </div>
              {kindergartenTransferFeedback && (
                <p className={kindergartenTransferFeedback.correct ? 'result success' : 'result error'}>
                  {kindergartenTransferFeedback.message} <ReadButton text={kindergartenTransferFeedback.message} />
                </p>
              )}
              {kindergartenTransferFeedback?.correct && (
                <button type="button" className="kindergarten-next ready" onClick={handleClaimKindergartenReward}>领取小星星</button>
              )}
            </div>
          )}

          {kindergartenStep === 'reward' && (
            <div className="kindergarten-feedback-card correct">
              <span aria-hidden="true">⭐</span>
              <div>
                <strong>你教会豆豆啦！</strong>
                <p>你得到一颗小星星。<ReadButton text="你教会豆豆啦！你得到一颗小星星。" /></p>
              </div>
              <button type="button" className="secondary-button" onClick={() => { setShowMiniLesson(true); setMiniLessonStep(0) }}>再看一遍动画</button>
            </div>
          )}

          <button type="button" className={kindergartenStep === 'reward' ? 'kindergarten-next ready' : 'kindergarten-next'} onClick={handleNextKindergartenActivity} disabled={kindergartenStep !== 'reward'}>
            下一题
          </button>
        </div>
        {renderKindergartenRewardPanel()}
      </section>
    )
  }

  const renderKindergartenStarGame = () => (
    <section className="kindergarten-shell star-game-shell" aria-labelledby="star-game-title">
      <div className="kindergarten-hero star-game-header">
        <button type="button" className="secondary-button" onClick={() => setView('kindergartenHome')}>返回启蒙选择</button>
        <p className="stage">星星小游戏</p>
        <h1 id="star-game-title">接住小星星</h1>
        <small>Catch the Star</small>
        <p>拖动小篮子接住星星，看到炸弹要躲开。</p>
      </div>
      <div className="star-game-card">
        {renderDoudouTeacher({
          compact: true,
          mood: gameResult === 'bomb' ? 'thinking' : gameResult === 'win' ? 'happy' : 'curious',
          bubble: starGameFeedback || '准备好了吗？小星星马上要落下来啦。',
        })}
        <div className="star-game-scoreboard">
          <div><span>剩余时间</span><strong>{gameTimeLeft} 秒</strong></div>
          <div className={scorePop ? 'score-pop active' : 'score-pop'}><span>接到星星</span><strong>{gameScore} 颗</strong></div>
        </div>
        <div
          className={['falling-star-stage', isDraggingBasket ? 'dragging' : '', gameEndedByBomb ? 'shake' : ''].join(' ').trim()}
          ref={gameStageRef}
          onPointerDown={handleBasketPointerDown}
          onPointerMove={handleBasketPointerMove}
          onPointerUp={handleBasketPointerUp}
          onPointerLeave={handleBasketPointerUp}
        >
          <div className="star-lanes" aria-hidden="true">
            <span>拖动小篮子</span>
            <span>接住星星</span>
            <span>躲开炸弹</span>
          </div>
          {fallingStars.map((star) => (
            <div className={`falling-star ${star.type} running`} style={{ left: `${star.x}%` }} key={star.id}>
              {star.type === 'bomb' ? '💣' : '🌟'}
            </div>
          ))}
          {explosion && (
            <div className="bomb-explosion" style={{ left: `${explosion.x}%`, top: `${explosion.y}%` }} aria-hidden="true">
              <span>💥</span>
              <small>砰！</small>
            </div>
          )}
          <div className={['catch-basket drag-basket', scorePop ? 'caught' : '', gameEndedByBomb ? 'basket-hit' : ''].join(' ').trim()} style={{ left: `${basketX}%` }}>
            🧺
          </div>
        </div>
        <p className="drag-game-hint">{gameRunning ? '按住游戏区拖动小篮子，接星星，躲炸弹。' : '准备好后进入下一局。'}</p>
        {starGameFeedback && <p className={gameResult === 'win' ? 'star-game-feedback success' : 'star-game-feedback'}>{starGameFeedback}</p>}
        {starGameCompleted && (
          <div className={gameResult === 'bomb' ? 'game-finish-card game-bomb-card' : 'game-finish-card'}>
            {gameResult === 'bomb' && <div className="bomb-card-icon" aria-hidden="true">💥</div>}
            <strong>本轮得分：{gameScore} 颗星星</strong>
            <p>回到启蒙任务继续答题，每 5 颗星星还能再解锁一次小游戏。</p>
          </div>
        )}
        {starGameCompleted && (
          <div className="star-game-actions">
            <button type="button" className="warm-primary" onClick={startStarGameRound} disabled={gameTickets <= 0}>再玩一次</button>
            <button type="button" className="secondary-button" onClick={() => setView('kindergartenHome')}>回到启蒙任务</button>
          </div>
        )}
      </div>
    </section>
  )

  const renderRuleStemTab = () => {
    const subjectInfo = advancedSubjectInfo[advancedSubject]
    const levelInfo = advancedStemLevelInfo[advancedLevel]
    return (
      <section className="stem-tab-panel science-loop-panel" aria-labelledby={`${advancedSubject}-title`}>
        <div className="section-header">
          <div>
            <p className="stage">{levelInfo.label} · {subjectInfo.label}</p>
            <h2 id={`${advancedSubject}-title`}>{subjectInfo.title}</h2>
            <small>{subjectInfo.english}</small>
            <p>{subjectInfo.description}</p>
          </div>
          {scienceSelectedActivity && <button type="button" className="secondary-button" onClick={resetScienceLoop}>返回关卡列表</button>}
        </div>

        {!scienceSelectedActivity && (
          <>
            <NextStepHint text="下一步：选一个关卡" mood="curious" onSpeak={handleSpeak} />
            <div className="science-grid">
              {currentStemActivities.map((activity, index) => (
                <article className="science-card science-level-card" key={activity.id}>
                  <span className="science-icon" aria-hidden="true">{activity.icon}</span>
                  <p className="stage">{activity.topic} · 第 {index + 1}/{currentStemActivities.length} 关</p>
                  <h3>{activity.levelTitle}</h3>
                  <p>{activity.scene} <ReadButton text={activity.scene} /></p>
                  <div className="task-meta">{activity.feynmanFocus.map((item) => <span key={item}>{item}</span>)}</div>
                  <p className="encourage-text">可以看动画，再讲给豆豆听。</p>
                  {completedScienceIds.includes(activity.id) && <p className="completed-badge">豆豆已经学过这一关</p>}
                  <button type="button" className="warm-primary" onClick={() => handleOpenScienceLevel(activity)}>进入这一关</button>
                </article>
              ))}
            </div>
          </>
        )}

        {scienceSelectedActivity && (
          <article className="science-detail-card">
            <div className="science-detail-header">
              <span className="science-icon" aria-hidden="true">{scienceSelectedActivity.icon}</span>
              <div>
                <p className="breadcrumb-line">学进阶数理 / {levelInfo.label} / {subjectInfo.title}</p>
                <p className="stage">{scienceSelectedActivity.topic}</p>
                <h3>{scienceSelectedActivity.levelTitle}</h3>
                <p>{scienceSelectedActivity.scene} <ReadButton text={scienceSelectedActivity.scene} /></p>
              </div>
            </div>
            <DoudouMascot
              mood={scienceStage === 'summary' ? 'celebrating' : mascotMood}
              speech={scienceDoudouReply || '先看动画，再选答案，讲清楚原因后，我们再换一个场景试试。'}
              onSpeak={() => handleSpeak(scienceDoudouReply || '先看动画，再选答案，讲清楚原因后，我们再换一个场景试试。')}
            />
            <button type="button" className="secondary-button" onClick={() => { setShowScienceLesson(true); setScienceLessonStep(0) }}>
              看动画讲解
            </button>
            {showScienceLesson && (
              <AnimatedLesson
                title={`${scienceSelectedActivity.topic}动画讲解`}
                lessonSteps={scienceSelectedActivity.miniLesson}
                stepIndex={scienceLessonStep}
                onStepChange={setScienceLessonStep}
                onClose={() => {
                  setShowScienceLesson(false)
                  setScienceLessonStep(0)
                }}
                autoReadEnabled={autoReadEnabled}
                onSpeak={handleSpeak}
              />
            )}
            <div className="misconception-box">
              <h4>豆豆有点想不明白 <ReadButton text={scienceSelectedActivity.doudouMisconception} /></h4>
              <p>{scienceSelectedActivity.doudouMisconception}</p>
            </div>
            <div className="science-choice-card">
              {scienceStage === 'choice' && <NextStepHint text="下一步：点一个答案" mood="curious" onSpeak={handleSpeak} />}
              <h4>{scienceSelectedActivity.question} <ReadButton text={scienceSelectedActivity.question} /></h4>
              <div className="science-options">
                {scienceSelectedActivity.options.map((option) => (
                  <button
                    type="button"
                    className={[
                      'science-option',
                      scienceFeedback?.correct && option === scienceSelectedActivity.answer ? 'correct-choice' : '',
                      scienceFeedback?.selected === option && scienceFeedback.correct === false ? 'wrong-choice' : '',
                    ].join(' ').trim()}
                    onClick={() => handleScienceAnswer(scienceSelectedActivity, option)}
                    disabled={scienceStage !== 'choice'}
                    key={option}
                  >
                    {option} <ReadButton text={option} />
                  </button>
                ))}
              </div>
              {scienceFeedback && <p className={scienceFeedback.correct ? 'result success' : 'result error'}>{scienceFeedback.message}</p>}
            </div>
            {scienceStage === 'explain' && (
              <div className="chat-input-area">
                <NextStepHint text="下一步：说说为什么" mood="happy" onSpeak={handleSpeak} />
                <h4>讲给豆豆听 <ReadButton text={scienceSelectedActivity.explainPrompt} /></h4>
                <p>{scienceSelectedActivity.explainPrompt}</p>
                <textarea value={scienceExplanation} onChange={(event) => setScienceExplanation(event.target.value)} placeholder="用一句自己的话告诉豆豆为什么……" rows="4" />
                <button type="button" className="send-button" onClick={handleScienceExplain}>讲给豆豆听</button>
              </div>
            )}
            {scienceDoudouReply && (
              <div className="message ai_student science-reply">
                <strong>豆豆 <ReadButton text={scienceDoudouReply} /></strong>
                <p>{scienceDoudouReply}</p>
              </div>
            )}
            {scienceStage === 'restate' && (
              <div className="chat-actions">
                <button type="button" className="warm-primary" onClick={handleCompleteScienceLoop}>去换一换</button>
                <button type="button" className="secondary-button" onClick={() => setScienceStage('explain')}>我再讲一次</button>
              </div>
            )}
            {scienceStage === 'transfer' && (
              <div className="science-choice-card transfer-panel">
                <NextStepHint text="下一步：换一题试试" mood="thinking" onSpeak={handleSpeak} />
                <h4>换一换应用 <ReadButton text={scienceSelectedActivity.transferQuestion} /></h4>
                <p>{scienceSelectedActivity.transferQuestion}</p>
                <div className="science-options">
                  {scienceSelectedActivity.transferOptions.map((option) => (
                    <button
                      type="button"
                      className={[
                        'science-option',
                        scienceTransferFeedback?.selected === option ? 'selected' : '',
                        scienceTransferFeedback?.correct && option === scienceSelectedActivity.transferAnswer ? 'correct-choice' : '',
                      ].join(' ').trim()}
                      onClick={() => handleScienceTransfer(option)}
                      key={option}
                    >
                      {option} <ReadButton text={option} />
                    </button>
                  ))}
                </div>
                {scienceTransferFeedback && (
                  <p className={scienceTransferFeedback.correct ? 'result success' : 'result error'}>
                    {scienceTransferFeedback.message} <ReadButton text={scienceTransferFeedback.message} />
                  </p>
                )}
              </div>
            )}
            {scienceSummary && (
              <div className="report-block mastered">
                <h3>{scienceSummary.title} <ReadButton text={`${scienceSummary.title}。${scienceSummary.points.join('。')}`} /></h3>
                <ul>{scienceSummary.points.map((point) => <li key={point}>{point}</li>)}</ul>
                <button type="button" className="secondary-button" onClick={resetScienceLoop}>选择下一关</button>
              </div>
            )}
          </article>
        )}
      </section>
    )
  }

  const renderMathStemTab = () => {
    if (advancedLevel !== 'grade2') return renderRuleStemTab()
    return (
      <section className="stem-tab-panel" aria-labelledby="math-thinking-title">
        <div className="section-header">
          <div>
            <p className="stage">小学二年级 · 数学</p>
            <h2 id="math-thinking-title">数学思维</h2>
            <small>Mathematical Thinking</small>
            <p>选择一道数学关卡，把题目背后的思路讲给豆豆听。</p>
          </div>
          <button type="button" className="secondary-button" onClick={loadMathTasks} disabled={taskLoading}>
            {taskLoading ? '加载中...' : '刷新数学关卡'}
          </button>
        </div>
        <div className="progress-card">
          <strong>数学进度：已完成 {completedTaskIds.length} / {tasks.length || 8} 关</strong>
          <span>小老师星星：{stars}</span>
          {modes[0] && <span>{modes[0].name}</span>}
        </div>
        {taskLoading && <p className="loading-text">正在加载数学关卡...</p>}
        {taskError && <p className="result error">{taskError}</p>}
        <NextStepHint text="下一步：选一个关卡" mood="curious" onSpeak={handleSpeak} />
        <div className="task-grid">
          {tasks.map((task, index) => (
            <article className="task-card" key={task.id}>
              <div className="task-meta">
                <span>第 {index + 1} 关</span>
                <span>{getMathSeriesMeta(index).title} {getMathSeriesMeta(index).step}/{getMathSeriesMeta(index).total}</span>
                <span>{task.knowledge_point}</span>
                <span>{task.difficulty}</span>
              </div>
              <h3>{mathLevelTitles[index] || task.title}</h3>
              <p>{task.question} <ReadButton text={task.question} /></p>
              <p className="encourage-text">支持动画讲解 · 讲题对话 · 小老师报告</p>
              <p className="encourage-text">你能把思路讲给豆豆听吗？</p>
              {completedTaskIds.includes(task.id) && <p className="completed-badge">已教会豆豆</p>}
              <button type="button" className="warm-primary" onClick={() => handleStartTask(task.id)} disabled={taskLoading}>开始讲给豆豆听</button>
            </article>
          ))}
        </div>
      </section>
    )
  }

  const renderAdvancedStemPage = () => {
    const levelInfo = advancedLevel ? advancedStemLevelInfo[advancedLevel] : null
    const subjectInfo = advancedSubject ? advancedSubjectInfo[advancedSubject] : null
    return (
      <section className="advanced-stem-shell" aria-labelledby="advanced-stem-title">
        <div className="stem-hero">
          <button type="button" className="secondary-button" onClick={() => setView('home')}>返回首页</button>
          {renderDoudouTeacher({ compact: true, mood: 'curious', bubble: advancedLevel ? '选好年级啦！现在选一个想挑战的内容。' : '第一步，先选学习阶段。' })}
          <div>
            <p className="stage">学进阶数理</p>
            <h1 id="advanced-stem-title">学进阶数理</h1>
            <small>Advanced STEM Thinking</small>
            <p className="breadcrumb-line">
              我想学数理
              {levelInfo ? ` / ${levelInfo.label}` : ''}
              {subjectInfo ? ` / ${subjectInfo.label}` : ''}
            </p>
            <p>用讲题的方法，学会数学、物理和化学里的思考方式。</p>
          </div>
        </div>

        {renderSpeechControls()}

        {!advancedLevel && (
          <section className="stem-step-panel" aria-labelledby="stem-level-step">
            <div className="section-header compact-section-header">
              <div>
                <p className="stage">第一步</p>
                <h2 id="stem-level-step">选学习阶段</h2>
                <p>先告诉豆豆你现在想挑战哪个阶段。</p>
              </div>
            </div>
            <NextStepHint text="下一步：选学习年级" mood="curious" onSpeak={handleSpeak} />
            <div className="level-card-grid stem-level-grid">
              {Object.entries(advancedStemLevelInfo).map(([level, info]) => (
                <button type="button" className="level-card stem-step-card" onClick={() => handleSelectAdvancedLevel(level)} key={level}>
                  <span aria-hidden="true">{info.emoji}</span>
                  <strong>{info.label}</strong>
                  <small>{info.subtitle}</small>
                </button>
              ))}
            </div>
          </section>
        )}

        {advancedLevel && !advancedSubject && (
          <section className="stem-step-panel" aria-labelledby="stem-subject-step">
            <div className="section-header compact-section-header">
              <div>
                <p className="stage">第二步 · {levelInfo.emoji} {levelInfo.label}</p>
                <h2 id="stem-subject-step">选想挑战的内容</h2>
                <p>{levelInfo.subtitle}</p>
              </div>
              <button type="button" className="secondary-button" onClick={() => { setAdvancedLevel(null); setAdvancedSubject(null); resetScienceLoop() }}>重新选年级</button>
            </div>
            <NextStepHint text="下一步：选数学、物理或化学" mood="happy" onSpeak={handleSpeak} />
            <div className="stem-subject-grid" role="tablist" aria-label="数理学科">
              {Object.entries(advancedSubjectInfo).map(([id, info]) => (
                <button type="button" className={`stem-subject-card ${id}`} onClick={() => handleSelectAdvancedSubject(id)} key={id}>
                  <span aria-hidden="true">{id === 'math' ? '🧮' : id === 'physics' ? '🧲' : '🧪'}</span>
                  <strong>{info.label}</strong>
                  <small>{info.english}</small>
                  <small>{info.description}</small>
                </button>
              ))}
            </div>
          </section>
        )}

        {advancedLevel && advancedSubject && (
          <section className="stem-step-panel" aria-labelledby="stem-task-step">
            <div className="section-header compact-section-header">
              <div>
                <p className="stage">第三步 · {levelInfo.label} / {subjectInfo.label}</p>
                <h2 id="stem-task-step">选一个关卡</h2>
                <p>{subjectInfo.description}</p>
              </div>
              <div className="stem-back-actions">
                <button type="button" className="secondary-button" onClick={() => { setAdvancedSubject(null); resetScienceLoop() }}>重新选学科</button>
                <button type="button" className="secondary-button" onClick={() => { setAdvancedLevel(null); setAdvancedSubject(null); resetScienceLoop() }}>重新选年级</button>
              </div>
            </div>
            {advancedSubject === 'math' ? renderMathStemTab() : renderRuleStemTab()}
          </section>
        )}
      </section>
    )
  }

  const renderUnderstandingProgress = () => {
    const activeCount = Object.values(conceptState || {}).filter(Boolean).length
    const progressPercent = Math.min(Math.round((activeCount / 4) * 100), 100)
    return (
      <article className="feynman-card">
        <div className="feynman-heading">
          <div>
            <h3>豆豆听懂进度</h3>
            <p>讲得越清楚，豆豆越容易学会。</p>
          </div>
          <strong>{progressPercent}%</strong>
        </div>
        <div className="feynman-track">
          <div className="feynman-fill" style={{ width: `${Math.min(progressPercent, 100)}%` }} />
        </div>
        <p className="progress-helper">豆豆正在学：{getCurrentLearningGoal()}</p>
      </article>
    )
  }

  const renderTaskCard = () => (
    <section className="task-section" aria-labelledby="task-card-title">
      <div className="section-header lesson-header">
        <div>
          <p className="stage">小学二年级 · 数学思维</p>
          <h2 id="task-card-title">{selectedTask.title}</h2>
          <small>STEM Little Classroom · Mathematical Thinking</small>
          <p>探索题目背后的数学思路，再讲给豆豆听。</p>
        </div>
        <button type="button" className="secondary-button" onClick={handleBackToTasks}>返回数学关卡</button>
      </div>

      {renderSpeechControls()}

      <section className="lesson-layout">
        <aside className="lesson-side">
          {renderDoudouTeacher({
            compact: true,
            mood: chatStage === 'complete' ? 'happy' : 'curious',
            bubble: chatStage === 'complete' ? '豆豆老师：我学会啦！谢谢你讲给我听。' : '豆豆老师：我有点不懂，正在认真听你讲。',
          })}
          <article className="detail-card">
            <div className="task-meta">
              <span>{selectedTask.knowledge_point}</span>
              <span>{selectedTask.difficulty}</span>
            </div>
            <h3>今天的题目 <ReadButton text={selectedTask.question} /></h3>
            <p className="question-text">{selectedTask.question}</p>
            <button type="button" className="secondary-button" onClick={() => { setShowMathLesson(true); setMathLessonStep(0) }}>
              看动画讲解
            </button>
            {showMathLesson && (
              <AnimatedLesson
                title="3 盒彩笔动画讲解"
                lessonSteps={MATH_LEVEL_ONE_ANIMATION}
                stepIndex={mathLessonStep}
                onStepChange={setMathLessonStep}
                onClose={() => {
                  setShowMathLesson(false)
                  setMathLessonStep(0)
                }}
                autoReadEnabled={autoReadEnabled}
                onSpeak={handleSpeak}
              />
            )}
            <div className="detail-block">
              <h4>讲题目标</h4>
              <p>{selectedTask.teaching_goal}</p>
            </div>
            <div className="misconception-box">
              <h4>豆豆一开始这样想 <ReadButton text={selectedTask.initial_misconception} /></h4>
              <p>{selectedTask.initial_misconception}</p>
            </div>
          </article>
          {renderUnderstandingProgress()}
        </aside>

        <div className="lesson-main">
          <section className="doudou-listening-panel">
            <div>
              <h3>豆豆正在听你讲</h3>
              <p>每次只讲一小步，让豆豆慢慢听懂。</p>
            </div>
            {fallbackNotice && <p className="fallback-notice">{fallbackNotice}</p>}
          </section>

          <section className="chat-panel" aria-labelledby="chat-title">
            {(() => {
              const safeChatProgress = Math.min(Math.max(chatProgress, 0), 100)
              return (
                <>
            <div className="chat-header">
              <div>
                <h3 id="chat-title">讲给豆豆听</h3>
                <p>{getStageLabel()}</p>
              </div>
              <div className="progress-status">{safeChatProgress}%</div>
            </div>
            <div className="progress-track" aria-label="豆豆理解进度">
              <div className="progress-fill" style={{ width: `${safeChatProgress}%` }} />
            </div>
            <p className="learning-goal-note">豆豆理解进度：{safeChatProgress}% · 讲清楚一点，豆豆就更容易学会。</p>
                </>
              )
            })()}

            <div className="message-list">
              {chatMessages.map((message, index) => (
                <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
                  <strong>{message.role === 'ai_student' ? '豆豆' : '你'} {message.role === 'ai_student' && <ReadButton text={message.content} />}</strong>
                  <p>{message.content}</p>
                </div>
              ))}
              {chatLoading && renderThinkingBubble()}
            </div>

            {chatStage !== 'complete' && (
              <div className="chat-input-area">
                <textarea value={chatInput} onChange={(event) => setChatInput(event.target.value)} placeholder="把你的讲题思路说给豆豆听吧……" rows="4" disabled={chatLoading} />
                <div className="chat-input-actions">
                  {speechInputSupported ? (
                    <button type="button" className={isListening ? 'voice-button listening' : 'voice-button'} onClick={handleStartSpeechInput} disabled={chatLoading}>
                      {isListening ? '正在听你说……' : '🎤 说给豆豆听'}
                    </button>
                  ) : (
                    <span className="speech-fallback">当前浏览器暂不支持语音输入，可以先用键盘输入。</span>
                  )}
                  <button type="button" className="send-button" onClick={handleSendExplanation} disabled={chatLoading || !chatInput.trim()}>
                    {chatLoading ? '豆豆思考中...' : '讲给豆豆听'}
                  </button>
                </div>
                {speechMessage && <p className="speech-message">{speechMessage}</p>}
              </div>
            )}

            <div className="chat-actions">
              <button type="button" className="warm-primary" onClick={handleCompleteTask} disabled={chatLoading || chatStage === 'complete'}>豆豆学会啦！</button>
              <button type="button" className="secondary-button" onClick={handleTeachAgain} disabled={chatLoading || chatStage === 'complete'}>我再教你一次</button>
            </div>

            {chatStage === 'complete' && <p className="completion-note">豆豆已经听懂啦！你获得了 1 颗小老师星星。现在可以看看小老师报告。</p>}
            {chatError && <p className="result error">{chatError}</p>}
          </section>
        </div>
      </section>

      {chatStage === 'complete' && (
        <section className="report-actions">
          <button type="button" onClick={handleGenerateReport} disabled={reportLoading}>{reportLoading ? '生成中...' : '生成小老师报告'}</button>
          <button type="button" className="secondary-button" onClick={handleLoadUnclearBook} disabled={unclearLoading}>{unclearLoading ? '加载中...' : '继续练习'}</button>
          <button type="button" className="secondary-button" onClick={handleClearUnclearBook} disabled={unclearLoading}>清空练习记录</button>
        </section>
      )}

      {renderReportAndRecommendation()}
      {renderTaskDebugPanel()}
    </section>
  )

  const renderReportAndRecommendation = () => (
    <>
      {reportError && <p className="result error">{reportError}</p>}
      {showReport && report && (
        <section className="report-panel" aria-labelledby="report-title">
          <div className="section-header">
            <div>
              <h2 id="report-title">🎉 小老师报告 <ReadButton text={`小老师报告。讲解指数 ${report.feynman_score}。${(report.mastered_points || []).join('。')}`} /></h2>
              <p>{report.title} · {report.knowledge_point}</p>
            </div>
            <div className="score-card"><span>讲解指数</span><strong>{report.feynman_score}</strong></div>
          </div>
          <div className="dimension-grid">
            <div><span>答案正确性</span><strong>{report.dimensions.answer_correctness}</strong></div>
            <div><span>概念解释力</span><strong>{report.dimensions.concept_explanation}</strong></div>
            <div><span>误区纠正力</span><strong>{report.dimensions.misconception_correction}</strong></div>
            <div><span>迁移表达力</span><strong>{report.dimensions.transfer_ability}</strong></div>
            <div><span>表达清晰度</span><strong>{report.dimensions.expression_clarity}</strong></div>
          </div>
          <div className="report-columns">
            <div className="report-block mastered">
              <h3>豆豆已经听懂了这些</h3>
              <ul>{(report.mastered_points || []).map((point) => <li key={point}>{point}</li>)}</ul>
            </div>
            <div className="report-block unclear">
              <h3>下次还可以讲得更清楚</h3>
              <ul>{(report.unclear_points || []).map((point) => <li key={point}>{point}</li>)}</ul>
            </div>
          </div>
          <div className="report-block">
            <h3>下一个小任务</h3>
            <p>{report.next_suggestion}</p>
          </div>
          <details className="report-block parent-summary">
            <summary>给家长看的学习小结</summary>
            <p>{report.parent_summary}</p>
          </details>
          <div className="recommendation-actions">
            <NextStepHint text="下一步：推荐下一关" mood="happy" onSpeak={handleSpeak} />
            <button type="button" className="warm-primary" onClick={handleRecommendNextTask} disabled={recommendationLoading}>{recommendationLoading ? '推荐中...' : '推荐下一关'}</button>
          </div>
        </section>
      )}

      {recommendationError && <p className="result error">{recommendationError}</p>}
      {recommendation && (
        <section className="recommendation-panel" aria-labelledby="recommendation-title">
          <div className="section-header">
            <div>
              <h2 id="recommendation-title">推荐下一关：{recommendation.task.title}</h2>
              <p>{recommendation.task.knowledge_point} · {recommendation.task.difficulty}</p>
            </div>
            <button type="button" className="warm-primary" onClick={handleStartRecommendedTask}>开始下一关</button>
          </div>
          <p className="question-text">{recommendation.task.question} <ReadButton text={recommendation.task.question} /></p>
          <div className="report-block">
            <h3>为什么推荐这一关</h3>
            <p>{recommendation.reason}</p>
          </div>
          <div className="report-block mastered">
            <h3>下一关讲题重点</h3>
            <ul>{(recommendation.focus || []).map((item) => <li key={item}>{item}</li>)}</ul>
          </div>
        </section>
      )}

      {unclearError && <p className="result error">{unclearError}</p>}
      {showUnclearBook && (
        <section className="unclear-panel" aria-labelledby="unclear-title">
          <div className="section-header">
            <div>
              <h2 id="unclear-title">🌱 继续练习</h2>
              <p>这些地方豆豆还想再听你讲一讲。</p>
            </div>
            <button type="button" className="secondary-button" onClick={() => setShowUnclearBook(false)}>先收起来</button>
          </div>
          {unclearBook.length === 0 ? (
            <p className="empty-note">这里还是空的。完成一次讲题报告后，会出现新的练习小目标。</p>
          ) : (
            <div className="unclear-list">
              {unclearBook.map((item) => (
                <article className="unclear-item" key={item.id}>
                  <h3>{item.title}</h3>
                  <p><strong>知识点：</strong>{item.knowledge_point}</p>
                  <p><strong>想再练：</strong>{item.reason} <ReadButton text={item.reason} /></p>
                  <p><strong>建议：</strong>{item.suggestion}</p>
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </>
  )

  const renderTaskDebugPanel = () => (
    <section className="debug-panel" aria-labelledby="task-debug-title">
      <button type="button" className="debug-toggle" onClick={() => setShowDebugPanel((open) => !open)}>
        {showDebugPanel ? '收起开发调试' : '开发调试'}
      </button>
      {showDebugPanel && (
        <div className="debug-content">
          <div className="section-header">
            <div>
              <h2 id="task-debug-title">最近一次 DeepSeek 调用链</h2>
              <p>这些信息只用于本地调试，儿童主界面不会展示。</p>
            </div>
            <div className="debug-mode-pill">Smart Doudou Trace</div>
          </div>
          {!lastChatMeta && <p className="empty-note">发送一次讲解后，这里会显示 DeepSeek 原始回复和最终展示来源。</p>}
          {lastChatMeta && (
            <div className="debug-tip">
              <strong>最近一次豆豆回复</strong>
              <p>status={lastChatMeta.status || '-'}；retry_used={String(lastChatMeta.retryUsed)}；quality={lastChatMeta.debug?.quality || '-'}；next_stage={lastChatMeta.debug?.next_stage || '-'}；goal_type={lastChatMeta.goalType || '-'}</p>
              {lastChatMeta.goalText && <p>goal_text：{lastChatMeta.goalText}</p>}
              {lastChatMeta.llmTrace && (
                <div className="llm-trace-box">
                  <div className={lastChatMeta.llmTrace.used_llm ? 'llm-call-status called' : 'llm-call-status not-called'}>
                    <strong>{lastChatMeta.llmTrace.used_llm ? 'DeepSeek called' : 'DeepSeek not called, using rule guidance'}</strong>
                    <span>Final reply source: {lastChatMeta.llmTrace.final_reply_source || '-'}</span>
                  </div>
                  <div className="debug-grid">
                    <div><span>final_reply_source</span><strong>{lastChatMeta.llmTrace.final_reply_source || '-'}</strong></div>
                    <div><span>used_llm</span><strong>{String(Boolean(lastChatMeta.llmTrace.used_llm))}</strong></div>
                    <div><span>prompt_variant</span><strong>{lastChatMeta.llmTrace.prompt_variant || '-'}</strong></div>
                    <div><span>model_name</span><strong>{lastChatMeta.llmTrace.model_name || '-'}</strong></div>
                    <div><span>used_history</span><strong>{String(Boolean(lastChatMeta.llmTrace.used_history))}</strong></div>
                    <div><span>history_turns_used</span><strong>{lastChatMeta.llmTrace.history_turns_used ?? '-'}</strong></div>
                  </div>
                  <p><strong>llm_raw_reply：</strong>{summarizeText(lastChatMeta.llmTrace.llm_raw_reply || '无', 240)}</p>
                  <p><strong>Final displayed reply：</strong>{summarizeText(lastChatMeta.finalReply || '无', 240)}</p>
                </div>
              )}
              {lastChatMeta.debug?.concept_state && <pre className="result success">{JSON.stringify(lastChatMeta.debug.concept_state, null, 2)}</pre>}
            </div>
          )}
        </div>
      )}
    </section>
  )

  const renderCoverPage = () => (
    <section className="cover-page" aria-labelledby="cover-title">
      <div className="cover-sky" aria-hidden="true">
        <span className="cover-cloud cloud-one" />
        <span className="cover-cloud cloud-two" />
        <span className="cover-float f-star">⭐</span>
        <span className="cover-float f-rainbow">🌈</span>
        <span className="cover-float f-apple">🍎</span>
        <span className="cover-float f-book">📚</span>
        <span className="cover-float f-bear">🧸</span>
        <span className="cover-float f-butterfly">🦋</span>
        <span className="cover-float f-rocket">🚀</span>
        <span className="cover-float f-spark">✨</span>
      </div>

      <div className="cover-brand">
        <span className="cover-brand-face" aria-hidden="true">😄</span>
        <span>
          <strong>豆豆老师</strong>
          <small>Feynman AI Learning</small>
        </span>
      </div>

      <div className="cover-mascot-zone">
        <div className="cover-speech-card">
          <button type="button" className="cover-sound-button" onClick={handleCoverSpeak} aria-label="朗读豆豆欢迎语">
            🔊
          </button>
          <strong>你好呀～</strong>
          <p>{coverWelcome}</p>
        </div>
        <div className="cover-doudou" aria-label="豆豆老师卡通形象">
          <span className="cover-doudou-ear left" />
          <span className="cover-doudou-ear right" />
          <div className="cover-doudou-head">
            <span className="cover-doudou-eye left" />
            <span className="cover-doudou-eye right" />
            <span className="cover-doudou-brow left" />
            <span className="cover-doudou-brow right" />
            <span className="cover-doudou-muzzle" />
            <span className="cover-doudou-nose" />
            <span className="cover-doudou-mouth" />
            <span className="cover-doudou-cheek left" />
            <span className="cover-doudou-cheek right" />
          </div>
          <div className="cover-doudou-body">
            <span className="cover-doudou-star">⭐</span>
          </div>
          <span className="cover-doudou-hand left" />
          <span className="cover-doudou-hand right" />
          <span className="cover-doudou-foot left" />
          <span className="cover-doudou-foot right" />
        </div>
      </div>

      <div className="cover-copy">
        <p className="cover-kicker">启蒙认知 × 数理思维 × 费曼学习法</p>
        <h1 id="cover-title">豆豆老师</h1>
        <p className="cover-subtitle">
          让孩子用讲给豆豆听的方式，<br />
          真正学懂知识
        </p>
        <div className="cover-feature-row" aria-label="产品亮点">
          <span><b>🎙️</b>好听的声音</span>
          <span><b>▶️</b>有趣的动画</span>
          <span><b>⭐</b>完成任务</span>
          <span><b>🧠</b>讲给豆豆听</span>
        </div>
        <button type="button" className="cover-start-button" onClick={() => setView('home')}>
          点击体验
        </button>
        <small className="cover-age-note">适合 3-8 岁小朋友</small>
      </div>

      <div className="cover-ground" aria-hidden="true">
        <span className="cover-trophy">🏆</span>
        <span className="cover-pinwheel">🌸</span>
        <span className="cover-flower">🌼</span>
      </div>
    </section>
  )

  return (
    <main className={view === 'cover' ? 'app-shell cover-shell' : 'app-shell'}>
      {view !== 'cover' && (
      <header className="top-bar">
        <div className="brand-mark"><span aria-hidden="true">🌟</span><strong>小老师 AI</strong></div>
        <p>幼儿园启蒙 · 学进阶数理 · 本地学习版</p>
      </header>
      )}

      {view === 'cover' && renderCoverPage()}

      {view === 'home' && (
        <>
          <section className="hero-panel home-teacher-hero">
            <div className="home-teacher-stage">
              <p className="stage">本地学习版本</p>
              {renderDoudouTeacher({ mood: 'happy', bubble: '先选一个入口，豆豆陪你一起学！' })}
              <section className="value-guide-panel" aria-labelledby="value-guide-title">
                <div>
                  <p className="stage">费曼学习法</p>
                  <h2 id="value-guide-title">豆豆老师怎么帮你学习？</h2>
                  <p>不是直接告诉答案，而是让孩子讲给豆豆听，真正理解后再进入下一关。</p>
                </div>
                <div className="value-guide-grid">
                  <article><span>👀</span><strong>① 看一看</strong><small>先看动画和题目</small></article>
                  <article><span>🗣️</span><strong>② 讲一讲</strong><small>把想法讲给豆豆</small></article>
                  <article><span>🔁</span><strong>③ 换一换</strong><small>新问题试试看</small></article>
                </div>
              </section>
              <div className="stage-choice-panel home-dialogue-panel" aria-label="学习阶段选择">
                <button type="button" className="stage-choice-card dialogue-entry kindergarten-entry" onClick={handleOpenKindergarten}>
                  <span className="entry-decor entry-rainbow" aria-hidden="true">🌈</span>
                  <span className="entry-decor entry-star" aria-hidden="true">⭐</span>
                  <span className="entry-visual" aria-hidden="true">🌈 🧸 ⭐ 🍎</span>
                  <span className="entry-bubble">点这里，我们先玩简单的！</span>
                  <strong>幼儿园启蒙</strong>
                  <small>认字、单词、加减法</small>
                  <span className="entry-arrow">点这里 ➜</span>
                </button>
                <button type="button" className="stage-choice-card dialogue-entry math-entry" onClick={handleOpenAdvancedStem}>
                  <span className="entry-decor entry-magnifier" aria-hidden="true">🔍</span>
                  <span className="entry-decor entry-planet" aria-hidden="true">🪐</span>
                  <span className="entry-visual" aria-hidden="true">🧮 🔍 🧲 🧪</span>
                  <span className="entry-bubble">点这里，来挑战小小科学家！</span>
                  <strong>我想学数理</strong>
                  <small>数学、物理、化学小挑战</small>
                  <span className="entry-arrow">点这里 ➜</span>
                </button>
              </div>
              <section className="parent-guide-panel">
                <button type="button" className="debug-toggle" onClick={() => setShowParentGuide((open) => !open)}>
                  {showParentGuide ? '收起家长说明' : '给家长看的说明'}
                </button>
                {showParentGuide && (
                  <p>
                    豆豆老师基于费曼学习法：孩子不是只点答案，而是要讲原因、纠正豆豆误区、完成迁移小题。系统会记录孩子答对题数、认识的汉字和学会的知识点。
                  </p>
                )}
              </section>
              {health && <p className="soft-note">后端连接正常，可以开始学习啦。</p>}
            </div>
          </section>
          {renderLearningRecordEntry()}
          {renderLearningRecord()}
          {renderParentLockPanel()}
          {renderHomeDebugPanel()}
        </>
      )}

      {view === 'kindergartenHome' && renderKindergartenHome()}
      {view === 'kindergartenActivity' && renderKindergartenActivity()}
      {view === 'kindergartenGame' && renderKindergartenStarGame()}
      {view === 'advancedStem' && renderAdvancedStemPage()}
      {view === 'taskCard' && selectedTask && renderTaskCard()}
    </main>
  )
}

export default App
