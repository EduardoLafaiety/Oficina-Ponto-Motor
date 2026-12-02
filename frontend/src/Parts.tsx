import { Package, Plus, Search } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { api, useAction, useQuery } from './api'
import { Empty, Feedback, Field, Panel, QueryState, formValues } from './components'
import { count, money, type Part } from './types'

export function Parts({ canEdit }: { canEdit: boolean }) {
  const query = useQuery<Part[]>('/parts')
  const [term, setTerm] = useState('')
  const [editor, setEditor] = useState<Part | 'new' | null>(null)
  const action = useAction()
  const needle = term.trim().toLocaleLowerCase('pt-BR')
  const parts = query.data?.filter(part => [part.sku, part.name].some(text => text.toLocaleLowerCase('pt-BR').includes(needle)))

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const values = formValues(event.currentTarget)
    void action.run(async () => {
      if (editor === 'new') {
        await api('/parts', 'POST', { ...values, stock: Number(values.stock) })
      } else if (editor) {
        await api('/parts/' + editor.id + '/restock', 'POST', { quantity: Number(values.quantity) })
      }
      setEditor(null)
      query.reload()
    }, editor === 'new' ? 'Peça cadastrada.' : 'Reposição registrada.')
  }

  return <>
    <header className="page-head">
      <div><h1>Catálogo de peças</h1><p>Consulte preços e acompanhe o saldo disponível na oficina.</p></div>
      {canEdit && <button className="button primary" onClick={() => setEditor('new')}><Plus size={18} aria-hidden /> Nova peça</button>}
    </header>
    <div className="stack">
      {editor && <Panel title={editor === 'new' ? 'Cadastrar peça' : 'Repor estoque'}>
        <form key={editor === 'new' ? 'new' : editor.id} className="panel-body fields" onSubmit={submit}>
          {editor === 'new' ? <div className="two-fields">
            <Field label="Código"><input name="sku" required maxLength={32} /></Field>
            <Field label="Nome da peça"><input name="name" required maxLength={120} /></Field>
            <Field label="Preço unitário (R$)"><input name="unitPrice" type="number" min={0} max={9999999999.99} step="0.01" required /></Field>
            <Field label="Saldo inicial"><input name="stock" type="number" min={0} max={2147483647} step={1} required defaultValue={0} /></Field>
          </div> : <>
            <p>{editor.name} · {count(editor.stock)} em estoque</p>
            <Field label="Quantidade a adicionar"><input name="quantity" type="number" min={1} max={1000000} step={1} required defaultValue={1} /></Field>
          </>}
          <Feedback error={action.error} />
          <div className="button-row"><button className="button primary" disabled={action.pending}>{action.pending ? 'Salvando…' : 'Salvar'}</button>
            <button type="button" className="button secondary" onClick={() => setEditor(null)} disabled={action.pending}>Cancelar</button></div>
        </form>
      </Panel>}
      {!editor && <Feedback success={action.success} />}
      <Panel title="Peças cadastradas" description={parts && parts.length + (parts.length === 1 ? ' peça encontrada' : ' peças encontradas')}
        action={<label className="search"><Search size={17} aria-hidden /><span className="sr-only">Buscar peças</span>
          <input type="search" placeholder="Buscar por código ou nome" value={term} onChange={event => setTerm(event.target.value)} /></label>}>
        <QueryState {...query} retry={query.reload} />
        {parts?.length === 0 && <Empty title="Nenhuma peça encontrada">{term ? 'Experimente outro código ou nome.' : 'As peças cadastradas aparecerão aqui.'}</Empty>}
        {!!parts?.length && <div className="table-wrap"><table>
          <thead><tr><th scope="col">Peça</th><th scope="col">Código</th><th scope="col">Preço unitário</th><th scope="col">Em estoque</th>{canEdit && <th scope="col"><span className="sr-only">Ação</span></th>}</tr></thead>
          <tbody>{parts.map(part => <tr key={part.id}>
            <td><div className="vehicle-cell"><span className="vehicle-icon"><Package size={18} aria-hidden /></span><strong>{part.name}</strong></div></td>
            <td><code>{part.sku}</code></td><td className="nowrap">{money(part.unitPrice)}</td>
            <td><span className={'stock ' + (part.stock === 0 ? 'stock-zero' : part.stock <= 3 ? 'stock-low' : '')}>{count(part.stock)} un.</span></td>
            {canEdit && <td><button className="button secondary small" disabled={action.pending} aria-label={'Repor ' + part.name} onClick={() => { setEditor(part); window.scrollTo(0, 0) }}>Repor</button></td>}
          </tr>)}</tbody>
        </table></div>}
      </Panel>
    </div>
  </>
}
