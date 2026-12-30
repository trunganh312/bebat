import { ref } from 'vue'

export interface ToastItem {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title?: string
  message: string
  duration?: number
  timerId?: any
}

// State lưu danh sách Toast toàn cục (Singleton reactive)
const toasts = ref<ToastItem[]>([])

export const useToast = () => {
  const removeToast = (id: string) => {
    const idx = toasts.value.findIndex(t => t.id === id)
    if (idx !== -1) {
      if (toasts.value[idx].timerId) {
        clearTimeout(toasts.value[idx].timerId)
      }
      toasts.value.splice(idx, 1)
    }
  }

  const addToast = (params: {
    type?: 'success' | 'error' | 'warning' | 'info'
    title?: string
    message: string
    duration?: number
  }) => {
    const id = Math.random().toString(36).substring(2, 9)
    const type = params.type || 'info'
    const duration = params.duration !== undefined ? params.duration : 3800

    const item: ToastItem = {
      id,
      type,
      title: params.title,
      message: params.message,
      duration
    }

    if (duration > 0 && typeof window !== 'undefined') {
      item.timerId = setTimeout(() => {
        removeToast(id)
      }, duration)
    }

    // Giới hạn tối đa 5 toast trên màn hình để không choán không gian
    if (toasts.value.length >= 5) {
      toasts.value.shift()
    }

    toasts.value.push(item)
    return id
  }

  const success = (message: string, title?: string, duration?: number) => {
    return addToast({ type: 'success', title: title || 'Thành công', message, duration })
  }

  const error = (message: string, title?: string, duration?: number) => {
    return addToast({ type: 'error', title: title || 'Có lỗi xảy ra', message, duration: duration || 5000 })
  }

  const warning = (message: string, title?: string, duration?: number) => {
    return addToast({ type: 'warning', title: title || 'Chú ý', message, duration: duration || 4500 })
  }

  const info = (message: string, title?: string, duration?: number) => {
    return addToast({ type: 'info', title: title || 'Thông báo', message, duration })
  }

  return {
    toasts,
    addToast,
    removeToast,
    success,
    error,
    warning,
    info
  }
}
