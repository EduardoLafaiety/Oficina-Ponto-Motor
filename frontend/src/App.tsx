import { CarFront, ClipboardList, LockKeyhole, LogOut, Package, Wrench } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { ApiError, api, useAction, useQuery } from './api'
import { Brand, Feedback, Field, QueryState, formValues } from './components'
import { Dashboard } from './Dashboard'
import { NewOrder } from './NewOrder'
import { OrderDetail } from './OrderDetail'
import { Parts } from './Parts'
import { initials, roles, type Actor } from './types'

function useLocation() {
  const [path, setPath] = useState(() => window.location.hash.slice(1) || '/ordens')
  useEffect(() => {
    function change() {
      setPath(window.location.hash.slice(1) || '/ordens')
      window.scrollTo(0, 0)
      requestAnimationFrame(() => document.getElementById('conteudo')?.focus({ preventScroll: true }))
    }
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])
  return path
}

export function App() {
  const session = useQuery<Actor>('/me')
  const [expired, setExpired] = useState(false)
  const path = useLocation()
  useEffect(() => {
    const expire = () => setExpired(true)
    window.addEventListener('workshop-session-ended', expire)
    return () => window.removeEventListener('workshop-session-ended', expire)
  }, [])
  if (session.loading) return <div className="session-state"><QueryState {...session} retry={session.reload} /></div>
  if (session.error && !(session.error instanceof ApiError && session.error.status === 401)) {
    return <div className="session-state"><QueryState {...session} retry={session.reload} /></div>
  }
  if (!session.data || expired) {
    return <Login expired={expired} onLogin={() => { setExpired(false); session.reload() }} />
  }
  return <Workspace user={session.data} path={path} onLogout={() => {
    window.history.replaceState(null, '', '#/ordens')
    window.dispatchEvent(new HashChangeEvent('hashchange'))
    session.reload()
  }} />
}

function Login({ onLogin, expired }: { onLogin: () => void; expired: boolean }) {
  const action = useAction()
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const values = formValues(event.currentTarget)
    void action.run(async () => {
      await api('/login', 'POST', new URLSearchParams(values))
      onLogin()
    })
  }
  return <main className="login-layout">
    <section className="login-side">
      <Brand />
      <div>
        <CarFront size={58} strokeWidth={1.35} aria-hidden />
        <h1>O serviço do seu carro em cada etapa.</h1>
        <p>Acompanhe ordens, consulte orçamentos e confira a entrega em um só lugar.</p>
      </div>
      <span className="login-foot"><Wrench size={16} aria-hidden /> Ponto Motor</span>
    </section>
    <section className="login-content">
      <div className="login-form">
        <div className="login-mark"><LockKeyhole size={22} aria-hidden /></div>
        <h2>Entre na sua conta</h2>
        <p>Use seu e-mail e senha para acessar a oficina.</p>
        <form onSubmit={submit}>
          <Field label="E-mail"><input name="username" type="email" autoComplete="username" required maxLength={160} placeholder="voce@exemplo.com" /></Field>
          <Field label="Senha"><input name="password" type="password" autoComplete="current-password" required maxLength={72} /></Field>
          <Feedback error={action.error || (expired ? 'Sua sessão expirou. Entre novamente.' : '')} />
          <button className="button primary" disabled={action.pending}>{action.pending ? 'Entrando…' : 'Entrar'}</button>
        </form>
      </div>
    </section>
  </main>
}

function Workspace({ user, path, onLogout }: { user: Actor; path: string; onLogout: () => void }) {
  const logout = useAction()
  const client = user.role === 'CLIENTE'
  const isParts = path === '/pecas' && !client
  const isNew = path === '/ordens/nova' && user.role === 'ATENDENTE'
  const detail = path.match(/^\/ordens\/(\d+)$/)
  const section = isParts ? 'Catálogo de peças' : client ? 'Minhas ordens' : 'Ordens de serviço'

  return <div className="workspace">
    <a className="skip-link" href="#conteudo" onClick={event => {
      event.preventDefault()
      document.getElementById('conteudo')?.focus()
    }}>Ir para o conteúdo</a>
    <aside className="sidebar">
      <Brand />
      <nav aria-label="Navegação principal">
        <a href="#/ordens" className={!isParts ? 'nav-active' : ''} aria-current={!isParts ? 'page' : undefined}>
          {client ? <CarFront size={19} aria-hidden /> : <ClipboardList size={19} aria-hidden />}
          {client ? 'Minhas ordens' : 'Ordens de serviço'}
        </a>
        {!client && <a href="#/pecas" className={isParts ? 'nav-active' : ''} aria-current={isParts ? 'page' : undefined}>
          <Package size={19} aria-hidden /> Catálogo de peças
        </a>}
      </nav>
      <div className="sidebar-bottom">
        <div className="profile"><span className="avatar" aria-hidden>{initials(user.name)}</span>
          <div><strong>{user.name}</strong><span>{roles[user.role]}</span></div>
        </div>
        <button className="logout" disabled={logout.pending} onClick={() => void logout.run(async () => {
          await api('/logout', 'POST')
          onLogout()
        })}><LogOut size={17} aria-hidden /> Sair da conta</button>
        <Feedback error={logout.error} />
      </div>
    </aside>
    <div className="main-column">
      <header className="topbar">
        <div><span>{client ? 'Portal do cliente' : 'Gestão da oficina'}</span><span className="slash" aria-hidden>/</span><strong>{section}</strong></div>
        <div className="top-profile"><span>{user.name}</span><span className="avatar" aria-hidden>{initials(user.name)}</span></div>
      </header>
      <main id="conteudo" tabIndex={-1} className="content">
        {isParts ? <Parts canEdit={user.role === 'ATENDENTE'} /> :
          isNew ? <NewOrder /> :
          detail ? <OrderDetail key={detail[1]} id={Number(detail[1])} role={user.role} /> :
          <Dashboard role={user.role} />}
      </main>
    </div>
  </div>
}
