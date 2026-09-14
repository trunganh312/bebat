<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-900/60 p-6 rounded-3xl border border-slate-800">
      <div>
        <div class="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-bold mb-2">
          <span>🛡️</span>
          <span>BẢNG QUY CÁCH TIÊU CHUẨN XƯỞNG BỂ BẠT TRỌNG TRUNG</span>
        </div>
        <h2 class="text-2xl md:text-3xl font-black text-white flex items-center">
          22 Quy Cách Bể Bạt PVC Xanh Bộ Đội
        </h2>
        <p class="text-slate-400 text-sm mt-1">
          Bạt PVC nguyên sinh 2 lớp dẻo dai, chống rách, bền bỉ 3-5 năm ngoài trời. Phục vụ nuôi lươn không bùn, ốc nhồi, cá, trữ nước.
        </p>
      </div>
      <div class="flex items-center space-x-3">
        <NuxtLink
          to="/factory"
          class="px-5 py-2.5 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-xs rounded-xl shadow-lg shadow-emerald-950 flex items-center space-x-2 transition-all"
        >
          <span>🎬</span>
          <span>Sản Xuất Video Loạt Mẫu Này</span>
        </NuxtLink>
        <a
          href="http://localhost:8000/admin/products/product/"
          target="_blank"
          class="px-4 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 font-bold text-xs rounded-xl border border-slate-700 transition-all flex items-center space-x-1.5"
        >
          <span>⚙️</span>
          <span>Django Admin</span>
        </a>
      </div>
    </div>

    <!-- FILTER TABS -->
    <div class="flex flex-wrap gap-2 items-center">
      <button
        v-for="tab in filterTabs"
        :key="tab.key"
        @click="activeFilter = tab.key"
        :class="[
          'px-4 py-2 rounded-xl text-xs font-bold transition-all flex items-center space-x-2 border',
          activeFilter === tab.key
            ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50 shadow-md shadow-emerald-950'
            : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'
        ]"
      >
        <span>{{ tab.icon }}</span>
        <span>{{ tab.label }}</span>
        <span class="ml-1 px-1.5 py-0.5 rounded-md bg-slate-800 text-[10px] text-slate-300">{{ getCountForFilter(tab.key) }}</span>
      </button>
    </div>

    <!-- PRODUCTS GRID -->
    <div v-if="filteredProducts.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
      <div
        v-for="prod in filteredProducts"
        :key="prod.id"
        class="bg-slate-950/80 border border-slate-800 hover:border-emerald-500/40 rounded-2xl p-5 flex flex-col justify-between space-y-4 hover:shadow-xl hover:shadow-emerald-950/20 transition-all group"
      >
        <div>
          <!-- Header Card -->
          <div class="flex items-center justify-between mb-3">
            <span class="text-[11px] font-bold px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              {{ prod.code }}
            </span>
            <span v-if="prod.volume_m3" class="text-[11px] font-mono font-semibold px-2 py-0.5 rounded bg-slate-800 text-teal-300">
              💧 ~{{ prod.volume_m3 }} m³
            </span>
          </div>

          <!-- Tên sản phẩm -->
          <h3 class="text-base font-extrabold text-white group-hover:text-emerald-400 transition-colors">
            {{ prod.name }}
          </h3>

          <!-- Thông số kỹ thuật -->
          <div class="mt-4 p-3 bg-slate-900/60 border border-slate-800/80 rounded-xl space-y-2 text-xs">
            <div class="flex justify-between items-center">
              <span class="text-slate-400">📐 Kích thước:</span>
              <span class="font-bold text-slate-100">{{ prod.dimensions || 'Gia công theo yêu cầu' }}</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-slate-400">🛡️ Chất liệu:</span>
              <span class="font-semibold text-emerald-300">{{ prod.thickness || 'PVC 2 lớp xanh bộ đội' }}</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-slate-400">🏭 Thương hiệu:</span>
              <span class="font-bold text-amber-400">Bể Bạt Trọng Trung</span>
            </div>
          </div>

          <!-- Mô tả ứng dụng -->
          <p class="text-xs text-slate-400 mt-3 line-clamp-3 leading-relaxed">
            {{ prod.description }}
          </p>
        </div>

        <!-- Action Footer (K CẦN GIÁ) -->
        <div class="pt-3 border-t border-slate-800/80 flex items-center justify-between gap-2">
          <span class="text-[11px] text-emerald-400 flex items-center space-x-1 font-medium">
            <span>✅</span>
            <span>Hàng sẵn tại xưởng</span>
          </span>
          <NuxtLink
            to="/factory"
            class="px-3.5 py-2 bg-slate-900 hover:bg-emerald-600 text-slate-300 hover:text-white font-bold text-xs rounded-xl border border-slate-700 hover:border-emerald-500 transition-all flex items-center space-x-1"
          >
            <span>🎬</span>
            <span>Tạo Video TikTok</span>
          </NuxtLink>
        </div>
      </div>
    </div>

    <div v-else class="p-12 text-center bg-slate-900/30 rounded-2xl border border-slate-800 text-slate-500 text-sm">
      Đang tải danh mục hoặc không tìm thấy mẫu phù hợp...
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase

const { data: productsData } = await useFetch(`${apiBase}/api/v1/products/`, {
  default: () => []
})

const products = computed(() => {
  if (Array.isArray(productsData.value)) {
    return productsData.value
  }
  return productsData.value?.results || []
})

const activeFilter = ref('all')

const filterTabs = [
  { key: 'all', label: 'Tất Cả Mẫu', icon: '📦' },
  { key: 'h05', label: 'Bể Cao 0.5m (Ốc / Lươn con)', icon: '🐌' },
  { key: 'h07', label: 'Bể Cao 0.7m (Nuôi Lươn)', icon: '🌊' },
  { key: 'h10', label: 'Bể Cao 1.0m (Nuôi Cá / Trữ nước)', icon: '🐟' },
  { key: 'other', label: 'Khác & Phụ Kiện', icon: '🔧' },
]

const filteredProducts = computed(() => {
  if (activeFilter.value === 'all') return products.value
  if (activeFilter.value === 'h05') {
    return products.value.filter(p => p.code?.includes('0.5') || p.dimensions?.includes('0.5'))
  }
  if (activeFilter.value === 'h07') {
    return products.value.filter(p => p.code?.includes('0.7') || p.dimensions?.includes('0.7'))
  }
  if (activeFilter.value === 'h10') {
    return products.value.filter(p => p.code?.includes('x1') || p.dimensions?.includes('1.0m') || p.dimensions?.includes('1m'))
  }
  return products.value.filter(p =>
    !p.code?.includes('0.5') &&
    !p.code?.includes('0.7') &&
    !p.code?.includes('x1')
  )
})

const getCountForFilter = (filterKey) => {
  if (filterKey === 'all') return products.value.length
  if (filterKey === 'h05') {
    return products.value.filter(p => p.code?.includes('0.5') || p.dimensions?.includes('0.5')).length
  }
  if (filterKey === 'h07') {
    return products.value.filter(p => p.code?.includes('0.7') || p.dimensions?.includes('0.7')).length
  }
  if (filterKey === 'h10') {
    return products.value.filter(p => p.code?.includes('x1') || p.dimensions?.includes('1.0m') || p.dimensions?.includes('1m')).length
  }
  return products.value.filter(p =>
    !p.code?.includes('0.5') &&
    !p.code?.includes('0.7') &&
    !p.code?.includes('x1')
  ).length
}
</script>

