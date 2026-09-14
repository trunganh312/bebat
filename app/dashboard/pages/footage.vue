<template>
  <div class="max-w-6xl mx-auto space-y-6 pb-20">
    <!-- HEADER TỔNG -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-950 p-6 rounded-2xl border border-slate-800 shadow-xl">
      <div>
        <div class="flex items-center space-x-2.5">
          <span class="text-3xl">📦</span>
          <h2 class="text-2xl font-black text-white tracking-tight">
            Kho Video Bể Bạt Trọng Trung
          </h2>
        </div>
        <p class="text-slate-400 text-xs md:text-sm mt-1.5 leading-relaxed">
          Quản lý tập trung <strong>2 danh sách</strong>: Danh sách video cào làm nguyên liệu & Danh sách video hoàn chỉnh đã cook từ AI đóng gói sẵn Caption để đăng TikTok!
        </p>
      </div>
      <div class="flex items-center space-x-3 shrink-0">
        <NuxtLink
          to="/factory"
          class="px-4 py-2.5 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-2 cursor-pointer"
        >
          <span>🎬</span>
          <span>Vào Xưởng Cook Video</span>
        </NuxtLink>
      </div>
    </div>

    <!-- BỘ CHUYỂN ĐỔI 2 DANH SÁCH (2 TABS) -->
    <div class="bg-slate-950 border border-slate-800 p-2 rounded-2xl flex flex-wrap gap-2">
      <!-- TAB 1: VIDEO COOK TỪ AI -->
      <button
        type="button"
        @click="activeTab = 'rendered'"
        class="flex-1 min-w-[220px] py-3.5 px-4 rounded-xl text-xs font-black transition-all flex items-center justify-center space-x-2 cursor-pointer"
        :class="activeTab === 'rendered' ? 'bg-gradient-to-r from-amber-500 to-orange-500 text-slate-950 shadow-lg shadow-orange-500/20' : 'text-slate-400 hover:text-white hover:bg-slate-900'"
      >
        <span class="text-base">🎬</span>
        <span>1. KHO VIDEO ĐÃ COOK TỪ AI (ĐÓNG GÓI ĐĂNG NGAY)</span>
        <span class="px-2 py-0.5 rounded-full text-[11px] font-bold" :class="activeTab === 'rendered' ? 'bg-slate-950/30 text-slate-950' : 'bg-slate-800 text-slate-300'">
          {{ renderedStats?.total ?? renderedTotalCount }}
        </span>
      </button>

      <!-- TAB 2: VIDEO CRAWL & FOOTAGE GỐC -->
      <button
        type="button"
        @click="activeTab = 'crawl'"
        class="flex-1 min-w-[220px] py-3.5 px-4 rounded-xl text-xs font-black transition-all flex items-center justify-center space-x-2 cursor-pointer"
        :class="activeTab === 'crawl' ? 'bg-emerald-500 text-slate-950 shadow-lg shadow-emerald-500/20' : 'text-slate-400 hover:text-white hover:bg-slate-900'"
      >
        <span class="text-base">🕷️</span>
        <span>2. KHO VIDEO CRAWL & NGUYÊN LIỆU THÔ</span>
        <span class="px-2 py-0.5 rounded-full text-[11px] font-bold" :class="activeTab === 'crawl' ? 'bg-slate-950/30 text-slate-950' : 'bg-slate-800 text-slate-300'">
          {{ rawStats?.total ?? rawTotalCount }}
        </span>
      </button>
    </div>

    <!-- ===================================================================== -->
    <!-- DANH SÁCH 1: KHO VIDEO ĐÃ COOK TỪ AI (ĐÓNG GÓI ĐẦY ĐỦ CAPTION)       -->
    <!-- ===================================================================== -->
    <div v-if="activeTab === 'rendered'" class="space-y-6">
      <!-- THANH TÌM KIẾM & BỘ LỌC ĐÃ ĐĂNG -->
      <div class="bg-slate-950 border border-slate-800 p-4 rounded-2xl flex flex-wrap items-center justify-between gap-4">
        <div class="flex items-center space-x-2 flex-1 min-w-[240px]">
          <span class="text-slate-500 text-sm">🔍</span>
          <input
            type="text"
            v-model="searchRendered"
            placeholder="Tìm kiếm theo tiêu đề video thành phẩm..."
            class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-slate-200 focus:border-amber-500 focus:outline-none"
          />
        </div>

        <div class="flex items-center flex-wrap gap-2">
          <button
            type="button"
            @click="filterPublished = 'all'"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer"
            :class="filterPublished === 'all' ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-white'"
          >
            Tất Cả ({{ renderedStats?.total ?? renderedTotalCount }})
          </button>
          <button
            type="button"
            @click="filterPublished = 'unpublished'"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer"
            :class="filterPublished === 'unpublished' ? 'bg-rose-500 text-white font-bold' : 'bg-slate-900 text-slate-400 hover:text-white'"
          >
            🔴 Chưa Đăng ({{ renderedStats?.unpublished ?? 0 }})
          </button>
          <button
            type="button"
            @click="filterPublished = 'published'"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer"
            :class="filterPublished === 'published' ? 'bg-emerald-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-white'"
          >
            🟢 Đã Đăng ({{ renderedStats?.published ?? 0 }})
          </button>

          <div class="flex items-center space-x-1.5 text-xs text-slate-400 ml-2">
            <span>Hiển thị:</span>
            <select
              v-model="renderedPageSize"
              class="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-xs text-slate-200 focus:outline-none cursor-pointer"
            >
              <option :value="12">12 video / trang</option>
              <option :value="24">24 video / trang</option>
              <option :value="48">48 video / trang</option>
            </select>
          </div>
        </div>
      </div>

      <!-- EMPTY STATE KHO ĐÃ COOK -->
      <div v-if="filteredRendered.length === 0" class="py-20 text-center text-slate-500 bg-slate-950 border border-dashed border-slate-800 rounded-2xl space-y-3">
        <span class="text-5xl">🎬</span>
        <p class="text-base font-bold text-slate-300">Chưa có video thành phẩm nào trong mục này!</p>
        <p class="text-xs text-slate-500 max-w-md mx-auto">
          Bà con vào <strong>Xưởng Cắt Trộn Video</strong> để bấm Cook hoặc chạy Flow đi ngủ để hệ thống tự động đóng gói video thành phẩm nhé.
        </p>
        <NuxtLink
          to="/factory"
          class="inline-flex items-center px-4 py-2.5 bg-amber-500 hover:bg-amber-400 text-slate-950 font-black text-xs rounded-xl shadow-lg transition-all"
        >
          Sang Xưởng Cook Video Ngay →
        </NuxtLink>
      </div>

      <!-- DANH SÁCH VIDEO ĐÓNG GÓI HOÀN CHỈNH (GRID 2 CỘT RỘNG RÃI) -->
      <div v-else class="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div
          v-for="item in filteredRendered"
          :key="item.id"
          class="bg-slate-950 border border-slate-800 hover:border-slate-700 rounded-3xl overflow-hidden p-5 flex flex-col md:flex-row gap-5 transition-all shadow-xl"
        >
          <!-- CỘT TRÁI: VIDEO PLAYER 9:16 -->
          <div class="w-full md:w-48 shrink-0 flex flex-col items-center justify-between">
            <div class="w-full aspect-[9/16] bg-black rounded-2xl overflow-hidden relative shadow-inner flex items-center justify-center group">
              <video
                :src="formatVideoUrl(item.file_url || item.file)"
                controls
                preload="metadata"
                playsinline
                class="w-full h-full object-contain"
              ></video>
              <button
                type="button"
                @click="openFullPreview(item)"
                class="absolute bottom-2 right-2 px-2 py-1 bg-slate-950/80 hover:bg-amber-500 hover:text-slate-950 text-slate-300 text-[10px] font-bold rounded-lg border border-slate-700 transition-all opacity-0 group-hover:opacity-100 flex items-center space-x-1 cursor-pointer"
              >
                <span>🔍 Phóng To</span>
              </button>
            </div>

            <!-- TRẠNG THÁI ĐĂNG TIKTOK -->
            <button
              type="button"
              @click="togglePublish(item)"
              class="w-full mt-3 py-2 px-3 rounded-xl text-xs font-bold transition-all flex items-center justify-center space-x-1.5 cursor-pointer border"
              :class="item.is_published ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/20' : 'bg-rose-500/10 text-rose-300 border-rose-500/30 hover:bg-rose-500/20'"
              :title="item.is_published ? 'Bấm để đổi về Chưa Đăng' : 'Bấm để đánh dấu ĐÃ ĐĂNG'"
            >
              <span>{{ item.is_published ? '🟢 ĐÃ ĐĂNG TIKTOK' : '🔴 CHƯA ĐĂNG' }}</span>
            </button>
          </div>

          <!-- CỘT PHẢI: THÔNG TIN ĐÓNG GÓI & CAPTION FULL ĐỂ ĐĂNG BÀI -->
          <div class="flex-1 flex flex-col justify-between space-y-3.5">
            <!-- TIÊU ĐỀ & THÔNG SỐ -->
            <div>
              <div class="flex items-center justify-between text-xs text-slate-400 mb-1.5">
                <div class="flex items-center space-x-1.5">
                  <span class="px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 font-mono font-bold border border-amber-500/20 text-[11px]">
                    ⏱️ {{ item.duration ? item.duration.toFixed(1) + 's' : '40s' }}
                  </span>
                  <span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono text-[11px]">
                    ✂️ {{ item.slices_count || 6 }} lát cắt
                  </span>
                </div>
                <span class="text-[11px] text-slate-500 font-mono">
                  {{ formatDate(item.created_at) }}
                </span>
              </div>

              <h3 class="font-black text-white text-sm leading-snug line-clamp-2" :title="item.title">
                {{ item.title }}
              </h3>
            </div>

            <!-- HỘP CAPTION FULL ĐÓNG GÓI SẴN SÀNG -->
            <div class="bg-slate-900/90 border border-slate-800 rounded-2xl p-3.5 space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-bold text-amber-400 flex items-center space-x-1">
                  <span>📝</span>
                  <span>Caption Đăng Bài Chuẩn SEO (Bạt 5 Zem + Van Xả Đáy):</span>
                </span>
                <span class="text-[10px] text-slate-500">Chuẩn thuật toán TikTok</span>
              </div>

              <textarea
                readonly
                rows="5"
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-2.5 text-[11px] text-slate-300 leading-relaxed font-sans focus:outline-none select-all"
                :value="item.caption || getDefaultCaption(item.title)"
              ></textarea>

              <button
                type="button"
                @click="copyTextToClipboard(item.caption || getDefaultCaption(item.title))"
                class="w-full py-2.5 bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-400 hover:to-orange-400 text-slate-950 font-black text-xs rounded-xl shadow-md transition-all flex items-center justify-center space-x-1.5 cursor-pointer"
              >
                <span>📋</span>
                <span>1-CLICK SAO CHÉP TOÀN BỘ CAPTION & TAGS ĐỂ ĐĂNG</span>
              </button>
            </div>

            <!-- NÚT CẮT, NÚT TẢI & NÚT XÓA -->
            <div class="flex items-center justify-between pt-1 border-t border-slate-800/80 flex-wrap gap-2">
              <div class="flex items-center space-x-2">
                <button
                  type="button"
                  @click="openTrimmer(item, 'rendered')"
                  class="px-3 py-2 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 text-xs font-bold rounded-xl flex items-center space-x-1.5 cursor-pointer transition-all"
                  title="Cắt lấy đoạn ưng ý, bỏ đoạn thừa của video cook này"
                >
                  <span>✂️</span>
                  <span>Cắt Video Cook</span>
                </button>

                <a
                  :href="formatVideoUrl(item.file_url || item.file)"
                  download
                  target="_blank"
                  class="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-black text-xs rounded-xl shadow-md transition-all flex items-center space-x-1 cursor-pointer"
                >
                  <span>⬇️</span>
                  <span>Tải MP4</span>
                </a>
              </div>

              <button
                type="button"
                @click="deleteRenderedVideo(item)"
                class="px-3 py-2 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 text-xs font-semibold rounded-xl border border-rose-500/30 transition-all flex items-center space-x-1 cursor-pointer"
                title="Xóa video thành phẩm này khỏi kho"
              >
                <span>🗑️</span>
                <span>Xóa Khỏi Kho</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- THANH PHÂN TRANG TAB 1 (VIDEO COOK THÀNH PHẨM) -->
      <div v-if="renderedTotalPages > 1" class="flex flex-col sm:flex-row items-center justify-between gap-4 bg-slate-950 border border-slate-800 p-4 rounded-2xl shadow-xl">
        <div class="text-xs text-slate-400">
          Hiển thị <strong class="text-white">{{ renderedVideos.length > 0 ? (renderedPage - 1) * renderedPageSize + 1 : 0 }}</strong> - <strong class="text-white">{{ Math.min(renderedPage * renderedPageSize, renderedTotalCount) }}</strong> trên tổng số <strong class="text-amber-400 font-bold">{{ renderedTotalCount }}</strong> video thành phẩm
        </div>

        <div class="flex items-center space-x-1.5 flex-wrap">
          <button
            type="button"
            @click="renderedPage > 1 && (renderedPage--)"
            :disabled="renderedPage === 1"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-300 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-all"
          >
            ← Trước
          </button>

          <template v-for="(p, idx) in getVisiblePages(renderedPage, renderedTotalPages)" :key="idx">
            <span v-if="p === '...'" class="px-2 text-slate-500 text-xs font-mono">...</span>
            <button
              v-else
              type="button"
              @click="renderedPage = p"
              class="w-8 h-8 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center justify-center border"
              :class="renderedPage === p ? 'bg-amber-500 text-slate-950 border-amber-400 shadow-md shadow-amber-500/20 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white hover:border-slate-700'"
            >
              {{ p }}
            </button>
          </template>

          <button
            type="button"
            @click="renderedPage < renderedTotalPages && (renderedPage++)"
            :disabled="renderedPage === renderedTotalPages"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-300 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-all"
          >
            Sau →
          </button>
        </div>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- DANH SÁCH 2: KHO VIDEO CRAWL & NGUYÊN LIỆU THÔ                        -->
    <!-- ===================================================================== -->
    <div v-if="activeTab === 'crawl'" class="space-y-6">
      <!-- THANH TÌM KIẾM & BỘ CHỌN SỐ LƯỢNG TRANG KHO NGUYÊN LIỆU -->
      <div class="bg-slate-950 border border-slate-800 p-4 rounded-2xl flex flex-wrap items-center justify-between gap-4 shadow-xl">
        <div class="flex items-center space-x-2 flex-1 min-w-[260px]">
          <span class="text-slate-500 text-sm">🔍</span>
          <input
            type="text"
            v-model="searchRaw"
            placeholder="Tìm kiếm clip theo tiêu đề, nguồn đối thủ (@bebatthinhtheu, @tongkhobatluoiminhkhang)..."
            class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none placeholder:text-slate-500"
          />
        </div>

        <div class="flex items-center space-x-2 text-xs text-slate-400">
          <span>Số clip hiển thị/trang:</span>
          <select
            v-model="rawPageSize"
            class="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none cursor-pointer"
          >
            <option :value="24">24 clip / trang</option>
            <option :value="48">48 clip / trang</option>
            <option :value="96">96 clip / trang</option>
            <option :value="200">200 clip / trang</option>
            <option :value="1000">Tất cả (tối đa 1000)</option>
          </select>
        </div>
      </div>

      <!-- TOOLBAR SELECTION CHO NGUYÊN LIỆU THÔ -->
      <div class="bg-slate-900/80 border border-slate-800 p-4 rounded-2xl flex flex-wrap items-center justify-between gap-4 sticky top-4 z-20 backdrop-blur-md shadow-xl">
        <div class="flex items-center flex-wrap gap-2">
          <button
            type="button"
            @click="selectAllRaw"
            class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-lg border border-slate-700 transition-all flex items-center space-x-1.5 cursor-pointer"
            title="Chọn tất cả các clip đang hiển thị trên trang hiện tại"
          >
            <span>✓</span>
            <span>Chọn Trang Này ({{ rawVideos.length }})</span>
          </button>
          <button
            type="button"
            @click="selectAllRawStore"
            class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-emerald-300 text-xs font-semibold rounded-lg border border-emerald-500/40 transition-all flex items-center space-x-1.5 cursor-pointer"
            title="Chọn toàn bộ clip trong kho để gửi sang xưởng sản xuất"
          >
            <span>✨</span>
            <span>Chọn Toàn Kho ({{ rawStats?.total ?? rawTotalCount }})</span>
          </button>
          <button
            type="button"
            @click="deselectAllRaw"
            :disabled="selectedRawIds.length === 0"
            class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 disabled:opacity-50 text-xs font-semibold rounded-lg border border-slate-700 transition-all cursor-pointer"
          >
            ✕ Bỏ Chọn
          </button>
          <span class="text-xs text-slate-400 ml-2 font-mono">
            Đã chọn: <strong class="text-emerald-400 font-bold">{{ selectedRawIds.length }}</strong> / {{ rawStats?.total ?? rawTotalCount }} clip
          </span>
        </div>

        <div class="flex items-center space-x-3">
          <button
            type="button"
            @click="deleteBulkRawSelected"
            :disabled="selectedRawIds.length === 0 || deletingRaw"
            class="px-3.5 py-2 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 hover:text-rose-300 border border-rose-500/30 text-xs font-bold rounded-xl transition-all disabled:opacity-40 disabled:cursor-not-allowed flex items-center space-x-1.5 cursor-pointer"
          >
            <span v-if="deletingRaw" class="animate-spin">⏳</span>
            <span v-else>🗑️</span>
            <span>Xóa {{ selectedRawIds.length > 0 ? selectedRawIds.length : '' }} Clip Đã Chọn</span>
          </button>

          <button
            type="button"
            @click="sendRawToFactory"
            :disabled="selectedRawIds.length === 0"
            class="px-5 py-2 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-emerald-500/20 active:scale-95 transition-all disabled:opacity-40 disabled:cursor-not-allowed flex items-center space-x-2 cursor-pointer"
          >
            <span>🚀</span>
            <span>Chuyển {{ selectedRawIds.length > 0 ? selectedRawIds.length : '' }} Clip Sang Xưởng Để Gen Video →</span>
          </button>
        </div>
      </div>

      <!-- EMPTY STATE KHO NGUYÊN LIỆU -->
      <div v-if="rawVideos.length === 0" class="py-20 text-center text-slate-500 bg-slate-950 border border-dashed border-slate-800 rounded-2xl space-y-3">
        <span class="text-5xl">📂</span>
        <p class="text-base font-bold text-slate-300">Chưa có video footage nào trong kho!</p>
        <p class="text-xs text-slate-500 max-w-md mx-auto">
          Bà con sang <strong>Xưởng Video</strong> để Tải link TikTok không logo hoặc Cào video từ kênh đối thủ (@tongkhobatluoiminhkhang) nhé.
        </p>
        <NuxtLink
          to="/factory"
          class="inline-flex items-center px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-black text-xs rounded-xl transition-all"
        >
          Sang Xưởng Nạp Video Ngay →
        </NuxtLink>
      </div>

      <!-- GRID FOOTAGE NGUYÊN LIỆU -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div
          v-for="clip in rawVideos"
          :key="clip.id"
          :class="[
            'bg-slate-950 border rounded-2xl overflow-hidden flex flex-col justify-between transition-all relative group',
            selectedRawIds.includes(clip.id)
              ? 'border-emerald-500 ring-2 ring-emerald-500/30 shadow-xl shadow-emerald-950/40 bg-slate-950'
              : 'border-slate-800 hover:border-slate-700'
          ]"
        >
          <!-- CHECKBOX & NÚT XÓA -->
          <div class="absolute top-3 left-3 right-3 z-10 flex items-center justify-between pointer-events-none">
            <div class="pointer-events-auto">
              <label class="flex items-center space-x-2 cursor-pointer bg-slate-950/80 backdrop-blur-md px-2.5 py-1 rounded-lg border border-slate-700">
                <input
                  type="checkbox"
                  :checked="selectedRawIds.includes(clip.id)"
                  @change="toggleSelectRaw(clip.id)"
                  class="w-4 h-4 accent-emerald-500 rounded cursor-pointer"
                />
                <span class="text-[11px] font-bold text-slate-200">
                  {{ selectedRawIds.includes(clip.id) ? 'Đã Chọn' : 'Chọn' }}
                </span>
              </label>
            </div>

            <button
              type="button"
              @click.stop="deleteSingleRaw(clip)"
              class="pointer-events-auto p-1.5 bg-slate-950/80 hover:bg-rose-500 text-slate-400 hover:text-white rounded-lg border border-slate-700 hover:border-rose-500 transition-all cursor-pointer"
              title="Xóa clip này khỏi kho"
            >
              🗑️
            </button>
          </div>

          <!-- VIDEO PLAYER PREVIEW -->
          <div class="aspect-video bg-black relative flex items-center justify-center overflow-hidden">
            <video
              :src="formatVideoUrl(clip.file_url || clip.file)"
              controls
              preload="metadata"
              playsinline
              class="w-full h-full object-contain"
            ></video>
            <button
              type="button"
              @click.stop="openFullPreview(clip)"
              class="absolute bottom-2 right-2 px-2.5 py-1 bg-slate-950/80 hover:bg-emerald-500 hover:text-slate-950 text-slate-300 text-[11px] font-bold rounded-lg border border-slate-700 transition-all opacity-0 group-hover:opacity-100 flex items-center space-x-1 cursor-pointer"
            >
              <span>🔍 Phóng To</span>
            </button>
          </div>

          <!-- THÔNG TIN CLIP -->
          <div class="p-4 space-y-3 bg-slate-950">
            <div class="flex items-center justify-between text-xs text-slate-400">
              <span class="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/20 text-[11px]">
                {{ clip.category_display || 'Bể bạt' }}
              </span>
              <span class="font-mono text-[11px] text-slate-300">
                ⏱️ {{ clip.duration ? clip.duration.toFixed(1) + 's' : 'Clip thô' }}
              </span>
            </div>

            <div>
              <h4 class="text-xs font-bold text-white line-clamp-2 leading-relaxed" :title="clip.title">
                {{ clip.title }}
              </h4>
              <p class="text-[10px] text-slate-500 truncate mt-1 font-mono">
                📁 {{ clip.file ? clip.file.split('/').pop() : '' }}
              </p>
            </div>

            <div class="text-[11px] text-slate-400 flex items-center justify-between pt-3 border-t border-slate-800/80 gap-2">
              <button
                type="button"
                @click.stop="openTrimmer(clip)"
                class="px-2.5 py-1 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 border border-amber-500/30 font-bold transition-all flex items-center space-x-1 cursor-pointer"
                title="Cắt lấy đoạn ưng ý, bỏ luôn đoạn thừa"
              >
                <span>✂️</span>
                <span>Cắt Video</span>
              </button>
              <button
                type="button"
                @click.stop="sendSingleRawToFactory(clip.id)"
                class="text-emerald-400 hover:text-emerald-300 font-bold transition-colors flex items-center space-x-1 cursor-pointer"
              >
                <span>Xưởng Gen →</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- THANH PHÂN TRANG TAB 2 (KHO NGUYÊN LIỆU THÔ) -->
      <div v-if="rawTotalPages > 1" class="flex flex-col sm:flex-row items-center justify-between gap-4 bg-slate-950 border border-slate-800 p-4 rounded-2xl shadow-xl">
        <div class="text-xs text-slate-400">
          Hiển thị <strong class="text-white">{{ rawVideos.length > 0 ? (rawPage - 1) * rawPageSize + 1 : 0 }}</strong> - <strong class="text-white">{{ Math.min(rawPage * rawPageSize, rawTotalCount) }}</strong> trên tổng số <strong class="text-emerald-400 font-bold">{{ rawTotalCount }}</strong> clip nguyên liệu
        </div>

        <div class="flex items-center space-x-1.5 flex-wrap">
          <button
            type="button"
            @click="rawPage > 1 && (rawPage--)"
            :disabled="rawPage === 1"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-300 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-all"
          >
            ← Trước
          </button>

          <template v-for="(p, idx) in getVisiblePages(rawPage, rawTotalPages)" :key="idx">
            <span v-if="p === '...'" class="px-2 text-slate-500 text-xs font-mono">...</span>
            <button
              v-else
              type="button"
              @click="rawPage = p"
              class="w-8 h-8 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center justify-center border"
              :class="rawPage === p ? 'bg-emerald-500 text-slate-950 border-emerald-400 shadow-md shadow-emerald-500/20 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white hover:border-slate-700'"
            >
              {{ p }}
            </button>
          </template>

          <button
            type="button"
            @click="rawPage < rawTotalPages && (rawPage++)"
            :disabled="rawPage === rawTotalPages"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-300 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-all"
          >
            Sau →
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL PHÓNG TO XEM PREVIEW TO RÕ NÉT (DÙNG CHUNG) -->
    <div
      v-if="modalPreviewClip"
      class="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="modalPreviewClip = null"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-2xl w-full p-6 space-y-4 shadow-2xl relative">
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div>
            <h3 class="font-black text-white text-base line-clamp-1">
              👁️ Xem Video: {{ modalPreviewClip.title }}
            </h3>
            <p class="text-xs text-slate-400 mt-0.5">
              Thời lượng: <strong>{{ modalPreviewClip.duration ? modalPreviewClip.duration.toFixed(1) + 's' : 'Chưa rõ' }}</strong>
            </p>
          </div>
          <button
            @click="modalPreviewClip = null"
            class="text-slate-400 hover:text-white p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer"
          >
            ✕
          </button>
        </div>

        <div class="aspect-video bg-black rounded-2xl overflow-hidden flex items-center justify-center">
          <video
            :src="formatVideoUrl(modalPreviewClip.file_url || modalPreviewClip.file)"
            controls
            preload="metadata"
            playsinline
            class="w-full h-full object-contain"
          ></video>
        </div>

        <div class="flex items-center justify-between pt-2">
          <button
            v-if="modalPreviewClip.file"
            type="button"
            @click="openTrimmer(modalPreviewClip, (modalPreviewClip.slices_count !== undefined || modalPreviewClip.voice_used) ? 'rendered' : 'raw')"
            class="px-4 py-2 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 text-xs font-bold rounded-xl flex items-center space-x-1.5 cursor-pointer transition-all"
          >
            <span>✂️</span>
            <span>Cắt Video Này (Bỏ Đoạn Thừa)</span>
          </button>
          <button
            type="button"
            @click="modalPreviewClip = null"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-xl cursor-pointer ml-auto"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL CẮT VIDEO TRỰC TIẾP (VIDEO TRIMMER STUDIO) -->
    <div
      v-if="trimmerClip"
      class="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="closeTrimmer"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-2xl w-full p-6 space-y-4 shadow-2xl flex flex-col max-h-[92vh]">
        <!-- HEADER -->
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div>
            <div class="flex items-center space-x-2 text-amber-400 font-bold text-sm">
              <span class="text-lg">✂️</span>
              <span class="tracking-wide uppercase">
                {{ trimmerType === 'rendered' ? 'Studio Cắt Video Cook (Thành Phẩm AI)' : 'Studio Cắt Video Footage (Nguyên Liệu Thô)' }} — Cắt Là Bỏ Luôn Đoạn Thừa
              </span>
            </div>
            <p class="text-xs text-slate-300 mt-0.5 line-clamp-1">
              {{ trimmerClip.title }}
            </p>
          </div>
          <button
            type="button"
            @click="closeTrimmer"
            class="text-slate-400 hover:text-white p-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- VIDEO PLAYER CÓ REF ĐỂ LẤY CURRENT TIME -->
        <div class="aspect-video bg-black rounded-2xl overflow-hidden relative flex items-center justify-center">
          <video
            ref="trimmerVideoRef"
            :src="formatVideoUrl(trimmerClip.file_url || trimmerClip.file)"
            controls
            preload="metadata"
            playsinline
            class="w-full h-full object-contain"
            @timeupdate="onTrimmerTimeUpdate"
            @loadedmetadata="onTrimmerLoadedMetadata"
          ></video>
          <div class="absolute top-2 left-2 bg-black/70 backdrop-blur px-2.5 py-1 rounded-lg text-[11px] font-mono text-emerald-400 border border-slate-800">
            ⏱️ Đang chạy: {{ formatSeconds(trimmerCurrentTime) }} / {{ formatSeconds(trimmerClipDuration) }}
          </div>
        </div>

        <!-- CÔNG CỤ CHỌN MỐC THỜI GIAN CẮT -->
        <div class="bg-slate-950 border border-slate-800 p-4 rounded-2xl space-y-3">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <!-- MỐC BẮT ĐẦU -->
            <div class="space-y-1.5">
              <div class="flex items-center justify-between text-xs">
                <span class="font-bold text-slate-300 flex items-center">
                  <span class="text-emerald-400 mr-1">▶️</span> Giây Bắt Đầu:
                </span>
                <span class="font-mono font-bold text-emerald-400">{{ formatSeconds(trimStart) }}</span>
              </div>
              <div class="flex items-center space-x-1.5">
                <button
                  type="button"
                  @click="adjustTrimStart(-1)"
                  class="px-2 py-1 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg text-xs font-bold text-slate-300 cursor-pointer"
                >-1s</button>
                <input
                  type="number"
                  v-model.number="trimStart"
                  min="0"
                  :max="Math.max(0, trimEnd - 0.5)"
                  step="0.1"
                  class="w-full bg-slate-900 border border-slate-800 rounded-lg p-1.5 text-center text-xs text-white font-mono"
                />
                <button
                  type="button"
                  @click="adjustTrimStart(1)"
                  class="px-2 py-1 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg text-xs font-bold text-slate-300 cursor-pointer"
                >+1s</button>
              </div>
              <button
                type="button"
                @click="setTrimStartCurrent"
                class="w-full py-1 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded-lg text-[11px] font-semibold transition-all cursor-pointer"
              >
                📍 Lấy Mốc Đang Xem Làm Bắt Đầu
              </button>
            </div>

            <!-- MỐC KẾT THÚC -->
            <div class="space-y-1.5">
              <div class="flex items-center justify-between text-xs">
                <span class="font-bold text-slate-300 flex items-center">
                  <span class="text-amber-400 mr-1">⏹️</span> Giây Kết Thúc:
                </span>
                <span class="font-mono font-bold text-amber-400">{{ formatSeconds(trimEnd) }}</span>
              </div>
              <div class="flex items-center space-x-1.5">
                <button
                  type="button"
                  @click="adjustTrimEnd(-1)"
                  class="px-2 py-1 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg text-xs font-bold text-slate-300 cursor-pointer"
                >-1s</button>
                <input
                  type="number"
                  v-model.number="trimEnd"
                  :min="trimStart + 0.5"
                  :max="trimmerClipDuration"
                  step="0.1"
                  class="w-full bg-slate-900 border border-slate-800 rounded-lg p-1.5 text-center text-xs text-white font-mono"
                />
                <button
                  type="button"
                  @click="adjustTrimEnd(1)"
                  class="px-2 py-1 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg text-xs font-bold text-slate-300 cursor-pointer"
                >+1s</button>
              </div>
              <button
                type="button"
                @click="setTrimEndCurrent"
                class="w-full py-1 bg-amber-500/10 hover:bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded-lg text-[11px] font-semibold transition-all cursor-pointer"
              >
                📍 Lấy Mốc Đang Xem Làm Kết Thúc
              </button>
            </div>
          </div>

          <!-- THÔNG SỐ TỔNG KẾT SAU CẮT -->
          <div class="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800/80 flex flex-wrap items-center justify-between text-[11px] gap-2">
            <span class="text-slate-300">
              Đoạn Giữ Lại: <strong class="text-emerald-400 font-mono">{{ (trimEnd - trimStart).toFixed(1) }}s</strong>
            </span>
            <span class="text-slate-400">
              Bỏ: <span class="text-rose-400 font-mono">{{ trimStart.toFixed(1) }}s đầu</span> & <span class="text-rose-400 font-mono">{{ (trimmerClipDuration - trimEnd).toFixed(1) }}s đuôi</span>
            </span>
            <button
              type="button"
              @click="previewTrimRange"
              class="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-white rounded-lg text-xs font-bold flex items-center space-x-1 cursor-pointer transition-all"
            >
              <span>▶️ Xem Thử Đoạn Cắt</span>
            </button>
          </div>
        </div>

        <!-- CÁC NÚT HÀNH ĐỘNG -->
        <div class="flex flex-col sm:flex-row items-center gap-2.5 pt-2">
          <button
            type="button"
            @click="executeTrim(true)"
            :disabled="trimLoading"
            class="flex-1 w-full py-3.5 bg-gradient-to-r from-rose-600 via-amber-600 to-rose-600 hover:from-rose-500 hover:to-amber-500 text-white font-black rounded-xl text-xs shadow-lg shadow-rose-950 transition-all flex items-center justify-center space-x-1.5 cursor-pointer"
          >
            <span v-if="trimLoading" class="animate-spin text-base">⏳</span>
            <span v-else class="text-base">🔥</span>
            <span class="uppercase tracking-wide">
              {{ trimmerType === 'rendered' ? 'CẮT & BỎ ĐOẠN THỪA (GHI ĐÈ VIDEO COOK)' : 'CẮT & BỎ LUÔN ĐOẠN THỪA (GHI ĐÈ CLIP GỐC)' }}
            </span>
          </button>

          <button
            type="button"
            @click="executeTrim(false)"
            :disabled="trimLoading"
            class="sm:w-auto w-full py-3.5 px-4 bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold rounded-xl text-xs border border-slate-700 transition-all flex items-center justify-center space-x-1.5 cursor-pointer"
          >
            <span>💾</span>
            <span>{{ trimmerType === 'rendered' ? 'Cắt Thành Video Cook Mới' : 'Cắt Thành Clip Mới' }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { DEFAULT_HASHTAGS } from '~/constants'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase

// Tab state: 'rendered' (Video đã cook) hoặc 'crawl' (Video crawl thô)
const activeTab = ref('rendered')

// 1. Thống kê tổng quan chính xác 100% từ Backend
const { data: rawStats, refresh: refreshRawStats } = await useFetch(`${apiBase}/api/v1/videos/raw/stats/`, {
  default: () => ({ total: 0 })
})
const { data: renderedStats, refresh: refreshRenderedStats } = await useFetch(`${apiBase}/api/v1/videos/rendered/stats/`, {
  default: () => ({ total: 0, published: 0, unpublished: 0 })
})

// 2. Tab 1 State & Phân trang: Video thành phẩm (Rendered Videos)
const renderedPage = ref(1)
const renderedPageSize = ref(12)
const searchRendered = ref('')
const filterPublished = ref('all') // 'all', 'unpublished', 'published'

const { data: renderedData, refresh: refreshRendered } = await useFetch(() => `${apiBase}/api/v1/videos/rendered/`, {
  query: computed(() => ({
    page: renderedPage.value,
    page_size: renderedPageSize.value,
    search: searchRendered.value.trim() || undefined,
    is_published: filterPublished.value === 'published' ? 'true' : filterPublished.value === 'unpublished' ? 'false' : undefined
  })),
  watch: [renderedPage, renderedPageSize, filterPublished],
  default: () => ({ count: 0, results: [] })
})
const renderedVideos = computed(() => renderedData.value?.results || [])
const renderedTotalCount = computed(() => renderedData.value?.count ?? (renderedStats.value?.total || 0))
const renderedTotalPages = computed(() => Math.max(1, Math.ceil(renderedTotalCount.value / renderedPageSize.value)))

watch(searchRendered, () => {
  renderedPage.value = 1
})
watch(filterPublished, () => {
  renderedPage.value = 1
})

const filteredRendered = computed(() => renderedVideos.value)

// 3. Tab 2 State & Phân trang: Video footage thô (Raw Videos)
const rawPage = ref(1)
const rawPageSize = ref(24)
const searchRaw = ref('')

const { data: rawData, refresh: refreshRaw } = await useFetch(() => `${apiBase}/api/v1/videos/raw/`, {
  query: computed(() => ({
    page: rawPage.value,
    page_size: rawPageSize.value,
    search: searchRaw.value.trim() || undefined
  })),
  watch: [rawPage, rawPageSize],
  default: () => ({ count: 0, results: [] })
})
const rawVideos = computed(() => rawData.value?.results || [])
const rawTotalCount = computed(() => rawData.value?.count ?? (rawStats.value?.total || 0))
const rawTotalPages = computed(() => Math.max(1, Math.ceil(rawTotalCount.value / rawPageSize.value)))

watch(searchRaw, () => {
  rawPage.value = 1
})

// Thuật toán hiển thị các số trang thông minh kèm dấu '...'
const getVisiblePages = (currentPage, totalPages) => {
  if (totalPages <= 7) {
    return Array.from({ length: totalPages }, (_, i) => i + 1)
  }
  const pages = new Set([1, totalPages])
  for (let i = Math.max(1, currentPage - 2); i <= Math.min(totalPages, currentPage + 2); i++) {
    pages.add(i)
  }
  const sorted = Array.from(pages).sort((a, b) => a - b)
  const result = []
  for (let i = 0; i < sorted.length; i++) {
    if (i > 0 && sorted[i] - sorted[i - 1] > 1) {
      result.push('...')
    }
    result.push(sorted[i])
  }
  return result
}

// Tab 2 selection state
const selectedRawIds = ref([])
const deletingRaw = ref(false)
const modalPreviewClip = ref(null)

// Format video URL (Fix cứng dùng apiBase động tránh lệch cổng 8008)
const formatVideoUrl = (raw) => {
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) return raw
  const clean = raw.startsWith('/') ? raw : `/${raw}`
  return `${apiBase}${clean}`
}

