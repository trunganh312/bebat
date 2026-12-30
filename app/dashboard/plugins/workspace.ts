import { defineNuxtPlugin } from '#app'
import { useBrandProfile } from '~/composables/useBrandProfile'

export default defineNuxtPlugin((nuxtApp) => {
  const { activeProfile } = useBrandProfile()

  // Ghi đè hoặc mở rộng $fetch để tự động truyền header X-Workspace-Id
  const originalFetch = globalThis.$fetch

  globalThis.$fetch = originalFetch.create({
    onRequest({ request, options }) {
      let workspaceId = ''
      if (process.client) {
        workspaceId = localStorage.getItem('active_workspace_id') || ''
      }
      if (!workspaceId && activeProfile.value?.id) {
        workspaceId = activeProfile.value.id
      }

      if (workspaceId) {
        options.headers = options.headers || {}
        if (options.headers instanceof Headers) {
          options.headers.set('X-Workspace-Id', workspaceId)
        } else if (Array.isArray(options.headers)) {
          options.headers.push(['X-Workspace-Id', workspaceId])
        } else {
          (options.headers as Record<string, string>)['X-Workspace-Id'] = workspaceId
        }
      }
    }
  })
})
