export function isSpeechSynthesisSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window && 'SpeechSynthesisUtterance' in window
}

export function stopSpeaking() {
  if (!isSpeechSynthesisSupported()) return
  window.speechSynthesis.cancel()
}

export function speakText(text, options = {}) {
  if (!isSpeechSynthesisSupported() || !text) {
    options.onError?.()
    return false
  }

  const utterance = new SpeechSynthesisUtterance(String(text))
  utterance.lang = options.lang || 'zh-CN'
  utterance.rate = options.rate || 0.85
  utterance.pitch = options.pitch || 1.1
  utterance.volume = options.volume || 1
  utterance.onstart = () => options.onStart?.()
  utterance.onend = () => options.onEnd?.()
  utterance.onerror = () => options.onError?.()

  window.speechSynthesis.cancel()
  window.speechSynthesis.speak(utterance)
  return true
}
