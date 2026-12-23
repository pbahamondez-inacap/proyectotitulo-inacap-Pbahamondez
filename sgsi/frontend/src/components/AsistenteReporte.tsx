import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { publicTicketsApi } from '../api'
import type { AsistenteMensaje, AsistenteRespuesta, AsistenteSugerencia, TipoTicket } from '../types'

export interface PropuestaReporte {
  sugerencia: AsistenteSugerencia
  tipo?: TipoTicket
  categoriaOtro?: string
  descripcion: string
  sistemaArea?: string
  fechaAprox?: string
  medios?: { correo: boolean; bandeja: boolean }
}

interface Props {
  descripcion: string
  onApply: (propuesta: PropuestaReporte) => void
}

type Paso = 'tipo' | 'categoriaOtro' | 'sistemaArea' | 'fechaAprox' | 'medios' | 'adjuntos' | 'terminado'
type Respuestas = Omit<PropuestaReporte, 'sugerencia' | 'descripcion'>

const OMITIR = 'No lo sé / omitir'
const preguntas: Record<Exclude<Paso, 'terminado'>, { texto: string; opciones: string[] }> = {
  tipo: { texto: '¿Quieres presentar una denuncia o reportar un incidente?', opciones: ['Denuncia', 'Reporte de incidente', OMITIR] },
  categoriaOtro: { texto: '¿Cómo describirías la categoría «Otros»?', opciones: [OMITIR] },
  sistemaArea: { texto: '¿Qué sistema o área se vio afectado?', opciones: [OMITIR] },
  fechaAprox: { texto: '¿Cuándo ocurrió? Escribe la fecha y hora aproximadas como AAAA-MM-DD HH:MM.', opciones: [OMITIR] },
  medios: { texto: '¿Cómo quieres notificar al equipo de ciberseguridad?', opciones: ['Correo electrónico', 'Bandeja interna', 'Ambos', OMITIR] },
  adjuntos: { texto: 'Si tienes archivos de respaldo, adjúntalos directamente en el formulario. ¿Deseas continuar?', opciones: ['Continuar'] },
}

function siguientePaso(paso: Paso, categoria: string): Paso {
  if (paso === 'tipo') return categoria === 'otros' ? 'categoriaOtro' : 'sistemaArea'
  if (paso === 'categoriaOtro') return 'sistemaArea'
  if (paso === 'sistemaArea') return 'fechaAprox'
  if (paso === 'fechaAprox') return 'medios'
  if (paso === 'medios') return 'adjuntos'
  return 'terminado'
}

function fechaLocal(texto: string): string | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})$/.exec(texto)
  if (!match) return null
  const [, year, month, day, hour, minute] = match
  const date = new Date(Number(year), Number(month) - 1, Number(day), Number(hour), Number(minute))
  if (date.getFullYear() !== Number(year) || date.getMonth() !== Number(month) - 1 ||
      date.getDate() !== Number(day) || date.getHours() !== Number(hour) || date.getMinutes() !== Number(minute)) return null
  return `${year}-${month}-${day}T${hour}:${minute}`
}

