import { AlertCircle, Inbox, LoaderCircle, Wrench } from 'lucide-react'
import type { ReactNode } from 'react'
import { stages, type Stage } from './types'

export function Brand() {
  return <div className="brand">
    <div className="brand-icon"><Wrench size={21} aria-hidden /></div>
    <div><strong>Ponto Motor</strong><span>OFICINA MECÂNICA</span></div>
  </div>
}

export function Badge({ stage }: { stage: Stage }) {
  return <span className={'badge badge-' + stage}><i aria-hidden />{stages[stage]}</span>
}

export function Feedback({ error, success }: { error?: string; success?: string }) {
  if (error) return <p className="feedback error" role="alert"><AlertCircle size={17} aria-hidden />{error}</p>
  if (success) return <p className="feedback success" role="status">{success}</p>
  return null
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="empty"><Inbox size={24} aria-hidden /><strong>{title}</strong>{children && <p>{children}</p>}</div>
}

export function QueryState({ loading, error, retry }: { loading: boolean; error?: Error; retry: () => void }) {
  if (loading) return <p className="loading" role="status"><LoaderCircle size={18} className="spin" aria-hidden /> Carregando…</p>
  if (error) return <div className="query-error"><Feedback error={error.message} /><button className="button secondary" onClick={retry}>Tentar novamente</button></div>
  return null
}

export function Panel({ title, description, children, action }: {
  title: string; description?: string; children: ReactNode; action?: ReactNode
}) {
  return <section className="panel">
    <header className="panel-head">
      <div><h2>{title}</h2>{description && <p>{description}</p>}</div>
      {action}
    </header>
    {children}
  </section>
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return <label className="field"><span>{label}</span>{children}</label>
}

export function formValues(form: HTMLFormElement) {
  return Object.fromEntries(new FormData(form).entries()) as Record<string, string>
}
