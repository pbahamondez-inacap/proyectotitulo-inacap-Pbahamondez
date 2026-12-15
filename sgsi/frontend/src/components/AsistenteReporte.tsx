import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { publicTicketsApi } from '../api'
import type { AsistenteMensaje, AsistenteRespuesta, AsistenteSugerencia } from '../types'

interface Props {
  descripcion: string
  onApply: (sugerencia: AsistenteSugerencia) => void
  onSugerencia: (sugerencia: AsistenteSugerencia | null) => void
}

export default function AsistenteReporte({ descripcion, onApply, onSugerencia }: Props) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<AsistenteMensaje[]>([])
  const [last, setLast] = useState<AsistenteRespuesta | null>(null)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [applied, setApplied] = useState(false)
  const logRef = useRef<HTMLDivElement>(null)

  useEffect(() => { logRef.current?.scrollTo({ top: logRef.current.scrollHeight, behavior: 'smooth' }) }, [messages, loading])

  async function ask(history: AsistenteMensaje[]) {
    setLoading(true)
    setError('')
    try {
      const reply = await publicTicketsApi.assistant(descripcion, history)
      setMessages([...history, { rol: 'asistente', contenido: reply.respuesta }])
      setLast(reply)
      setApplied(false)
      if (reply.sugerencia) onSugerencia(reply.sugerencia)
    } catch (err) {
      setMessages(history)
      setError(err instanceof Error ? err.message : 'El asistente no está disponible. Puedes completar el formulario manualmente.')
    } finally {
      setLoading(false)
    }
  }

  function start() {
    setOpen(true)
    if (messages.length === 0) void ask([])
  }

  function send(text: string, answerTo: string | null) {
    const content = text.trim()
    if (!content || loading) return
    setInput('')
    void ask([...messages, { rol: 'usuario', contenido: content, pregunta_id: answerTo }])
  }

  // El asistente vive dentro del formulario de reporte: no puede ser un <form> anidado.
  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key !== 'Enter') return
    event.preventDefault()
    send(input, last?.pregunta_id ?? null)
  }

  function apply() {
    if (!last?.sugerencia) return
    onApply(last.sugerencia)
    setApplied(true)
  }

  if (!open) return (
    <div className="assistant-teaser">
      <span className="assistant-avatar" aria-hidden="true">✦</span>
      <div><strong>¿No sabes qué categoría o severidad elegir?</strong><p>Un asistente puede orientarte con unas preguntas. Tu conversación no se guarda ni te identifica.</p></div>
      <button type="button" className="btn btn-ghost" onClick={start}>Pedir ayuda</button>
    </div>
  )

  const sug = last?.sugerencia
  return (
    <section className="assistant-panel" aria-label="Asistente de apoyo">
      <header className="assistant-head">
        <span className="assistant-avatar" aria-hidden="true">✦</span>
        <div><strong>Asistente de apoyo</strong><small>Orienta la categoría y la severidad. La decisión final es tuya.</small></div>
        <button type="button" className="icon-btn" aria-label="Ocultar asistente" onClick={() => setOpen(false)}>✕</button>
      </header>
      <div className="assistant-log" ref={logRef} aria-live="polite">
        {messages.map((m, i) => <div key={i} className={`assistant-msg ${m.rol}`}>{m.contenido}</div>)}
        {loading && <div className="assistant-msg asistente assistant-typing"><span /><span /><span /></div>}
      </div>
      {sug && <div className="assistant-suggestion">
        <div><span className="detail-label">Sugerencia</span><strong>{sug.categoria_label}</strong><span className={`assistant-sev sev-${sug.severidad}`}>Severidad {sug.severidad_label.toLowerCase()}</span></div>
        {sug.motivos.length > 0 && <ul>{sug.motivos.map((motivo) => <li key={motivo}>{motivo}</li>)}</ul>}
        <button type="button" className="btn btn-primary btn-sm" onClick={apply} disabled={applied}>{applied ? 'Aplicada al formulario ✓' : 'Aplicar al formulario'}</button>
      </div>}
      {last && last.opciones.length > 0 && !loading && <div className="assistant-options">{last.opciones.map((option) => <button type="button" key={option} className="btn btn-ghost btn-sm" onClick={() => send(option, last.pregunta_id)}>{option}</button>)}</div>}
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      <div className="assistant-input">
        <input className="input" value={input} maxLength={1000} onChange={(event) => setInput(event.target.value)} placeholder="Escribe tu respuesta o cuenta más detalles…" aria-label="Mensaje para el asistente" disabled={loading} onKeyDown={onKeyDown} />
        <button type="button" className="btn btn-primary" disabled={loading || !input.trim()} onClick={() => send(input, last?.pregunta_id ?? null)}>Enviar</button>
      </div>
      <small className="assistant-note">No escribas tu nombre, RUT ni contraseñas. Esta orientación es referencial; el equipo de ciberseguridad evaluará el caso.</small>
    </section>
  )
}
