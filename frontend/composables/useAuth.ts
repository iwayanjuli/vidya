export interface UserProfile {
  id: string
  email: string
  full_name: string
  role: 'learner' | 'educator' | 'expert_reviewer' | 'admin'
  knowledge_level: 'beginner' | 'intermediate' | 'advanced'
  bio?: string | null
  institution?: string | null
  preferences: Record<string, any>
  is_active: boolean
  created_at: string
}

export const useAuth = () => {
  const token = useState<string | null>('vidya_token', () => {
    if (import.meta.client) {
      return localStorage.getItem('vidya_access_token')
    }
    return null
  })

  const user = useState<UserProfile | null>('vidya_user', () => {
    if (import.meta.client) {
      const raw = localStorage.getItem('vidya_user_profile')
      if (raw) {
        try {
          return JSON.parse(raw)
        } catch {
          return null
        }
      }
    }
    return null
  })

  const setSession = (accessToken: string, profile: UserProfile) => {
    token.value = accessToken
    user.value = profile
    if (import.meta.client) {
      localStorage.setItem('vidya_access_token', accessToken)
      localStorage.setItem('vidya_user_profile', JSON.stringify(profile))
    }
  }

  const updateStoredUser = (profile: UserProfile) => {
    user.value = profile
    if (import.meta.client) {
      localStorage.setItem('vidya_user_profile', JSON.stringify(profile))
    }
  }

  const clearSession = () => {
    token.value = null
    user.value = null
    if (import.meta.client) {
      localStorage.removeItem('vidya_access_token')
      localStorage.removeItem('vidya_user_profile')
    }
  }

  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isReviewerOrAdmin = computed(() =>
    ['admin', 'expert_reviewer', 'educator'].includes(user.value?.role || '')
  )

  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    isReviewerOrAdmin,
    setSession,
    updateStoredUser,
    clearSession
  }
}
