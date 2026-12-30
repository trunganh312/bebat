<template>
  <div class="space-y-8 max-w-7xl mx-auto">
    <!-- HERO WELCOME BANNER -->
    <div class="relative overflow-hidden rounded-2xl bg-gradient-to-r from-emerald-900/60 via-slate-900 to-slate-900 p-8 border border-emerald-500/20 shadow-xl">
      <div class="relative z-10 max-w-3xl">
        <span class="px-3 py-1 text-xs font-semibold uppercase tracking-wider rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
          Hệ Thống Đột Phá 2026
        </span>
        <h2 class="text-3xl font-extrabold text-white mt-3 leading-tight">
          Xưởng Sản Xuất Video Bán Hàng & Đăng Đa Kênh Tự Động (9:16)
        </h2>
        <p class="text-slate-300 text-sm mt-2 leading-relaxed">
          Nền tảng tự động hóa video ngắn đa ngành hàng: Tự động cắt lát xào trộn clip, đè giọng đọc AI truyền cảm, gắn hook CapCut và xuất bản thẳng lên TikTok Shop, Shopee Video, Facebook Reels, YouTube Shorts!
        </p>
        <div class="mt-6 flex flex-wrap items-center gap-3">
          <NuxtLink to="/factory" class="px-5 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-xl text-sm shadow-lg shadow-emerald-500/25 transition-all">
            🎬 Vào Xưởng Tạo Video Ngay
          </NuxtLink>
          <NuxtLink to="/tasks" class="px-5 py-2.5 bg-gradient-to-r from-purple-500 to-indigo-500 hover:from-purple-400 hover:to-indigo-400 text-white font-bold rounded-xl text-sm shadow-lg shadow-purple-500/25 transition-all flex items-center space-x-1.5">
            <span>📋</span>
            <span>Trung Tâm Quản Lý Tác Vụ</span>
          </NuxtLink>
          <NuxtLink to="/profiles" class="px-5 py-2.5 bg-slate-800 hover:bg-slate-700 text-teal-300 font-bold rounded-xl text-sm border border-teal-500/30 transition-all flex items-center space-x-1.5">
            <span>🏪</span>
            <span>Cấu Hình Shop Đa Ngành</span>
          </NuxtLink>
        </div>
      </div>
    </div>

    <!-- METRICS CARDS -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-5">
      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Footage Gốc Có Sẵn</span>
          <span class="text-xl">📁</span>
        </div>
        <div class="text-2xl font-black text-white mt-3">{{ rawCount }} clip</div>
        <p class="text-xs text-emerald-400 mt-1">Đã sẵn sàng để cắt trộn</p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Video Remix Thành Phẩm</span>
          <span class="text-xl">🎬</span>
        </div>
        <div class="text-2xl font-black text-white mt-3">{{ renderedCount }} video</div>
        <p class="text-xs text-blue-400 mt-1">Chuẩn dọc 9:16 Full HD</p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Sản Phẩm Gian Hàng</span>
          <span class="text-xl">📦</span>
        </div>
        <div class="text-2xl font-black text-white mt-3">{{ productsCount }} mặt hàng</div>
        <p class="text-xs text-purple-400 mt-1 truncate">{{ activeProfile?.name || 'Shop hiện tại' }}</p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Trạng Thái Hệ Thống</span>
          <span class="text-xl">🛡️</span>
        </div>
        <div class="text-2xl font-black text-emerald-400 mt-3">Ổn Định 100%</div>
        <p class="text-xs text-slate-400 mt-1">DB Postgres 5433 cô lập</p>
      </div>
    </div>

    <!-- RECENT REMIX VIDEOS -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6">
      <div class="flex items-center justify-between mb-6">
        <div>
          <h3 class="text-lg font-bold text-white">Video Thành Phẩm Mới Xuất Xưởng</h3>
          <p class="text-xs text-slate-400 mt-0.5">Các video remix cắt lát lách bản quyền có thể đăng ngay lên TikTok / Reels</p>
        </div>
        <NuxtLink to="/factory" class="text-xs text-emerald-400 hover:underline font-semibold">
          + Tạo thêm video
        </NuxtLink>
      </div>

      <div v-if="renderedVideos.length === 0" class="py-12 text-center text-slate-500 border border-dashed border-slate-800 rounded-xl">
        <span class="text-3xl">🎬</span>
        <p class="text-sm mt-2 font-medium">Chưa có video thành phẩm nào được render.</p>
        <NuxtLink to="/factory" class="inline-block mt-3 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-lg">
          Vào Xưởng Bấm Tạo Ngay
        </NuxtLink>
      </div>

      <div v-else class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div v-for="video in renderedVideos" :key="video.id" class="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden flex flex-col justify-between">
          <div class="aspect-[9/16] bg-black relative max-h-[380px]">
            <video :src="formatVideoUrl(video.file_url || video.file)" controls playsinline class="w-full h-full object-cover"></video>
          </div>
          <div class="p-4 flex-1 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between text-xs text-slate-400 mb-1.5">
                <span class="font-mono text-emerald-400 font-semibold">{{ video.duration.toFixed(1) }}s</span>
                <span>{{ video.slices_count }} lát cắt trộn</span>
              </div>
              <h4 class="text-sm font-bold text-white line-clamp-2">{{ video.title }}</h4>
            </div>
            <div class="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between">
              <span class="text-[11px] text-slate-400">{{ video.voice_used.split('-')[2] || 'Nam Minh' }}</span>
              <a :href="formatVideoUrl(video.file_url || video.file)" download target="_blank" class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-emerald-400 font-semibold text-xs rounded-lg border border-slate-700">
                ⬇️ Tải MP4
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import { useBrandProfile } from '~/composables/useBrandProfile'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase
const { activeProfile, workspaceVersion } = useBrandProfile()

const workspaceHeaders = computed(() => {
  return activeProfile.value?.id ? { 'X-Workspace-Id': activeProfile.value.id } : {}
})

// Fetch state
const { data: rawData, refresh: refreshRaw } = await useFetch(`${apiBase}/api/v1/videos/raw/`, {
  headers: workspaceHeaders,
  default: () => ({ results: [] })
})
const { data: renderedData, refresh: refreshRendered } = await useFetch(`${apiBase}/api/v1/videos/rendered/`, {
  headers: workspaceHeaders,
  default: () => ({ results: [] })
})

watch(workspaceVersion, async () => {
  await Promise.all([
    refreshRaw(),
    refreshRendered()
  ])
})

const rawVideos = computed(() => rawData.value?.results || rawData.value || [])
const rawCount = computed(() => rawData.value?.count ?? rawVideos.value.length)
const renderedVideos = computed(() => renderedData.value?.results || renderedData.value || [])
const renderedCount = computed(() => renderedData.value?.count ?? renderedVideos.value.length)

const formatVideoUrl = (raw: string | null) => {
  if (!raw) return ''
  let clean = raw
  if (clean.includes('/media/')) {
    clean = '/media/' + clean.split('/media/')[1]
  } else if (!clean.startsWith('/')) {
    clean = `/${clean}`
  }
  return `${apiBase}${clean}`
}
</script>
