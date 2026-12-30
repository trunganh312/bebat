import { ref, computed } from 'vue'

export interface VoiceItem {
  id: string
  name: string
  gender: 'male' | 'female' | 'neutral'
  region: string
  style: string
  style_display: string
  description: string
  featured: number
  badge: string
  engine: 'vieneu' | 'clone' | 'edge_tts'
  aliases?: string[]
}

// Fallback dự phòng nếu backend chưa kịp response hoặc offline
const FALLBACK_VOICES: VoiceItem[] = [
  {
    id: 'Adam bựa',
    name: 'Adam bựa (Nam · Miền Bắc)',
    gender: 'male',
    region: 'Miền Bắc',
    style: 'bua_viral',
    style_display: 'Hài hước, giật gân (Viral TikTok)',
    description: 'Nam · Bắc · Phong cách tự nhiên, hài hước giật gân',
    featured: 1,
    badge: '🔥 Hot Viral',
    engine: 'vieneu',
    aliases: []
  },
  {
    id: 'Trúc Ly',
    name: 'Trúc Ly (Nữ · Miền Bắc)',
    gender: 'female',
    region: 'Miền Bắc',
    style: 'tu_nhien',
    style_display: 'Tự nhiên, đời thường',
    description: 'Nữ · Bắc · Phong cách tự nhiên, trong trẻo ngọt ngào',
    featured: 2,
    badge: '🌟 Ngọt ngào',
    engine: 'vieneu',
    aliases: []
  },
  {
    id: 'Thiện Minh',
    name: 'Thiện Minh (Nam · Miền Bắc)',
    gender: 'male',
    region: 'Miền Bắc',
    style: 'doc_truyen',
    style_display: 'Kể chuyện, trầm ấm',
    description: 'Nam · Bắc · Phong cách kể chuyện, phóng sự sâu lắng',
    featured: 3,
    badge: '🎙️ Kể chuyện',
    engine: 'vieneu',
    aliases: ['Anh Khôi']
  },
  {
    id: 'vi-VN-NamMinhNeural',
    name: 'Nam Minh (Nam · Miền Bắc)',
    gender: 'male',
    region: 'Miền Bắc',
    style: 'chinh_luan',
    style_display: 'Hào sảng, uy tín',
    description: 'Nam · Bắc · Giọng đọc báo giá, kỹ thuật uy tín',
    featured: 30,
    badge: '⚡ Chuẩn AI',
    engine: 'edge_tts',
    aliases: []
  },
  {
    id: 'vi-VN-HoaiMyNeural',
    name: 'Hoài My (Nữ · Miền Bắc)',
    gender: 'female',
    region: 'Miền Bắc',
    style: 'nhe_nhang',
    style_display: 'Nhẹ nhàng, truyền cảm',
    description: 'Nữ · Bắc · Giọng đọc tâm sự chia sẻ',
    featured: 31,
    badge: '⚡ Chuẩn AI',
    engine: 'edge_tts',
    aliases: []
  }
]

// Global state chia sẻ giữa các trang
const voicesList = ref<VoiceItem[]>([])
const isLoadingVoices = ref(false)
const hasLoadedVoices = ref(false)

export const useVoices = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase || 'http://localhost:8008'

  const fetchVoices = async (force = false) => {
    if (hasLoadedVoices.value && voicesList.value.length > 0 && !force) {
      return voicesList.value
    }

    isLoadingVoices.value = true
    try {
      const res = await $fetch<any>(`${apiBase}/api/v1/tts/voices/`)
      if (res && res.voices && Array.isArray(res.voices) && res.voices.length > 0) {
        voicesList.value = res.voices
        hasLoadedVoices.value = true
        return res.voices
      }
    } catch (err) {
      console.error('Lỗi khi tải danh sách giọng đọc từ API:', err)
      if (voicesList.value.length === 0) {
        voicesList.value = FALLBACK_VOICES
      }
    } finally {
      isLoadingVoices.value = false
    }

    return voicesList.value
  }

  const getVoiceById = (id: string): VoiceItem | undefined => {
    if (!id) return undefined
    const list = voicesList.value.length > 0 ? voicesList.value : FALLBACK_VOICES
    return list.find(v => v.id === id || v.aliases?.includes(id))
  }

  const getVoiceLabel = (id: string): string => {
    const v = getVoiceById(id)
    if (!v) return id
    const genderIcon = v.gender === 'female' ? '👩' : (v.gender === 'male' ? '👨' : '🎙️')
    return `${genderIcon} ${v.name} (${v.badge || v.region})`
  }

  return {
    voices: computed(() => voicesList.value.length > 0 ? voicesList.value : FALLBACK_VOICES),
    isLoadingVoices,
    hasLoadedVoices,
    fetchVoices,
    getVoiceById,
    getVoiceLabel
  }
}
