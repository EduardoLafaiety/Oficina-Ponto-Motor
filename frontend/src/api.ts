import { useEffect, useState } from 'react'

type Csrf = { headerName: string; token: string }
let csrf: Csrf | undefined

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message)
  }
}

export async function api<T>(path: string, method = 'GET', payload?: object, signal?: AbortSignal): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' })
  if (method !== 'GET') {
    csrf ??= await api<Csrf>('/csrf')
    headers.set(csrf.headerName, csrf.token)
    if (payload) {
      headers.set('Content-Type', payload instanceof URLSearchParams ? 'application/x-www-form-urlencoded' : 'application/json')
    }
  }
  let response: Response
  try {
    response = await fetch('/api' + path, {
      method, headers, signal,
      body: payload instanceof URLSearchParams ? payload : payload && JSON.stringify(payload),
    })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new Error('Não foi possível conectar à oficina. Tente novamente.')
  }
  if (!response.ok) {
    if (response.status === 401 && path !== '/login' && path !== '/me') {
      csrf = undefined
      window.dispatchEvent(new Event('workshop-session-ended'))
    }
    if (response.status === 403) csrf = undefined
    const problem = await response.json().catch(() => null)
    throw new ApiError(response.status, problem?.detail ?? 'Não foi possível concluir a operação.')
  }
  if (path === '/login' || path === '/logout') csrf = undefined
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

type QueryState<T> = { data?: T; error?: Error; loading: boolean }

export function useQuery<T>(path: string | null) {
  const [revision, setRevision] = useState(0)
  const [result, setResult] = useState<{ key: string; state: QueryState<T> }>({
    key: '', state: { loading: true },
  })
  const key = path === null ? '' : path + '|' + revision
  useEffect(() => {
    if (path === null) return
    const controller = new AbortController()
    api<T>(path, 'GET', undefined, controller.signal).then(
      data => { if (!controller.signal.aborted) setResult({ key, state: { data, loading: false } }) },
      error => { if (!controller.signal.aborted) setResult({ key, state: { error, loading: false } }) },
    )
    return () => controller.abort()
  }, [key, path])
  return {
    ...(key === result.key ? result.state : { loading: true } as QueryState<T>),
    reload: () => setRevision(previous => previous + 1),
  }
}

export function useAction() {
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  async function run(work: () => Promise<void>, message = '') {
    setPending(true)
    setError('')
    setSuccess('')
    try {
      await work()
      setSuccess(message)
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : 'Não foi possível concluir a operação.')
    } finally {
      setPending(false)
    }
  }
  return { pending, error, success, run }
}