// Format date
const formatDate = (isoStr) => {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  return d.toLocaleDateString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' })
}

// Caption default nếu bản ghi cũ chưa có
const getDefaultCaption = (title) => {
  const t = (title || 'BỂ BẠT TRỌNG TRUNG 5 ZEM').replace(/^\[.*?\]\s*/, '')
  return `🐟 ${t.toUpperCase()}\n✅ Bể bạt PVC 5 zem (0.5mm) siêu bền 3-5 năm - Tặng kèm van xả đáy tiện lợi\n📞 Đặt hàng (Sdt). 0353106446 và 0977348396\n🛒 Nhấp giỏ hàng góc dưới video để đặt mua trực tiếp tận xưởng!\n${DEFAULT_HASHTAGS}`
}

// 1-Click Copy Caption
const copyTextToClipboard = (text) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  alert('✅ Đã sao chép toàn bộ Caption & Hashtags chuẩn SEO! Bà con mở TikTok / Reels dán vào là đăng bài được ngay.')
}

// Toggle trạng thái Đã đăng / Chưa đăng
const togglePublish = async (item) => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/rendered/${item.id}/toggle-publish/`, { method: 'POST' })
    item.is_published = res.is_published
    await refreshRendered()
    await refreshRenderedStats()
  } catch (err) {
    alert('Lỗi: ' + (err.data?.error || err.message))
  }
}

// Xóa video rendered
const deleteRenderedVideo = async (item) => {
  if (!confirm(`Bà con có chắc muốn xóa video thành phẩm "${item.title}" khỏi kho không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/rendered/${item.id}/`, { method: 'DELETE' })
    await refreshRendered()
    await refreshRenderedStats()
    alert('✅ Đã xóa video thành phẩm khỏi kho!')
  } catch (err) {
    alert('Lỗi: ' + (err.data?.error || err.message))
  }
}

// Preview modal
const openFullPreview = (item) => {
  modalPreviewClip.value = item
}

// Selection Tab 2 (Raw)
const toggleSelectRaw = (id) => {
  const idx = selectedRawIds.value.indexOf(id)
  if (idx > -1) {
    selectedRawIds.value.splice(idx, 1)
  } else {
    selectedRawIds.value.push(id)
  }
}
const selectAllRaw = () => {
  const pageIds = rawVideos.value.map(v => v.id)
  const newSet = new Set([...selectedRawIds.value, ...pageIds])
  selectedRawIds.value = Array.from(newSet)
}
const selectAllRawStore = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/?page_size=1000`)
    const allIds = (res?.results || []).map(v => v.id)
    selectedRawIds.value = allIds
  } catch (err) {
    selectedRawIds.value = rawVideos.value.map(v => v.id)
  }
}
const deselectAllRaw = () => {
  selectedRawIds.value = []
}

