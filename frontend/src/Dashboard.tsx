import { ArrowRight, CalendarDays, CarFront, ChevronRight, ClipboardList, Clock3, FileText, PackageCheck, Plus, Search, Wrench } from 'lucide-react'
import { useState } from 'react'
import { useQuery } from './api'
import { Badge, Empty, QueryState } from './components'
import { day, stages, type Order, type Role, type Stage } from './types'

const cards = [
  { label: 'Ordens em aberto', icon: ClipboardList, tone: 'blue', value: (orders: Order[]) => orders.filter(o => o.stage !== 'ENTREGUE').length },
  { label: 'Aguardando aprovação', icon: Clock3, tone: 'amber', value: (orders: Order[]) => orders.filter(o => o.stage === 'AGUARDANDO_APROVACAO').length },
  { label: 'Em execução', icon: Wrench, tone: 'violet', value: (orders: Order[]) => orders.filter(o => o.stage === 'EM_EXECUCAO').length },
  { label: 'Concluídas e entregues', icon: PackageCheck, tone: 'green', value: (orders: Order[]) => orders.filter(o => o.stage === 'CONCLUIDA' || o.stage === 'ENTREGUE').length },
]

export function Dashboard({ role }: { role: Role }) {
  const query = useQuery<Order[]>('/orders')
  const [stage, setStage] = useState<Stage | ''>('')
  const [term, setTerm] = useState('')
  const client = role === 'CLIENTE'
  const needle = term.toLocaleLowerCase('pt-BR').trim()
  const rows = query.data?.filter(order => (!stage || order.stage === stage) &&
    [String(order.id), order.model, order.plate, order.customer].some(value => value.toLocaleLowerCase('pt-BR').includes(needle)))

  return <>
    <header className="page-head">
      <div>
        <h1>{client ? 'Minhas ordens' : 'Ordens de serviço'}</h1>
        <p>{client ? 'Consulte seus orçamentos e acompanhe o serviço do seu veículo.' : 'Acompanhe os serviços da recepção à entrega do veículo.'}</p>
      </div>
      {role === 'ATENDENTE' && <a className="button primary" href="#/ordens/nova"><Plus size={19} aria-hidden /> Nova ordem</a>}
    </header>
    <section className="workflow-strip" aria-label="Fluxo da ordem de serviço">
      <div className="workflow-intro"><span className="workflow-kicker">FLUXO DA OFICINA</span><strong>{client ? 'Acompanhe cada etapa do seu veículo' : 'Do primeiro atendimento à entrega'}</strong></div>
      <div className="workflow-steps">
        <span className="workflow-step is-done"><i><FileText size={15} aria-hidden /></i><b>Recepção</b></span>
        <ArrowRight className="workflow-arrow" size={16} aria-hidden />
        <span className="workflow-step"><i><ClipboardList size={15} aria-hidden /></i><b>Orçamento</b></span>
        <ArrowRight className="workflow-arrow" size={16} aria-hidden />
        <span className="workflow-step"><i><Clock3 size={15} aria-hidden /></i><b>Aprovação</b></span>
        <ArrowRight className="workflow-arrow" size={16} aria-hidden />
        <span className="workflow-step"><i><Wrench size={15} aria-hidden /></i><b>Execução</b></span>
        <ArrowRight className="workflow-arrow" size={16} aria-hidden />
        <span className="workflow-step"><i><PackageCheck size={15} aria-hidden /></i><b>Entrega</b></span>
      </div>
    </section>
    {!client && <div className="metrics" aria-label="Resumo das ordens">
      {cards.map(({ label, icon: Icon, tone, value }) => <div className="metric" key={label}>
        <div className={'metric-icon ' + tone}><Icon size={21} aria-hidden /></div>
        <strong>{query.data ? value(query.data) : '—'}</strong>
        <span>{label}</span>
      </div>)}
    </div>}
    <section className="panel">
      <header className="panel-head list-head">
        <div><h2>{client ? 'Meus veículos na oficina' : 'Todas as ordens'}</h2>
          {rows && <p role="status">{rows.length} {rows.length === 1 ? 'ordem encontrada' : 'ordens encontradas'}</p>}</div>
        <div className="filters">
          <label className="search"><Search size={17} aria-hidden /><span className="sr-only">Buscar ordens</span>
            <input type="search" placeholder="Buscar ordem, placa ou veículo" value={term} onChange={event => setTerm(event.target.value)} />
          </label>
          <label><span className="sr-only">Filtrar por etapa</span>
            <select value={stage} onChange={event => setStage(event.target.value as Stage | '')}>
              <option value="">Todas as etapas</option>
              {Object.entries(stages).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
            </select>
          </label>
        </div>
      </header>
      <QueryState {...query} retry={query.reload} />
      {rows?.length === 0 && <Empty title="Nenhuma ordem encontrada">{stage || term ? 'Experimente outra busca ou etapa.' : 'As ordens aparecerão aqui assim que forem abertas.'}</Empty>}
      {!!rows?.length && <div className="table-wrap"><table>
        <thead><tr><th scope="col">Ordem</th><th scope="col">Veículo</th>{!client && <th scope="col">Cliente</th>}<th scope="col">Etapa</th><th scope="col">Entrada</th><th scope="col"><span className="sr-only">Detalhes</span></th></tr></thead>
        <tbody>{rows.map(order => <tr key={order.id}>
          <td><a className="order-id" href={'#/ordens/' + order.id}>OS #{order.id}</a></td>
          <td><div className="vehicle-cell"><span className="vehicle-icon"><CarFront size={19} aria-hidden /></span><div><strong>{order.model}</strong><small>{order.plate} · {order.modelYear}</small></div></div></td>
          {!client && <td>{order.customer}</td>}
          <td><Badge stage={order.stage} /></td>
          <td className="nowrap"><CalendarDays size={15} aria-hidden className="date-icon" /> {day(order.openedAt)}</td>
          <td><a className="icon-link" aria-label={'Abrir ordem ' + order.id} href={'#/ordens/' + order.id}><ChevronRight size={19} aria-hidden /></a></td>
        </tr>)}</tbody>
      </table></div>}
    </section>
  </>
}
