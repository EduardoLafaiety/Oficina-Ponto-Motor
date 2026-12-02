export const stages = {
  ABERTA: 'Aberta',
  EM_ORCAMENTO: 'Em orçamento',
  AGUARDANDO_APROVACAO: 'Aguardando aprovação',
  APROVADA: 'Aprovada',
  RECUSADA: 'Recusada',
  EM_EXECUCAO: 'Em execução',
  CONCLUIDA: 'Concluída',
  ENTREGUE: 'Entregue',
} as const

export type Stage = keyof typeof stages
export type Role = 'ATENDENTE' | 'MECANICO' | 'CLIENTE'
export type Decision = 'APROVADA' | 'RECUSADA'
export const roles: Record<Role, string> = { ATENDENTE: 'Atendimento', MECANICO: 'Mecânica', CLIENTE: 'Cliente' }

export type Actor = { name: string; email: string; role: Role }
export type Customer = { id: number; name: string; email: string; phone: string }
export type Vehicle = { id: number; customerId: number; plate: string; model: string; modelYear: number }
export type Part = { id: number; sku: string; name: string; unitPrice: string; stock: number }
export type Order = {
  id: number; vehicleId: number; customer: string; plate: string; model: string; modelYear: number;
  mileage: number; complaint: string; stage: Stage; currentVersion: number | null; openedAt: string
}
export type QuoteItem = { partId: number | null; description: string; quantity: number; unitPrice: string; total: string }
export type Quote = {
  version: number; revision: number; current: boolean; sentAt: string | null;
  decision: Decision | null; decidedAt: string | null; approver: string | null; items: QuoteItem[];
  partsTotal: string; laborTotal: string; total: string
}
export type History = { stage: Stage; note: string; actor: string; occurredAt: string }
export type Performed = { description: string; version: number; actor: string; occurredAt: string }
export type Usage = { partId: number; partName: string; quantity: number; version: number; actor: string; occurredAt: string }
export type Detail = { order: Order; quotes: Quote[]; history: History[]; services: Performed[]; usage: Usage[] }

const moneyFormat = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })
const dayFormat = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: 'short', year: 'numeric' })
const timeFormat = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
const countFormat = new Intl.NumberFormat('pt-BR')
export function money(value: string) {
  const [whole, fractional = ''] = value.split('.')
  return moneyFormat.formatToParts(BigInt(whole)).map(part =>
    part.type === 'fraction' ? fractional.padEnd(2, '0') : part.value
  ).join('')
}
export const day = (value: string) => dayFormat.format(new Date(value))
export const dateTime = (value: string) => timeFormat.format(new Date(value))
export const count = (value: number) => countFormat.format(value)
export const initials = (name: string) => name.split(/\s+/).slice(0, 2).map(word => word[0]).join('').toUpperCase()
