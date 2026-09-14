<template>
  <div class="space-y-8 max-w-7xl mx-auto">
    <!-- HERO WELCOME BANNER -->
    <div class="relative overflow-hidden rounded-2xl bg-gradient-to-r from-emerald-900/60 via-slate-900 to-slate-900 p-8 border border-emerald-500/20 shadow-xl">
      <div class="relative z-10 max-w-3xl">
        <span class="px-3 py-1 text-xs font-semibold uppercase tracking-wider rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
          Hệ Thống Đột Phá 2026
        </span>
        <h2 class="text-3xl font-extrabold text-white mt-3 leading-tight">
          Xưởng Sản Xuất Video & Quản Trị Bể Bạt PVC Thủy Sản
        </h2>
        <p class="text-slate-300 text-sm mt-2 leading-relaxed">
          Nền tảng xây dựng theo kiến trúc chuẩn mực (Django 5 Backend + Nuxt 3 Frontend + Docker DB độc lập).
          Tự động cắt lát, xáo trộn cảnh từ clip thực tế, sinh kịch bản voiceover chốt đơn, lách 100% bản quyền TikTok/Reels!
        </p>
        <div class="mt-6 flex items-center space-x-3">
          <NuxtLink to="/factory" class="px-5 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-xl text-sm shadow-lg shadow-emerald-500/25 transition-all">
            🎬 Vào Xưởng Tạo Video Ngay
          </NuxtLink>
          <a href="http://localhost:8000/admin/" target="_blank" class="px-5 py-2.5 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-xl text-sm border border-slate-700 transition-all">
            ⚙️ Mở Django Admin
          </a>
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
        <div class="text-2xl font-black text-white mt-3">{{ rawVideos.length }} clip</div>
        <p class="text-xs text-emerald-400 mt-1">Đã sẵn sàng để cắt trộn</p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Video Remix Thành Phẩm</span>
          <span class="text-xl">🎬</span>
        </div>
        <div class="text-2xl font-black text-white mt-3">{{ renderedVideos.length }} video</div>
        <p class="text-xs text-blue-400 mt-1">Chuẩn dọc 9:16 Full HD</p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 p-5 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-xs font-medium text-slate-400">Sản Phẩm Bể Bạt</span>
          <span class="text-xl">📦</span>
        </div>
        <div class="text-2xl font-black text-white mt-3">{{ products.length }} mẫu bể</div>
        <p class="text-xs text-purple-400 mt-1">Bể tròn, chữ nhật, rốn xả đáy</p>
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

<script setup>
const config = useRuntimeConfig()
const apiBase = config.public.apiBase

// Fetch state
const { data: rawData } = await useFetch(`${apiBase}/api/v1/videos/raw/`, { default: () => ({ results: [] }) })
const { data: renderedData } = await useFetch(`${apiBase}/api/v1/videos/rendered/`, { default: () => ({ results: [] }) })
const { data: productsData } = await useFetch(`${apiBase}/api/v1/products/`, { default: () => ({ results: [] }) })

const rawVideos = computed(() => rawData.value?.results || rawData.value || [])
const renderedVideos = computed(() => renderedData.value?.results || renderedData.value || [])
const products = computed(() => productsData.value?.results || productsData.value || [])

const formatVideoUrl = (raw) => {
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) return raw
  const clean = raw.startsWith('/') ? raw : `/${raw}`
  return `http://localhost:8000${clean}`
}
</script>
