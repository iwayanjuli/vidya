export interface ToastMessage {
  id: number
  type: 'success' | 'error' | 'info'
  message: string
}

export const useToast = () => {
  const toasts = useState<ToastMessage[]>('vidya_toasts', () => [])

  const notify = (message: string, type: 'success' | 'error' | 'info' = 'info') => {
    const id = Date.now() + Math.floor(Math.random() * 1000)
    toasts.value.push({ id, type, message })
    setTimeout(() => {
      toasts.value = toasts.value.filter((t) => t.id !== id)
    }, 4500)
  }

  const dismiss = (id: number) => {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  return { toasts, notify, dismiss }
}