export default function AsistenteReporte({ descripcion, onApply }: Props) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<AsistenteMensaje[]>([])
  const [last, setLast] = useState<AsistenteRespuesta | null>(null)
  const [paso, setPaso] = useState<Paso | null>(null)
  const [respuestas, setRespuestas] = useState<Respuestas>({})
  const [relatoInicial, setRelatoInicial] = useState('')
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [applied, setApplied] = useState(false)
  const logRef = useRef<HTMLDivElement>(null)

  useEffect(() => { logRef.current?.scrollTo({ top: logRef.current.scrollHeight, behavior: 'smooth' }) }, [messages, loading])

  async function ask(history: AsistenteMensaje[], relato: string) {
    setLoading(true)
    setError('')
    try {
      const reply = await publicTicketsApi.assistant(relato, history)
      const next = [...history, { rol: 'asistente' as const, contenido: reply.respuesta }]
      setLast(reply)
      setApplied(false)
      if (reply.completo && reply.sugerencia) {
        setPaso('tipo')
        next.push({ rol: 'asistente', contenido: preguntas.tipo.texto })
      }
      setMessages(next)
    } catch (err) {
      setMessages(history)
      setError(err instanceof Error ? err.message : 'El asistente no está disponible. Puedes completar el formulario manualmente.')
    } finally {
      setLoading(false)
    }
  }

  function start() {
    setOpen(true)
    if (messages.length === 0 && !loading) {
      setRelatoInicial(descripcion)
      void ask([], descripcion)
    }
  }

  function send(text: string) {
    const content = text.trim()
    if (!content || loading) return
    setError('')
    if (paso && paso !== 'terminado' && last?.sugerencia) {
      const nextAnswers = { ...respuestas }
      if (paso === 'tipo' && content !== OMITIR) {
        if (content !== 'Denuncia' && content !== 'Reporte de incidente') { setError('Selecciona una de las opciones indicadas.'); return }
        nextAnswers.tipo = content === 'Denuncia' ? 'denuncia' : 'reporte_incidente'
      } else if (paso === 'categoriaOtro' && content !== OMITIR) {
        if (content.length > 200) { setError('La categoría no puede superar 200 caracteres.'); return }
        nextAnswers.categoriaOtro = content
      } else if (paso === 'sistemaArea' && content !== OMITIR) {
        if (content.length > 200) { setError('El sistema o área no puede superar 200 caracteres.'); return }
        nextAnswers.sistemaArea = content
      } else if (paso === 'fechaAprox' && content !== OMITIR) {
        const fecha = fechaLocal(content)
        if (!fecha) { setError('Usa una fecha válida con el formato AAAA-MM-DD HH:MM, o selecciona omitir.'); return }
        nextAnswers.fechaAprox = fecha
      } else if (paso === 'medios' && content !== OMITIR) {
        if (!['Correo electrónico', 'Bandeja interna', 'Ambos'].includes(content)) { setError('Selecciona una de las opciones indicadas.'); return }
        nextAnswers.medios = { correo: content !== 'Bandeja interna', bandeja: content !== 'Correo electrónico' }
      } else if (paso === 'adjuntos' && content !== 'Continuar') {
        setError('Selecciona «Continuar» para terminar.')
        return
      }
      const nextStep = siguientePaso(paso, last.sugerencia.categoria)
      const response = nextStep === 'terminado'
        ? 'Revisa la propuesta y aplícala al formulario. Puedes editar todos los campos antes de enviar el reporte.'
        : preguntas[nextStep].texto
      setMessages([...messages, { rol: 'usuario', contenido: content }, { rol: 'asistente', contenido: response }])
      setRespuestas(nextAnswers)
      setPaso(nextStep)
      setInput('')
      return
    }
    if (paso === 'terminado') return
    setInput('')
    void ask([...messages, { rol: 'usuario', contenido: content, pregunta_id: last?.pregunta_id ?? null }], relatoInicial)
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key !== 'Enter') return
    event.preventDefault()
    send(input)
  }

  function apply() {
    if (!last?.sugerencia) return
    const relatos = [relatoInicial.trim()]
    for (let i = 0; i < messages.length; i++) {
      const message = messages[i]
      if (message.rol !== 'usuario') continue
      if (message.pregunta_id) {
        const question = messages[i - 1]
        if (question?.rol === 'asistente') {
          const inicio = question.contenido.lastIndexOf('¿')
          relatos.push(`${inicio >= 0 ? question.contenido.slice(inicio) : question.contenido} ${message.contenido}`)
        }
      } else if (!paso || i < messages.findIndex((m) => m.rol === 'asistente' && m.contenido === preguntas.tipo.texto)) {
        relatos.push(message.contenido)
      }
    }
    onApply({ ...respuestas, sugerencia: last.sugerencia, descripcion: relatos.filter(Boolean).join('\n').slice(0, 5000) })
    setApplied(true)
    setOpen(false)
  }

  const sug = last?.sugerencia
  return (
    <aside className="assistant-floating">
      {!open ? (
        <button type="button" className="btn btn-primary assistant-launcher" onClick={start} aria-expanded="false" aria-controls="assistant-panel">
          <span aria-hidden="true">✦</span> Ayuda para reportar
        </button>
      ) : (
        <section id="assistant-panel" className="assistant-panel" aria-label="Asistente de apoyo">
          <header className="assistant-head">
            <span className="assistant-avatar" aria-hidden="true">✦</span>
            <div><strong>Asistente de apoyo</strong><small>Te ayuda a completar el reporte. Tú decides qué enviar.</small></div>
            <button type="button" className="icon-btn" aria-label="Ocultar asistente" onClick={() => setOpen(false)}>✕</button>
          </header>
          <div className="assistant-log" ref={logRef} aria-live="polite">
            {messages.map((m, i) => <div key={i} className={`assistant-msg ${m.rol}`}>{m.contenido}</div>)}
            {loading && <div className="assistant-msg asistente assistant-typing"><span /><span /><span /></div>}
          </div>
          {sug && paso === 'terminado' && <div className="assistant-suggestion">
            <div><span className="detail-label">Propuesta</span><strong>{sug.categoria_label}</strong><span className={`assistant-sev sev-${sug.severidad}`}>Severidad {sug.severidad_label.toLowerCase()}</span></div>
            <span>Tipo: {respuestas.tipo === 'denuncia' ? 'Denuncia' : respuestas.tipo === 'reporte_incidente' ? 'Reporte de incidente' : 'sin indicar'}</span>
            {respuestas.categoriaOtro && <span>Otra categoría: {respuestas.categoriaOtro}</span>}
            <span>Sistema o área: {respuestas.sistemaArea || 'sin indicar'}</span>
            <span>Fecha y hora: {respuestas.fechaAprox?.replace('T', ' ') || 'sin indicar'}</span>
            <span>Notificación: {respuestas.medios ? respuestas.medios.correo && respuestas.medios.bandeja ? 'correo y bandeja' : respuestas.medios.correo ? 'correo' : 'bandeja' : 'sin indicar'}</span>
            <span>Al aplicar se reemplazan la descripción y los campos propuestos. Los campos omitidos no se modifican; adjunta archivos manualmente.</span>
            {sug.motivos.length > 0 && <ul>{sug.motivos.map((motivo) => <li key={motivo}>{motivo}</li>)}</ul>}
            <button type="button" className="btn btn-primary btn-sm" onClick={apply} disabled={applied}>{applied ? 'Aplicada al formulario ✓' : 'Aplicar al formulario'}</button>
          </div>}
          {!loading && paso !== 'terminado' && <div className="assistant-options">
            {(paso ? preguntas[paso].opciones : last?.opciones ?? []).map((option) => <button type="button" key={option} className="btn btn-ghost btn-sm" onClick={() => send(option)}>{option}</button>)}
          </div>}
          {error && <div className="alert alert-error" role="alert">{error}</div>}
          {paso !== 'terminado' && <div className="assistant-input">
            <input className="input" value={input} maxLength={1000} onChange={(event) => setInput(event.target.value)} placeholder="Escribe tu respuesta…" aria-label="Mensaje para el asistente" disabled={loading} onKeyDown={onKeyDown} />
            <button type="button" className="btn btn-primary" disabled={loading || !input.trim()} onClick={() => send(input)}>Enviar</button>
          </div>}
          <small className="assistant-note">No escribas tu nombre, RUT ni contraseñas. La conversación no se guarda; el equipo evaluará el caso.</small>
        </section>
      )}
    </aside>
  )
}
