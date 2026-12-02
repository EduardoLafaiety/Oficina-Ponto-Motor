import { Package, Plus, Trash2, Wrench } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { api, useAction, useQuery } from './api'
import { Feedback, Field, QueryState } from './components'
import type { Part, Quote } from './types'

type Line = { key: string; kind: 'part' | 'labor'; partId: string; description: string; quantity: string; price: string }

function line(kind: Line['kind']): Line {
  return { key: crypto.randomUUID(), kind, partId: '', description: '', quantity: '1', price: '' }
}

export function QuoteEditor({ orderId, source, saved }: { orderId: number; source?: Quote; saved: () => void }) {
  const parts = useQuery<Part[]>('/parts')
  const [lines, setLines] = useState<Line[]>(() => source?.items.map(item => ({
    key: crypto.randomUUID(), kind: item.partId === null ? 'labor' : 'part',
    partId: item.partId === null ? '' : String(item.partId), description: item.description,
    quantity: String(item.quantity), price: String(item.unitPrice),
  })) ?? [line('part'), line('labor')])
  const action = useAction()

  function update(key: string, values: Partial<Line>) {
    setLines(previous => previous.map(item => item.key === key ? { ...item, ...values } : item))
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void action.run(async () => {
      await api('/orders/' + orderId + '/draft', 'PUT', {
        expectedVersion: source?.version ?? null,
        expectedRevision: source?.revision ?? null,
        replaceSentVersion: Boolean(source?.sentAt),
        items: lines.map(item => ({
          partId: item.kind === 'part' ? Number(item.partId) : null,
          description: item.kind === 'labor' ? item.description : null,
          quantity: Number(item.quantity), unitPrice: item.price,
        })),
      })
      saved()
    })
  }

  const version = source ? source.version + (source.sentAt ? 1 : 0) : 1
  return <form className="panel-body fields" onSubmit={submit}>
    <h3>Rascunho da versão {version}</h3>
    {source?.sentAt && <p className="warning">Ao salvar, a versão {source.version} será substituída. Envie a versão {version} para obter uma nova decisão do cliente.</p>}
    <QueryState {...parts} retry={parts.reload} />
    {parts.data?.length === 0 && <p className="muted">Cadastre peças no catálogo para incluí-las no orçamento.</p>}
    {lines.map((item, index) => <fieldset className="quote-edit-line" key={item.key}>
      <legend>{item.kind === 'part' ? 'Peça' : 'Mão de obra'} · item {index + 1}</legend>
      {item.kind === 'part' ? <Field label="Peça do catálogo"><select required value={item.partId} onChange={event => {
        const part = parts.data?.find(candidate => String(candidate.id) === event.target.value)
        update(item.key, { partId: event.target.value, price: part ? String(part.unitPrice) : '' })
      }}>
        <option value="">Selecione uma peça</option>
        {parts.data?.map(part => <option value={part.id} key={part.id}>{part.name} · {part.sku}</option>)}
      </select></Field> :
        <Field label="Descrição"><input value={item.description} required maxLength={160} onChange={event => update(item.key, { description: event.target.value })} /></Field>}
      <Field label="Quantidade"><input type="number" value={item.quantity} required min={1} max={1000000} step={1}
        onChange={event => update(item.key, { quantity: event.target.value })} /></Field>
      <Field label="Preço unitário (R$)"><input type="number" value={item.price} required min={0} max={9999999999.99} step="0.01"
        onChange={event => update(item.key, { price: event.target.value })} /></Field>
      <button type="button" className="icon-button" aria-label={'Remover item ' + (index + 1)} disabled={lines.length === 1 || action.pending}
        onClick={() => setLines(previous => previous.filter(row => row.key !== item.key))}><Trash2 size={17} aria-hidden /></button>
    </fieldset>)}
    <div className="button-row">
      <button type="button" className="button secondary small" disabled={lines.length >= 100 || action.pending}
        onClick={() => setLines(previous => [...previous, line('part')])}><Package size={16} aria-hidden /><Plus size={14} aria-hidden /> Adicionar peça</button>
      <button type="button" className="button secondary small" disabled={lines.length >= 100 || action.pending}
        onClick={() => setLines(previous => [...previous, line('labor')])}><Wrench size={16} aria-hidden /><Plus size={14} aria-hidden /> Adicionar mão de obra</button>
    </div>
    <Feedback error={action.error} />
    <div><button className="button primary" disabled={action.pending}>{action.pending ? 'Salvando…' : 'Salvar rascunho'}</button></div>
  </form>
}
