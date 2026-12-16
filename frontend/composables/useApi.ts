export const useApi = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase as string
  const { token, clearSession } = useAuth()
  const router = useRouter()

  const apiFetch = async <T = any>(
    path: string,
    options: RequestInit & { bodyObj?: any } = {}
  ): Promise<T> => {
    const headers: Record<string, string> = {
      ...(options.headers as Record<string, string> || {})
    }
    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }
    let body = options.body
    if (options.bodyObj !== undefined) {
      headers['Content-Type'] = 'application/json'
      body = JSON.stringify(options.bodyObj)
    }

    const res = await fetch(`${apiBase}${path}`, {
      ...options,
      headers,
      body
    })

    if (res.status === 401 && !path.startsWith('/auth/login')) {
      clearSession()
      router.push('/login')
      throw new Error('Sesi berakhir, silakan masuk kembali.')
    }

    if (!res.ok) {
      let errMsg = `Permintaan gagal (${res.status})`
      try {
        const errJson = await res.json()
        errMsg = errJson.detail || errJson.message || errMsg
      } catch {
        // ignore JSON parse error
      }
      throw new Error(errMsg)
    }

    return (await res.json()) as T
  }

  const apiStreamTutor = async (
    payload: {
      query: string
      conversation_id?: string | null
      knowledge_level?: string
      pillar_filter?: string | null
      allow_monitoring?: boolean
    },
    handlers: {
      onMeta?: (meta: any) => void
      onToken?: (delta: string) => void
      onDone?: (donePayload: any) => void
    }
  ) => {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json'
    }
    if (token.value) {
      headers['Authorization'] = `Bearer ${token.value}`
    }

    const res = await fetch(`${apiBase}/tutor/stream`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload)
    })

    if (!res.ok || !res.body) {
      let errMsg = 'Gagal menghubungkan streaming AI Tutor.'
      try {
        const errJson = await res.json()
        errMsg = errJson.detail || errMsg
      } catch {}
      throw new Error(errMsg)
    }

    const reader = res.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let buffer = ''

    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const events = buffer.split('\n\n')
      buffer = events.pop() || ''

      for (const evt of events) {
        const line = evt.trim()
        if (!line.startsWith('data:')) continue
        const jsonStr = line.slice(5).trim()
        if (!jsonStr) continue
        try {
          const parsed = JSON.parse(jsonStr)
          if (parsed.type === 'meta') handlers.onMeta?.(parsed)
          else if (parsed.type === 'token') handlers.onToken?.(parsed.delta || '')
          else if (parsed.type === 'done') handlers.onDone?.(parsed)
        } catch {
          // ignore partial event
        }
      }
    }
  }

  return { apiBase, apiFetch, apiStreamTutor }
}
