import { ChevronLeft, ClipboardPlus, Plus } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { api, useAction, useQuery } from './api'
import { Feedback, Field, Panel, QueryState, formValues } from './components'
import type { Customer, Vehicle } from './types'

export function NewOrder() {
  const customers = useQuery<Customer[]>('/customers')
  const [customerId, setCustomerId] = useState('')
  const vehicles = useQuery<Vehicle[]>(customerId ? '/customers/' + customerId + '/vehicles' : null)
  const [vehicleId, setVehicleId] = useState('')
  const [editor, setEditor] = useState<'customer' | 'vehicle' | null>(null)
  const orderAction = useAction()

  function selectCustomer(id: string) {
    setCustomerId(id)
    setVehicleId('')
  }

  function open(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const values = formValues(event.currentTarget)
    void orderAction.run(async () => {
      const order = await api<{ id: number }>('/orders', 'POST', {
        vehicleId: Number(vehicleId), mileage: Number(values.mileage), complaint: values.complaint,
      })
      window.location.hash = '/ordens/' + order.id
    })
  }

  return <>
    <a className="back-link" href="#/ordens"><ChevronLeft size={17} aria-hidden /> Ordens de serviço</a>
    <header className="page-head"><div><h1>Nova ordem de serviço</h1><p>Vincule o veículo à ordem e registre o relato de entrada.</p></div></header>
    <div className="form-page">
      <Panel title="Cliente e veículo">
        <div className="panel-body">
          <QueryState {...customers} retry={customers.reload} />
          {customers.data && <div className="fields">
            <div className="field-action">
              <Field label="Cliente"><select value={customerId} onChange={event => { selectCustomer(event.target.value); setEditor(null) }}>
                <option value="">Selecione um cliente</option>
                {customers.data.map(customer => <option key={customer.id} value={customer.id}>{customer.name} · {customer.email}</option>)}
              </select></Field>
              <button type="button" className="button secondary" aria-expanded={editor === 'customer'} onClick={() => setEditor(editor === 'customer' ? null : 'customer')}>
                <Plus size={17} aria-hidden /> Cadastrar cliente
              </button>
            </div>
            {editor === 'customer' && <CustomerForm close={() => setEditor(null)} saved={customer => {
              customers.reload()
              selectCustomer(String(customer.id))
              setEditor(null)
            }} />}
            {customerId && <>
              <QueryState {...vehicles} retry={vehicles.reload} />
              <div className="field-action">
                <Field label="Veículo"><select value={vehicleId} onChange={event => setVehicleId(event.target.value)} disabled={!vehicles.data?.length}>
                  <option value="">{vehicles.data?.length === 0 ? 'Nenhum veículo cadastrado' : 'Selecione um veículo'}</option>
                  {vehicles.data?.map(vehicle => <option key={vehicle.id} value={vehicle.id}>{vehicle.model} · {vehicle.plate}</option>)}
                </select></Field>
                <button type="button" className="button secondary" aria-expanded={editor === 'vehicle'} onClick={() => setEditor(editor === 'vehicle' ? null : 'vehicle')}>
                  <Plus size={17} aria-hidden /> Cadastrar veículo
                </button>
              </div>
              {editor === 'vehicle' && <VehicleForm customerId={Number(customerId)} close={() => setEditor(null)} saved={vehicle => {
                vehicles.reload()
                setVehicleId(String(vehicle.id))
                setEditor(null)
              }} />}
            </>}
          </div>}
        </div>
      </Panel>
      <Panel title="Dados da recepção">
        <form className="panel-body fields" onSubmit={open}>
          <Field label="Quilometragem (km)"><input name="mileage" type="number" required min={0} max={2147483647} step={1} /></Field>
          <Field label="Relato do problema"><textarea name="complaint" required rows={4} maxLength={2000} placeholder="Descreva o que o cliente observou" /></Field>
          <Feedback error={orderAction.error} />
          {!vehicleId && <p className="form-hint">Selecione um veículo para abrir a ordem.</p>}
          <div><button className="button primary" disabled={!vehicleId || orderAction.pending}><ClipboardPlus size={18} aria-hidden /> {orderAction.pending ? 'Abrindo…' : 'Abrir ordem de serviço'}</button></div>
        </form>
      </Panel>
    </div>
  </>
}

function CustomerForm({ saved, close }: { saved: (customer: Customer) => void; close: () => void }) {
  const action = useAction()
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const values = formValues(event.currentTarget)
    void action.run(async () => saved(await api<Customer>('/customers', 'POST', values)))
  }
  return <form className="inline-form fields" onSubmit={submit}>
    <h3>Novo cliente</h3>
    <div className="two-fields">
      <Field label="Nome completo"><input name="name" required maxLength={120} autoComplete="off" /></Field>
      <Field label="Telefone"><input name="phone" type="tel" required maxLength={30} autoComplete="off" /></Field>
      <Field label="E-mail de acesso"><input name="email" type="email" required maxLength={160} autoComplete="off" /></Field>
      <Field label="Senha de acesso"><input name="password" type="password" required minLength={8} maxLength={72} autoComplete="new-password" /></Field>
    </div>
    <Feedback error={action.error} />
    <div className="button-row"><button className="button primary" disabled={action.pending}>{action.pending ? 'Salvando…' : 'Salvar cliente'}</button>
      <button type="button" className="button secondary" onClick={close} disabled={action.pending}>Cancelar</button></div>
  </form>
}

function VehicleForm({ customerId, saved, close }: { customerId: number; saved: (vehicle: Vehicle) => void; close: () => void }) {
  const action = useAction()
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const values = formValues(event.currentTarget)
    void action.run(async () => saved(await api<Vehicle>('/vehicles', 'POST', {
      ...values, customerId, modelYear: Number(values.modelYear),
    })))
  }
  return <form className="inline-form fields" onSubmit={submit}>
    <h3>Novo veículo</h3>
    <div className="two-fields">
      <Field label="Modelo"><input name="model" required maxLength={100} placeholder="Ex. Volkswagen Polo" /></Field>
      <Field label="Placa"><input name="plate" required maxLength={8} placeholder="ABC1D23" /></Field>
      <Field label="Ano do modelo"><input name="modelYear" type="number" required min={1900} max={2100} step={1} /></Field>
    </div>
    <Feedback error={action.error} />
    <div className="button-row"><button className="button primary" disabled={action.pending}>{action.pending ? 'Salvando…' : 'Salvar veículo'}</button>
      <button type="button" className="button secondary" onClick={close} disabled={action.pending}>Cancelar</button></div>
  </form>
}
