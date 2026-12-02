import { CalendarDays, CarFront, ChevronLeft, CircleCheck, ClipboardList, Gauge, History as HistoryIcon, Package, Send, UserRound, Wrench } from 'lucide-react'
import { useState, type FormEvent, type ReactNode } from 'react'
import { api, useAction, useQuery } from './api'
import { Badge, Empty, Feedback, Field, Panel, QueryState, formValues } from './components'
import { QuoteEditor } from './QuoteEditor'
import { count, dateTime, money, type Decision, type Detail, type Order, type Quote, type Role } from './types'

type Run = (path: string, payload: object, message: string) => void

export function OrderDetail({ id, role }: { id: number; role: Role }) {
  const root = '/orders/' + id
  const query = useQuery<Detail>(root)
  const action = useAction()
  const [editing, setEditing] = useState(false)
  const data = query.data
  const run: Run = (path, payload, message) => {
    void action.run(async () => {
      await api(root + path, 'POST', payload)
      query.reload()
    }, message)
  }

  return <>
    <a className="back-link" href="#/ordens"><ChevronLeft size={17} aria-hidden /> {role === 'CLIENTE' ? 'Minhas ordens' : 'Ordens de serviço'}</a>
    <QueryState {...query} retry={query.reload} />
    {data && <>
      <header className="page-head">
        <div><h1>Ordem de serviço #{id}</h1><p>{data.order.model} · {data.order.plate}</p></div>
        <Badge stage={data.order.stage} />
      </header>
      <div className="detail-grid">
        <div className="stack">
          <Reception order={data.order} />
          <Feedback error={action.error} success={action.success} />
          {action.error && <button type="button" className="button secondary" onClick={query.reload}>Atualizar ordem</button>}
          <Quotes data={data} role={role} run={run} pending={action.pending} editing={editing}
            toggle={() => setEditing(!editing)} saved={() => { setEditing(false); query.reload() }} />
          {(data.order.stage === 'EM_EXECUCAO' || data.order.stage === 'CONCLUIDA' ||
            data.order.stage === 'ENTREGUE' || data.services.length > 0 || data.usage.length > 0 ||
            (role === 'MECANICO' && data.order.stage === 'APROVADA')) &&
            <Execution data={data} role={role} run={run} pending={action.pending} />}
        </div>
        <Panel title="Histórico da ordem" description="Etapas e responsáveis">
          <ol className="timeline">
            {data.history.map((item, index) => <li key={index}>
              <span className="timeline-icon"><HistoryIcon size={15} aria-hidden /></span>
              <div><strong>{item.note}</strong><small>{item.actor}</small>
                <time dateTime={item.occurredAt}>{dateTime(item.occurredAt)}</time></div>
            </li>)}
          </ol>
        </Panel>
      </div>
    </>}
  </>
}

function Reception({ order }: { order: Order }) {
  return <Panel title="Dados da recepção">
    <div className="panel-body">
      <dl className="reception">
        <div><CarFront size={18} aria-hidden /><div><dt>Veículo</dt><dd>{order.model} · {order.modelYear}</dd></div></div>
        <div><UserRound size={18} aria-hidden /><div><dt>Cliente</dt><dd>{order.customer}</dd></div></div>
        <div><Gauge size={18} aria-hidden /><div><dt>Quilometragem</dt><dd>{count(order.mileage)} km</dd></div></div>
        <div><CalendarDays size={18} aria-hidden /><div><dt>Data de entrada</dt><dd>{dateTime(order.openedAt)}</dd></div></div>
      </dl>
      <div className="complaint"><h3>Relato do problema</h3><p>{order.complaint}</p></div>
    </div>
  </Panel>
}