// Xóa 1 clip thô
const deleteSingleRaw = async (clip) => {
  if (!confirm(`Bà con có chắc muốn xóa clip "${clip.title}" khỏi kho không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/raw/${clip.id}/`, { method: 'DELETE' })
    selectedRawIds.value = selectedRawIds.value.filter(id => id !== clip.id)
    await refreshRaw()
    await refreshRawStats()
    alert('✅ Đã xóa clip thành công!')
  } catch (err) {
    alert('Lỗi xóa clip: ' + (err.data?.error || err.message))
  }
}

// Xóa hàng loạt clip thô
const deleteBulkRawSelected = async () => {
  if (selectedRawIds.value.length === 0) return
  if (!confirm(`Bà con có chắc muốn xóa ${selectedRawIds.value.length} clip đã chọn khỏi kho không?`)) return
  deletingRaw.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/bulk-delete/`, {
      method: 'POST',
      body: { ids: selectedRawIds.value }
    })
    alert(res.message || '✅ Đã xóa các clip đã chọn!')
    selectedRawIds.value = []
    await refreshRaw()
    await refreshRawStats()
  } catch (err) {
    alert('Lỗi xóa clip hàng loạt: ' + (err.data?.error || err.message))
  } finally {
    deletingRaw.value = false
  }
}

// Chuyển raw sang Xưởng
const sendRawToFactory = () => {
  if (selectedRawIds.value.length === 0) return
  if (typeof window !== 'undefined') {
    sessionStorage.setItem('selected_footage_ids', JSON.stringify(selectedRawIds.value))
  }
  navigateTo('/factory?from=footage')
}

const sendSingleRawToFactory = (id) => {
  if (typeof window !== 'undefined') {
    sessionStorage.setItem('selected_footage_ids', JSON.stringify([id]))
  }
  navigateTo('/factory?from=footage')
}

// =============================
// VIDEO TRIMMER STUDIO LOGIC
// =============================
const trimmerClip = ref(null)
const trimmerType = ref('raw') // 'raw' hoặc 'rendered'
const trimmerVideoRef = ref(null)
const trimStart = ref(0)
const trimEnd = ref(10)
const trimmerCurrentTime = ref(0)
const trimmerClipDuration = ref(0)
const trimLoading = ref(false)

const openTrimmer = (clip, type = 'raw') => {
  trimmerType.value = type
  trimmerClip.value = clip
  trimmerClipDuration.value = clip.duration || 30
  trimStart.value = 0
  trimEnd.value = Number(clip.duration ? clip.duration.toFixed(1) : 15)
  trimmerCurrentTime.value = 0
  if (modalPreviewClip.value) {
    modalPreviewClip.value = null
  }
}

const closeTrimmer = () => {
  trimmerClip.value = null
}

const onTrimmerTimeUpdate = (e) => {
  trimmerCurrentTime.value = e.target.currentTime
}

const onTrimmerLoadedMetadata = (e) => {
  if (e.target.duration && (!trimmerClip.value?.duration || trimmerClip.value.duration <= 0)) {
    trimmerClipDuration.value = e.target.duration
    trimEnd.value = Number(e.target.duration.toFixed(1))
  }
}

const setTrimStartCurrent = () => {
  if (trimmerVideoRef.value) {
    const cur = Number(trimmerVideoRef.value.currentTime.toFixed(1))
    if (cur < trimEnd.value) {
      trimStart.value = cur
    }
  }
}

const setTrimEndCurrent = () => {
  if (trimmerVideoRef.value) {
    const cur = Number(trimmerVideoRef.value.currentTime.toFixed(1))
    if (cur > trimStart.value) {
      trimEnd.value = cur
    }
  }
}

const adjustTrimStart = (delta) => {
  const n = Number((trimStart.value + delta).toFixed(1))
  if (n >= 0 && n < trimEnd.value) {
    trimStart.value = n
  }
}

const adjustTrimEnd = (delta) => {
  const n = Number((trimEnd.value + delta).toFixed(1))
  if (n > trimStart.value && n <= (trimmerClipDuration.value || 999)) {
    trimEnd.value = n
  }
}

const previewTrimRange = () => {
  if (trimmerVideoRef.value) {
    trimmerVideoRef.value.currentTime = trimStart.value
    trimmerVideoRef.value.play()
    const checkStop = () => {
      if (trimmerVideoRef.value && trimmerVideoRef.value.currentTime >= trimEnd.value) {
        trimmerVideoRef.value.pause()
        trimmerVideoRef.value.removeEventListener('timeupdate', checkStop)
      }
    }
    trimmerVideoRef.value.addEventListener('timeupdate', checkStop)
  }
}

const formatSeconds = (sec) => {
  if (!sec && sec !== 0) return '0.0s'
  const s = Math.max(0, Number(sec))
  const mins = Math.floor(s / 60)
  const rem = (s % 60).toFixed(1)
  return `${mins > 0 ? mins + ':' : ''}${rem < 10 && mins > 0 ? '0' : ''}${rem}s`
}

const executeTrim = async (replaceOriginal = true) => {
  if (trimEnd.value <= trimStart.value) {
    alert('Thời gian kết thúc phải lớn hơn thời gian bắt đầu!')
    return
  }
  const isRendered = trimmerType.value === 'rendered'
  const targetLabel = isRendered ? 'Video cook (thành phẩm AI)' : 'Clip thô'
  const confirmMsg = replaceOriginal
    ? `⚠️ Bạn có chắc chắn muốn CẮT VÀ BỎ LUÔN các đoạn thừa không?\n${targetLabel} sẽ được ghi đè từ ${trimStart.value}s đến ${trimEnd.value}s, xóa vĩnh viễn các đoạn thừa để giải phóng dung lượng!`
    : `Tạo ${isRendered ? 'video cook mới' : 'clip mới'} từ ${trimStart.value}s đến ${trimEnd.value}s?`
  
  if (!confirm(confirmMsg)) return

  trimLoading.value = true
  try {
    const apiPath = isRendered
      ? `${apiBase}/api/v1/videos/rendered/${trimmerClip.value.id}/trim/`
      : `${apiBase}/api/v1/videos/raw/${trimmerClip.value.id}/trim/`

    const res = await $fetch(apiPath, {
      method: 'POST',
      body: {
        start_time: trimStart.value,
        end_time: trimEnd.value,
        replace_original: replaceOriginal
      }
    })
    alert(res.message || 'Cắt video thành công!')
    closeTrimmer()
    if (isRendered) {
      await refreshRendered()
      await refreshRenderedStats()
    } else {
      await refreshRaw()
      await refreshRawStats()
    }
  } catch (err) {
    alert('Lỗi khi cắt video: ' + (err.data?.error || err.message))
  } finally {
    trimLoading.value = false
  }
}
</script>
