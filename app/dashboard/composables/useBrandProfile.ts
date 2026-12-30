import { ref } from 'vue'

export interface BrandProfile {
  id: string
  name: string
  niche: string
  slogan: string
  hotline: string
  address: string
  website_or_shop_url?: string
  tiktok_shop_url?: string
  shopee_shop_url?: string
  main_products: string
  usp_highlights: string
  target_audience: string
  tone_of_voice: string
  tone_of_voice_display?: string
  custom_prompt_instructions: string
  system_prompt?: string
  effective_system_prompt?: string
  default_cta: string
  hook_style: string
  hook_style_display?: string
  default_voice: string
  voice_speed: number
  voice_pitch: string
  default_hashtags: string
  hashtags_common?: string
  hashtags_tiktok?: string
  hashtags_shopee?: string
  hashtags_facebook?: string
  hashtags_youtube?: string
  default_product_id: string
  default_product_title: string
  default_product_url?: string
  is_active: boolean
  is_default_template: boolean
  created_at: string
  updated_at: string
}

// Global shared state across components
const activeProfile = ref<BrandProfile | null>(null)
const profilesList = ref<BrandProfile[]>([])
const templatesList = ref<any[]>([])
const isLoadingProfile = ref(false)
const workspaceVersion = ref(0)

export const useBrandProfile = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase || 'http://localhost:8008'

  const fetchActiveProfile = async () => {
    try {
      isLoadingProfile.value = true
      let targetUrl = `${apiBase}/api/v1/profiles/active/`
      
      const storedId = typeof window !== 'undefined' ? localStorage.getItem('active_workspace_id') : null
      const headers: Record<string, string> = {}
      if (storedId) {
        headers['X-Workspace-Id'] = storedId
      }

      const res = await $fetch<BrandProfile>(targetUrl, { headers })
      if (res && res.id) {
        activeProfile.value = res
        if (typeof window !== 'undefined') {
          localStorage.setItem('active_workspace_id', res.id)
        }
      }
      return res
    } catch (err) {
      console.error('Lỗi tải Active BrandProfile:', err)
      return null
    } finally {
      isLoadingProfile.value = false
    }
  }

  const fetchProfiles = async () => {
    try {
      const res = await $fetch<any>(`${apiBase}/api/v1/profiles/`)
      profilesList.value = res?.results || res || []
      
      const storedId = typeof window !== 'undefined' ? localStorage.getItem('active_workspace_id') : null
      let active = null
      if (storedId) {
        active = profilesList.value.find(p => p.id === storedId)
      }
      if (!active) {
        active = profilesList.value.find(p => p.is_active)
      }
      if (active) {
        activeProfile.value = active
        if (typeof window !== 'undefined') {
          localStorage.setItem('active_workspace_id', active.id)
        }
      }
      return profilesList.value
    } catch (err) {
      console.error('Lỗi tải danh sách Brand Profiles:', err)
      return []
    }
  }

  const fetchTemplates = async () => {
    try {
      const res = await $fetch<any[]>(`${apiBase}/api/v1/profiles/templates/`)
      templatesList.value = res || []
      return templatesList.value
    } catch (err) {
      console.error('Lỗi tải danh sách Templates:', err)
      return []
    }
  }

  const activateProfile = async (profileId: string) => {
    try {
      isLoadingProfile.value = true
      const res = await $fetch<any>(`${apiBase}/api/v1/profiles/${profileId}/activate/`, {
        method: 'POST'
      })
      if (res?.profile) {
        activeProfile.value = res.profile
        if (typeof window !== 'undefined') {
          localStorage.setItem('active_workspace_id', res.profile.id)
        }
        workspaceVersion.value++
        await fetchProfiles()
      }
      return res
    } catch (err) {
      console.error('Lỗi kích hoạt Profile:', err)
      throw err
    } finally {
      isLoadingProfile.value = false
    }
  }

  return {
    activeProfile,
    profilesList,
    templatesList,
    isLoadingProfile,
    workspaceVersion,
    fetchActiveProfile,
    fetchProfiles,
    fetchTemplates,
    activateProfile
  }
}