function Quotes({ data, role, run, pending, editing, toggle, saved }: {
  data: Detail; role: Role; run: Run; pending: boolean; editing: boolean; toggle: () => void; saved: () => void
}) {
  const { order, quotes } = data
  const current = quotes.find(quote => quote.current)
  const previous = quotes.filter(quote => !quote.current)
  const canEdit = role === 'ATENDENTE' && order.stage !== 'CONCLUIDA' && order.stage !== 'ENTREGUE'
  const canSend = role === 'ATENDENTE' && order.stage === 'EM_ORCAMENTO' && current
  const canDecide = role === 'CLIENTE' && order.stage === 'AGUARDANDO_APROVACAO' && current
  const editorLabel = !current ? 'Montar orçamento' : current.sentAt ? 'Criar nova versão' : 'Editar rascunho'

  function decide(quote: Quote, decision: Decision) {
    run('/quotes/' + quote.version + '/decision', { decision }, decision === 'APROVADA' ? 'Orçamento aprovado.' : 'Orçamento recusado.')
  }
  return <Panel title="Orçamento" action={canEdit && <button className="button secondary small"
    disabled={pending} aria-expanded={editing} onClick={toggle}>{editing ? 'Fechar editor' : editorLabel}</button>}>
    {canEdit && editing ? <QuoteEditor key={current ? current.version + ':' + current.revision : 'new'} orderId={order.id} source={current} saved={saved} /> :
      current ? <div className="panel-body quote-block">
        <div className="quote-heading">
          <span className="version"><ClipboardList size={17} aria-hidden /> Versão {current.version}</span>
          <span className="muted">{quoteState(current)}</span>
        </div>
        <QuoteSummary quote={current} />
        {canSend && <button className="button primary" disabled={pending} onClick={() =>
          run('/quotes/' + current.version + '/send', { revision: current.revision }, 'Orçamento enviado ao portal.')
        }><Send size={17} aria-hidden /> Enviar para aprovação</button>}
        {canDecide && <div className="button-row">
          <button className="button primary" disabled={pending} onClick={() => decide(current, 'APROVADA')}><CircleCheck size={17} aria-hidden /> Aprovar orçamento</button>
          <button className="button secondary" disabled={pending} onClick={() => decide(current, 'RECUSADA')}>Recusar orçamento</button>
        </div>}
      </div> : <Empty title={previous.length ? 'Uma nova versão está em preparação' : 'Nenhum orçamento disponível'}>
        {role === 'CLIENTE' ? 'O orçamento ficará disponível aqui quando a oficina enviá-lo.' : 'Adicione as peças e a mão de obra para montar o orçamento.'}
      </Empty>}
    {previous.length > 0 && <div className="quote-archive">
      <h3>Versões anteriores</h3>
      {previous.map(quote => <details key={quote.version}>
        <summary><strong>Versão {quote.version}</strong><span>Substituída · {money(quote.total)}</span></summary>
        <div className="quote-block"><QuoteSummary quote={quote} /></div>
      </details>)}
    </div>}
  </Panel>
}

function quoteState(quote: Quote) {
  if (quote.decision === 'APROVADA') return 'Aprovação registrada'
  if (quote.decision === 'RECUSADA') return 'Recusa registrada'
  return quote.sentAt ? 'Disponível para aprovação' : 'Rascunho'
}

function QuoteSummary({ quote }: { quote: Quote }) {
  return <>
    <div className="table-wrap quote-table"><table>
      <thead><tr><th scope="col">Item</th><th scope="col">Tipo</th><th scope="col">Qtd.</th><th scope="col">Preço unitário</th><th scope="col">Subtotal</th></tr></thead>
      <tbody>{quote.items.map((item, index) => <tr key={index}><td>{item.description}</td>
        <td>{item.partId === null ? 'Mão de obra' : 'Peça'}</td><td>{count(item.quantity)}</td>
        <td className="nowrap">{money(item.unitPrice)}</td><td className="nowrap">{money(item.total)}</td></tr>)}</tbody>
    </table></div>
    <dl className="totals">
      <div><dt>Peças</dt><dd>{money(quote.partsTotal)}</dd></div>
      <div><dt>Mão de obra</dt><dd>{money(quote.laborTotal)}</dd></div>
      <div className="grand-total"><dt>Total</dt><dd>{money(quote.total)}</dd></div>
    </dl>
    {quote.decidedAt && <p className="decision-note">
      {quote.decision === 'APROVADA' ? 'Aprovada' : 'Recusada'} por <strong>{quote.approver}</strong> em {dateTime(quote.decidedAt)}.
    </p>}
  </>
}

function Execution({ data, role, run, pending }: { data: Detail; role: Role; run: Run; pending: boolean }) {
  const stage = data.order.stage
  const working = role === 'MECANICO' && stage === 'EM_EXECUCAO'
  const limits = data.quotes.find(quote => quote.current)?.items.flatMap(item => {
    if (item.partId === null) return []
    const used = data.usage.filter(usage => usage.partId === item.partId).reduce((sum, usage) => sum + usage.quantity, 0)
    return [{ id: item.partId, description: item.description, remaining: item.quantity - used }]
  }).filter(item => item.remaining > 0) ?? []
  const [partId, setPartId] = useState('')
  const selected = limits.find(item => String(item.id) === partId)

  function service(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    run('/services', { description: formValues(event.currentTarget).description }, 'Serviço registrado.')
  }
  function consume(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    run('/usage', { partId: Number(partId), quantity: Number(formValues(event.currentTarget).quantity) }, 'Uso registrado e estoque atualizado.')
  }

  let transition: ReactNode
  if (role === 'MECANICO' && stage === 'APROVADA') transition = <button className="button primary" disabled={pending}
    onClick={() => run('/actions', { action: 'INICIAR' }, 'Execução iniciada.')}><Wrench size={17} aria-hidden /> Iniciar execução</button>
  if (working) transition = <button className="button secondary" disabled={pending}
    onClick={() => run('/actions', { action: 'CONCLUIR' }, 'Ordem concluída.')}><CircleCheck size={17} aria-hidden /> Concluir ordem</button>
  if (role === 'ATENDENTE' && stage === 'CONCLUIDA') transition = <button className="button primary" disabled={pending}
    onClick={() => run('/actions', { action: 'ENTREGAR' }, 'Entrega registrada.')}><CircleCheck size={17} aria-hidden /> Registrar entrega</button>

  return <Panel title="Execução" action={transition}>
    <div className="panel-body stack">
      {working && <div className="execution-forms">
        <form className="inline-form fields" onSubmit={service}>
          <h3><Wrench size={17} aria-hidden /> Registrar serviço</h3>
          <Field label="Serviço realizado"><textarea name="description" rows={3} required maxLength={1000} /></Field>
          <button className="button primary" disabled={pending}>Salvar serviço</button>
        </form>
        <form className="inline-form fields" onSubmit={consume}>
          <h3><Package size={17} aria-hidden /> Registrar uso de peça</h3>
          {limits.length ? <>
            <Field label="Peça aprovada"><select value={partId} required onChange={event => setPartId(event.target.value)}>
              <option value="">Selecione uma peça</option>
              {limits.map(item => <option key={item.id} value={item.id}>{item.description} · {item.remaining} disponível no orçamento</option>)}
            </select></Field>
            <Field label="Quantidade usada"><input name="quantity" type="number" required min={1} step={1} max={selected?.remaining} defaultValue={1} /></Field>
            <button className="button primary" disabled={pending || !selected}>Registrar uso</button>
          </> : <p className="muted">Nenhuma peça com quantidade aprovada disponível para uso.</p>}
        </form>
      </div>}
      <div className="execution-log">
        <div><h3>Serviços realizados</h3>
          {data.services.length ? <ul className="record-list">{data.services.map((service, index) => <li key={index}>
            <strong>{service.description}</strong><small>{service.actor} · v{service.version} · {dateTime(service.occurredAt)}</small>
          </li>)}</ul> : <p className="muted">Nenhum serviço registrado.</p>}</div>
        <div><h3>Peças utilizadas</h3>
          {data.usage.length ? <ul className="record-list">{data.usage.map((usage, index) => <li key={index}>
            <strong>{usage.quantity} × {usage.partName}</strong><small>{usage.actor} · v{usage.version} · {dateTime(usage.occurredAt)}</small>
          </li>)}</ul> : <p className="muted">Nenhuma peça utilizada.</p>}</div>
      </div>
    </div>
  </Panel>
}
