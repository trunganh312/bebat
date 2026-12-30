<template>
  <div class="max-w-6xl mx-auto space-y-6 pb-20">
    <!-- HEADER TỔNG -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-950 p-6 rounded-2xl border border-slate-800 shadow-xl">
      <div>
        <div class="flex items-center space-x-2.5">
          <span class="text-3xl">📦</span>
          <h2 class="text-2xl font-black text-white tracking-tight">
            Kho Video Đã Cook — {{ activeProfile?.name || 'Shop' }}
          </h2>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-black bg-amber-500 text-slate-950">
            {{ renderedStats?.total ?? renderedTotalCount }} video
          </span>
        </div>
        <p class="text-slate-400 text-xs md:text-sm mt-1.5 leading-relaxed">
          Quản lý tập trung <strong>Danh sách video hoàn chỉnh đã cook từ AI</strong>, đóng gói sẵn 4 bộ Caption SEO để đăng TikTok Shop, Shopee Video, FB Reels & YouTube Shorts!
        </p>
      </div>
      <div class="flex items-center space-x-3 shrink-0">
        <button
          type="button"
          @click="refreshAllData"
          :disabled="isRefreshing"
          class="px-3.5 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700 font-bold text-xs rounded-xl shadow-lg transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
          title="Tải lại toàn bộ video mới nhất từ kho"
        >
          <span :class="{ 'inline-block animate-spin': isRefreshing }">🔄</span>
          <span>{{ isRefreshing ? 'Đang tải...' : 'Làm Mới' }}</span>
        </button>
        <NuxtLink
          to="/factory"
          class="px-4 py-2.5 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-2 cursor-pointer"
        >
          <span>🎬</span>
          <span>Vào Xưởng Làm Video</span>
        </NuxtLink>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- DANH SÁCH KHO VIDEO ĐÃ COOK TỪ AI (ĐÓNG GÓI ĐẦY ĐỦ CAPTION)           -->
    <!-- ===================================================================== -->
    <div class="space-y-6">
      <!-- THANH TÌM KIẾM & BỘ LỌC ĐÃ ĐĂNG -->
      <!-- DÒNG SẢN PHẨM: lọc video thành phẩm theo chất liệu (Bạt PVC / Bạt HDPE...) -->
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-[11px] font-black uppercase tracking-wider text-slate-500 mr-1">Dòng sản phẩm:</span>
        <button
          type="button"
          @click="selectLine('')"
          class="px-3 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer"
          :class="!selectedLineId ? 'bg-teal-500 text-slate-950 border-teal-400 font-black' : 'bg-slate-900 text-slate-300 border-slate-800 hover:border-slate-700'"
        >
          📦 Tất cả
        </button>
        <button
          v-for="line in productLines"
          :key="line.id"
          type="button"
          @click="selectLine(line.id)"
          class="px-3 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer flex items-center space-x-1.5"
          :class="selectedLineId === line.id ? 'bg-teal-500 text-slate-950 border-teal-400 font-black' : 'bg-slate-900 text-slate-300 border-slate-800 hover:border-slate-700'"
        >
          <span>🧵 {{ line.name }}</span>
          <span class="opacity-70 font-mono">{{ line.product_count }} SP</span>
        </button>
        <button
          type="button"
          @click="createProductLine"
          class="px-3 py-1.5 rounded-lg text-xs font-bold border border-dashed border-slate-700 text-slate-400 hover:text-white hover:border-teal-500 transition-all cursor-pointer"
        >
          + Thêm dòng mới
        </button>
      </div>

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
          <!-- BỘ NÚT CHỌN VIDEO ĐỂ LỒNG TIẾNG HÀNG LOẠT -->
          <button
            type="button"
            @click="selectAllRendered"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-300 border border-slate-700 hover:text-white cursor-pointer transition-all"
            title="Chọn toàn bộ video trên trang hiện tại"
          >
            ✓ Chọn Trang Này
          </button>
          <button
            type="button"
            @click="selectAllRenderedStore"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-teal-300 border border-slate-700 hover:text-white cursor-pointer transition-all"
            title="Chọn toàn bộ video trong kho thành phẩm"
          >
            ✓ Chọn Toàn Bộ Kho
          </button>
          <button
            v-if="selectedRenderedIds.length > 0"
            type="button"
            @click="deleteBulkRenderedSelected"
            :disabled="isDeletingBulkRendered"
            class="px-3 py-1.5 rounded-lg text-xs font-bold bg-rose-600 hover:bg-rose-500 text-white border border-rose-500 shadow-md shadow-rose-600/30 cursor-pointer transition-all flex items-center space-x-1"
            title="Xóa vĩnh viễn các video thành phẩm đã chọn"
          >
            <span>🗑️</span>
            <span>Xóa Đã Chọn ({{ selectedRenderedIds.length }})</span>
          </button>

          <button
            v-if="selectedRenderedIds.length > 0"
            type="button"
            @click="deselectAllRendered"
            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 text-slate-400 border border-slate-700 hover:text-white cursor-pointer transition-all"
          >
            ✕ Bỏ Chọn ({{ selectedRenderedIds.length }})
          </button>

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

      <!-- THANH THAO TÁC HÀNG LOẠT TRÊN VIDEO THÀNH PHẨM (KHI CÓ TÍCH CHỌN) -->
      <div v-if="selectedRenderedIds.length > 0" class="bg-gradient-to-r from-teal-500/15 via-emerald-500/10 to-rose-500/15 border border-teal-500/40 p-4 rounded-2xl flex flex-wrap items-center justify-between gap-3 shadow-xl">
        <div class="flex items-center space-x-3">
          <span class="text-2xl">⚡</span>
          <div>
            <div class="text-xs font-black text-white flex items-center space-x-2">
              <span>Đã chọn: <strong class="text-teal-400 font-mono text-sm">{{ selectedRenderedIds.length }}</strong> / {{ renderedStats?.total ?? renderedTotalCount }} video thành phẩm</span>
            </div>
            <p class="text-[11px] text-slate-400 mt-0.5">
              Thao tác hàng loạt: Lồng tiếng AI 2 chế độ hoặc Xóa bỏ video khỏi kho.
            </p>
          </div>
        </div>

        <div class="flex items-center space-x-2 flex-wrap">
          <button
            type="button"
            @click="openBulkRevoiceModal"
            class="px-4 py-2.5 bg-gradient-to-r from-teal-500 to-emerald-400 hover:from-teal-400 hover:to-emerald-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-teal-500/20 transition-all flex items-center space-x-1.5 cursor-pointer"
          >
            <span>🎙️</span>
            <span>GEN LẠI TIẾNG HÀNG LOẠT</span>
          </button>

          <button
            type="button"
            @click="deleteBulkRenderedSelected"
            :disabled="isDeletingBulkRendered"
            class="px-4 py-2.5 bg-rose-600 hover:bg-rose-500 text-white font-black text-xs rounded-xl shadow-lg shadow-rose-600/30 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
            title="Xóa vĩnh viễn các video đã chọn khỏi hệ thống"
          >
            <span>🗑️</span>
            <span>{{ isDeletingBulkRendered ? 'ĐANG XÓA...' : `XÓA HÀNG LOẠT (${selectedRenderedIds.length} VIDEO)` }}</span>
          </button>

          <button
            type="button"
            @click="deselectAllRendered"
            class="px-3 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-300 text-xs font-semibold rounded-xl border border-slate-700 transition-all cursor-pointer"
          >
            ✕ Bỏ chọn
          </button>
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

              <div class="flex items-start space-x-2.5">
                <input
                  type="checkbox"
                  :checked="selectedRenderedIds.includes(item.id)"
                  @click.stop="toggleSelectRendered(item.id)"
                  class="w-4 h-4 mt-0.5 accent-teal-400 rounded cursor-pointer shrink-0"
                  title="Tích chọn video này để thao tác hàng loạt"
                />
                <h3 class="font-black text-white text-sm leading-snug line-clamp-2 flex-1" :title="item.title">
                  {{ item.title }}
                </h3>
              </div>
            </div>

            <!-- HỘP CAPTION FULL ĐÓNG GÓI SẴN SÀNG -->
            <div class="bg-slate-900/90 border border-slate-800 rounded-2xl p-3.5 space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-bold text-amber-400 flex items-center space-x-1">
                  <span>📝</span>
                  <span>Caption Đăng Bài Chuẩn SEO — {{ activeProfile?.name || 'Shop' }}:</span>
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

            <!-- NÚT CẮT, NÚT TẢI, NÚT LỒNG TIẾNG & NÚT XÓA -->
            <div class="flex items-center justify-between pt-1 border-t border-slate-800/80 flex-wrap gap-2">
              <div class="flex items-center space-x-2 flex-wrap gap-y-2">
                <!-- NÚT GEN LẠI TIẾNG 2 MODE -->
                <button
                  type="button"
                  @click="openRevoiceModal(item)"
                  class="px-3 py-2 bg-gradient-to-r from-teal-500/20 to-emerald-500/20 hover:from-teal-500/30 hover:to-emerald-500/30 text-teal-300 border border-teal-500/40 text-xs font-bold rounded-xl flex items-center space-x-1.5 cursor-pointer transition-all"
                  title="Lồng tiếng lại video này (Mode 1: AI tự sinh hoặc Mode 2: Đưa kịch bản sẵn)"
                >
                  <span>🎙️</span>
                  <span>Gen Lại Tiếng</span>
                </button>

                <button
                  type="button"
                  @click="openTrimmer(item, 'rendered')"
                  class="px-3 py-2 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 text-xs font-bold rounded-xl flex items-center space-x-1.5 cursor-pointer transition-all"
                  title="Cắt lấy đoạn ưng ý, bỏ đoạn thừa của video cook này"
                >
                  <span>✂️</span>
                  <span>Cắt Video</span>
                </button>

                <NuxtLink
                  :to="`/channels?video_id=${item.id}`"
                  class="px-3 py-2 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-slate-950 font-black text-xs rounded-xl shadow-md transition-all flex items-center space-x-1 cursor-pointer"
                  title="Đăng video này lên TikTok Shop, Shopee, FB Reels, YT Shorts"
                >
                  <span>📡</span>
                  <span>Đăng Kênh</span>
                </NuxtLink>

                <a
                  :href="formatVideoUrl(item.file_url || item.file)"
                  download
                  target="_blank"
                  class="px-3 py-2 bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-black text-xs rounded-xl shadow-md transition-all flex items-center space-x-1 cursor-pointer"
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

    <!-- ===================================================================== -->
    <!-- MODAL CẮT VIDEO TRỰC TIẾP (VIDEO TRIMMER STUDIO)                     -->
    <!-- ===================================================================== -->
    <div
      v-if="trimmerClip"
      class="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-3 sm:p-4"
      @click.self="closeTrimmer"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-3xl w-full shadow-2xl flex flex-col max-h-[92vh] overflow-hidden">
        <!-- HEADER CỐ ĐỊNH TRÊN CÙNG -->
        <div class="shrink-0 px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/80">
          <div>
            <div class="flex items-center space-x-2 text-teal-300 font-bold text-sm">
              <span class="text-lg">✂️</span>
              <span class="tracking-wide uppercase">
                {{ trimmerType === 'rendered' ? 'Studio Cắt Video Cook (Thành Phẩm AI)' : 'Studio Cắt & Lọc Bỏ Đoạn Chữ' }}
              </span>
            </div>
            <p class="text-xs text-slate-400 mt-0.5 line-clamp-1 max-w-lg">
              {{ trimmerClip.title }}
            </p>
          </div>
          <button
            type="button"
            @click="closeTrimmer"
            class="text-slate-400 hover:text-white p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer transition-all"
          >
            ✕
          </button>
        </div>

        <!-- THÂN MODAL CUỘN MƯỢT MÀ BÊN TRONG (OVERFLOW-Y-AUTO) -->
        <div class="flex-1 overflow-y-auto p-5 sm:p-6 space-y-4">
          <!-- VIDEO PLAYER CỐ ĐỊNH (SHRINK-0) ĐẢM BẢO KHÔNG BAO GIỜ BỊ CO RÚM -->
          <div class="w-full max-w-lg mx-auto aspect-video max-h-56 sm:max-h-64 bg-black rounded-2xl overflow-hidden relative flex items-center justify-center border border-slate-800 shadow-xl shrink-0">
            <video
              ref="trimmerVideoRef"
              :src="formatVideoUrl(trimmerClip.file_url || trimmerClip.file)"
              controls
              preload="auto"
              playsinline
              class="w-full h-full object-contain"
              @timeupdate="onTrimmerTimeUpdate"
              @loadedmetadata="onTrimmerLoadedMetadata"
            ></video>
            <div class="absolute top-2 left-2 bg-black/75 backdrop-blur px-2.5 py-1 rounded-lg text-[11px] font-mono text-emerald-400 border border-slate-800 shadow z-10">
              ⏱️ Đang xem: {{ formatSeconds(trimmerCurrentTime) }} / {{ formatSeconds(trimmerClipDuration) }}
            </div>

            <!-- CHỈ BÁO ĐANG PHÁT THỬ TRỰC QUAN TRÊN MÀN HÌNH VIDEO -->
            <div
              v-if="activePlayingSegmentId"
              class="absolute bottom-3 left-1/2 -translate-x-1/2 bg-teal-400 text-slate-950 font-black px-4 py-1 rounded-full text-xs shadow-2xl animate-pulse flex items-center space-x-1.5 z-20 pointer-events-none"
            >
              <span>🔊</span>
              <span>ĐANG PHÁT THỬ ĐOẠN #{{ activePlayingSegmentId }} ({{ trimStart }}s ➔ {{ trimEnd }}s)</span>
            </div>
            <div
              v-else-if="isPreviewingRange"
              class="absolute bottom-3 left-1/2 -translate-x-1/2 bg-amber-400 text-slate-950 font-black px-4 py-1 rounded-full text-xs shadow-2xl animate-pulse flex items-center space-x-1.5 z-20 pointer-events-none"
            >
              <span>🔊</span>
              <span>ĐANG PHÁT THỬ MỐC: {{ trimStart }}s ➔ {{ trimEnd }}s</span>
            </div>
          </div>

          <!-- BỘ CHUYỂN ĐỔI 2 CHẾ ĐỘ CẮT (TABS) -->
          <div class="bg-slate-950 border border-slate-800 p-1.5 rounded-2xl flex gap-2">
            <button
              type="button"
              @click="trimMode = 'ai'"
              class="flex-1 py-2 px-3 rounded-xl text-xs font-black transition-all flex items-center justify-center space-x-1.5 cursor-pointer"
              :class="trimMode === 'ai' ? 'bg-gradient-to-r from-teal-500 to-emerald-500 text-slate-950 shadow-md shadow-teal-500/20' : 'text-slate-400 hover:text-white hover:bg-slate-900'"
            >
              <span>🤖</span>
              <span>1. AI Đề Xuất Phân Đoạn (Tránh Chữ)</span>
              <span v-if="aiTimelineSegments.length > 0" class="px-1.5 py-0.2 rounded-full text-[10px] font-bold bg-slate-950/40 text-slate-950">
                {{ aiTimelineSegments.length }} đoạn
              </span>
            </button>

            <button
              type="button"
              @click="trimMode = 'manual'"
              class="flex-1 py-2 px-3 rounded-xl text-xs font-black transition-all flex items-center justify-center space-x-1.5 cursor-pointer"
              :class="trimMode === 'manual' ? 'bg-amber-500 text-slate-950 shadow-md shadow-amber-500/20' : 'text-slate-400 hover:text-white hover:bg-slate-900'"
            >
              <span>✂️</span>
              <span>2. Tự Chỉnh Mốc Cắt Thủ Công</span>
            </button>
          </div>

          <!-- ============================================== -->
          <!-- TAB 1: AI ĐỀ XUẤT CÁC PHÂN ĐOẠN CẮT TRÁNH CHỮ -->
          <!-- ============================================== -->
          <div v-if="trimMode === 'ai'" class="space-y-3">
            <div class="bg-gradient-to-r from-teal-950/40 via-slate-900 to-teal-950/40 border border-teal-500/30 p-3.5 rounded-2xl space-y-3">
              <div class="flex flex-wrap items-center justify-between gap-2.5">
                <div class="flex items-center space-x-2">
                  <span class="text-xl">🤖</span>
                  <div>
                    <div class="text-xs font-bold text-teal-300">AI Trợ Lý Cắt Video (Tránh Chữ & Watermark)</div>
                    <div class="text-[11px] text-slate-400">AI soi từng giây để phát hiện chữ đối thủ và bóc tách các đoạn cảnh sạch.</div>
                  </div>
                </div>
                <button
                  type="button"
                  @click="aiScanTrimmerSuggestion"
                  :disabled="aiScanningTrimmer"
                  class="px-3.5 py-1.5 bg-teal-500/20 hover:bg-teal-500/30 text-teal-300 border border-teal-500/40 text-xs font-bold rounded-xl transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
                >
                  <span v-if="aiScanningTrimmer" class="animate-spin">⏳</span>
                  <span v-else>🔍</span>
                  <span>{{ aiScanningTrimmer ? 'AI Đang Quét...' : (aiTimelineSegments.length > 0 ? 'Quét Lại AI' : 'AI Quét & Đưa Ra Các Đoạn Cắt') }}</span>
                </button>
              </div>

              <!-- THÔNG BÁO TỔNG QUAN AI -->
              <div v-if="aiSuggestionMessage" class="p-2.5 bg-teal-500/10 border border-teal-500/25 rounded-xl text-xs text-teal-200 flex items-start space-x-2">
                <span class="text-base shrink-0">💡</span>
                <div class="flex-1 text-[11px] leading-relaxed">
                  {{ aiSuggestionMessage }}
                </div>
              </div>

              <!-- THANH TIMELINE BAR PHÂN ĐOẠN TRỰC QUAN -->
              <div v-if="aiTimelineSegments.length > 0" class="space-y-2 pt-1">
                <div class="flex items-center justify-between text-[11px]">
                  <span class="font-bold text-slate-300 flex items-center space-x-1">
                    <span>📊 Dòng Thời Gian Phân Đoạn:</span>
                    <span class="text-emerald-400 font-mono">({{ formatSeconds(trimmerClipDuration) }})</span>
                  </span>
                  <span class="text-slate-400 text-[10px]">
                    Xanh = <span class="text-teal-300 font-bold">Cảnh sạch</span> • Đỏ = <span class="text-rose-400 font-bold">Dính chữ</span>
                  </span>
                </div>

                <div class="w-full h-5 bg-slate-950 rounded-lg overflow-hidden flex border border-slate-800 shadow-inner">
                  <div
                    v-for="seg in aiTimelineSegments"
                    :key="seg.id"
                    :style="{ width: seg.percent + '%' }"
                    class="h-full transition-all cursor-pointer relative group flex items-center justify-center text-[10px] font-mono font-bold"
                    :class="seg.type === 'clean' ? 'bg-teal-500/70 hover:bg-teal-400 text-slate-950' : 'bg-rose-500/70 hover:bg-rose-400 text-white'"
                    :title="`${seg.type === 'clean' ? '🌿 Sạch' : '⚠️ Dính chữ'}: ${seg.start}s - ${seg.end}s (${seg.duration}s)`"
                    @click="playSegmentPreview(seg)"
                  >
                    <span v-if="seg.percent > 10" class="truncate px-0.5">{{ seg.start }}s-{{ seg.end }}s</span>
                  </div>
                </div>

                <!-- DANH SÁCH TOÀN BỘ CÁC ĐOẠN ĐỀ XUẤT (HIỂN THỊ ĐẦY ĐỦ TỪ ĐOẠN 1) -->
                <div class="space-y-2 pt-2">
                  <div class="text-[11px] font-bold text-slate-300 flex items-center justify-between">
                    <span>Danh sách phân đoạn (Bật/Tắt để chọn đoạn muốn giữ):</span>
                    <span class="text-slate-500 text-[10px]">Bấm 'Xem Đoạn Này' để phát thử</span>
                  </div>

                  <div class="space-y-1.5">
                    <div
                      v-for="seg in aiTimelineSegments"
                      :key="seg.id"
                      class="p-2.5 rounded-xl border text-xs flex items-center justify-between gap-3 transition-all"
                      :class="seg.selected ? 'bg-teal-950/30 border-teal-500/50 shadow-sm' : 'bg-slate-950/70 border-slate-800/80 opacity-70'"
                    >
                      <div class="flex items-center space-x-2.5 flex-1 min-w-0">
                        <input
                          type="checkbox"
                          :checked="seg.selected"
                          @change="toggleSegmentSelection(seg)"
                          class="w-4 h-4 accent-teal-500 rounded cursor-pointer shrink-0"
                          title="Tick chọn để giữ đoạn này, bỏ tick để cắt bỏ"
                        />
                        <div class="truncate">
                          <div class="font-bold flex items-center space-x-1.5 text-xs">
                            <span :class="seg.type === 'clean' ? 'text-teal-300 font-black' : 'text-rose-400 font-black'">
                              {{ seg.type === 'clean' ? '🌿 Đoạn Sạch #' + seg.id : '⚠️ Đoạn Dính Chữ #' + seg.id }}
                            </span>
                            <span class="font-mono text-[11px] px-1.5 py-0.2 rounded bg-slate-900 border border-slate-800 text-slate-200">
                              ⏱️ {{ seg.start }}s - {{ seg.end }}s ({{ seg.duration }}s)
                            </span>
                          </div>
                          <div class="text-[11px] text-slate-400 truncate mt-0.5">
                            {{ seg.has_text ? ('Chữ phát hiện: ' + seg.text) : (seg.description || 'Cảnh quay sạch tự nhiên 100% (không dính chữ)') }}
                          </div>
                        </div>
                      </div>

                      <button
                        type="button"
                        @click="playSegmentPreview(seg)"
                        class="px-3 py-1.5 text-[11px] font-bold rounded-lg border flex items-center space-x-1 cursor-pointer transition-all shrink-0"
                        :class="activePlayingSegmentId === seg.id ? 'bg-teal-400 text-slate-950 border-teal-300 font-black shadow-lg shadow-teal-500/30' : 'bg-slate-800 hover:bg-slate-700 text-slate-200 border-slate-700'"
                        :title="activePlayingSegmentId === seg.id ? 'Bấm để tạm dừng' : 'Bấm để video phát đúng đoạn này'"
                      >
                        <span v-if="activePlayingSegmentId === seg.id">⏸️ Đang Phát...</span>
                        <span v-else>▶️ Xem Đoạn Này</span>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- ============================================== -->
          <!-- TAB 2: TỰ CHỈNH MỐC CẮT THỦ CÔNG                -->
          <!-- ============================================== -->
          <div v-else-if="trimMode === 'manual'" class="bg-slate-950 border border-slate-800 p-4 rounded-2xl space-y-3">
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

            <!-- TỔNG KẾT MỐC THỦ CÔNG -->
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
                class="px-3.5 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1.5 cursor-pointer transition-all border"
                :class="isPreviewingRange ? 'bg-amber-400 text-slate-950 border-amber-300 font-black shadow-md shadow-amber-500/30' : 'bg-slate-800 hover:bg-slate-700 text-white border-slate-700'"
                :title="isPreviewingRange ? 'Bấm để dừng' : 'Bấm để phát thử đoạn cắt đã chọn'"
              >
                <span>{{ isPreviewingRange ? '⏸️ Đang Phát Thử...' : '▶️ Xem Thử Đoạn Cắt' }}</span>
              </button>
            </div>
          </div>
        </div>

        <!-- ============================================== -->
        <!-- FOOTER CỐ ĐỊNH Ở ĐÁY: CHỈ 1 NÚT XÁC NHẬN RÕ RÀNG -->
        <!-- ============================================== -->
        <div class="shrink-0 px-6 py-3.5 border-t border-slate-800 bg-slate-950 flex flex-wrap items-center justify-between gap-3">
          <!-- THỐNG KÊ BÊN TRÁI -->
          <div class="text-xs text-slate-300">
            <template v-if="trimMode === 'ai'">
              <span>Đã chọn giữ: <strong class="text-teal-300 font-bold">{{ aiSelectedCleanCount }}</strong> phân đoạn</span>
              <span class="text-slate-400 ml-2">Tổng thời lượng sạch: <strong class="text-teal-400 font-mono text-sm">{{ aiSelectedTotalDuration }}s</strong></span>
            </template>
            <template v-else>
              <span>Thời lượng giữ lại: <strong class="text-amber-400 font-mono text-sm">{{ (trimEnd - trimStart).toFixed(1) }}s</strong></span>
            </template>
          </div>

          <!-- NÚT HÀNH ĐỘNG BÊN PHẢI (CHỈ 1 NÚT XÁC NHẬN CHÍNH XÁC) -->
          <div class="flex items-center space-x-2.5">
            <button
              type="button"
              @click="closeTrimmer"
              class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs rounded-xl cursor-pointer transition-all"
            >
              Hủy / Đóng
            </button>

            <!-- NÚT XÁC NHẬN TAB AI -->
            <button
              v-if="trimMode === 'ai'"
              type="button"
              @click="executeMultiSegmentTrim"
              :disabled="trimLoading || aiSelectedCleanCount === 0"
              class="px-5 py-2.5 bg-gradient-to-r from-teal-500 via-emerald-500 to-teal-400 hover:from-teal-400 hover:to-emerald-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-teal-950 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <span v-if="trimLoading" class="animate-spin text-sm">⏳</span>
              <span v-else class="text-sm">🔥</span>
              <span>XÁC NHẬN CẮT & GHÉP NỐI ({{ aiSelectedTotalDuration }}s)</span>
            </button>

            <!-- NÚT XÁC NHẬN TAB THỦ CÔNG -->
            <button
              v-else
              type="button"
              @click="executeTrim(true)"
              :disabled="trimLoading"
              class="px-5 py-2.5 bg-gradient-to-r from-amber-500 via-orange-500 to-amber-400 hover:from-amber-400 hover:to-orange-300 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-amber-950 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-40"
            >
              <span v-if="trimLoading" class="animate-spin text-sm">⏳</span>
              <span v-else class="text-sm">🔥</span>
              <span>XÁC NHẬN CẮT THEO MỐC THỦ CÔNG</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL XEM CHI TIẾT PHÂN CẢNH AI (AI SCENE INSPECTOR MODAL) -->
    <div
      v-if="modalSceneClip"
      class="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="modalSceneClip = null"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-2xl w-full p-6 space-y-4 shadow-2xl flex flex-col max-h-[90vh] overflow-y-auto">
        <!-- HEADER -->
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div class="flex items-center space-x-2.5">
            <span class="text-2xl">🌟</span>
            <div>
              <h3 class="text-sm font-black text-white uppercase tracking-wider">
                Kết Quả AI Gemini Soi Phân Cảnh Video
              </h3>
              <p class="text-xs text-slate-400 mt-0.5 line-clamp-1">
                {{ modalSceneClip.title }}
              </p>
            </div>
          </div>
          <button
            type="button"
            @click="modalSceneClip = null"
            class="text-slate-400 hover:text-white p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- TỔNG KẾT & HOOK 3S ĐẦU -->
        <div class="bg-slate-950 p-4 rounded-2xl border border-slate-800 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-slate-300">Tóm tắt nội dung video:</span>
            <span class="px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 font-black text-xs border border-emerald-500/30">
              Điểm thị giác: {{ modalSceneClip.quality_score || 7.0 }}/10
            </span>
          </div>
          <p class="text-xs text-slate-300 leading-relaxed italic bg-slate-900/60 p-3 rounded-xl border border-slate-800">
            "{{ modalSceneClip.scene_metadata?.summary || 'Clip thực tế bể bạt chất lượng cao' }}"
          </p>

          <!-- BEST HOOK -->
          <div v-if="modalSceneClip.hook_scene && modalSceneClip.hook_scene.start !== undefined" class="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-start space-x-3">
            <span class="text-2xl shrink-0">🎯</span>
            <div>
              <div class="flex items-center space-x-2 text-xs font-bold text-amber-300">
                <span>PHÂN ĐOẠN HOOK ĐẮT GIÁ NHẤT (GIỮ CHÂN TIKTOK)</span>
                <span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-200 font-mono">
                  ⏱️ {{ modalSceneClip.hook_scene.start }}s - {{ modalSceneClip.hook_scene.end }}s
                </span>
              </div>
              <p class="text-xs text-slate-300 mt-1">
                {{ modalSceneClip.hook_scene.description }}
              </p>
            </div>
          </div>
        </div>

        <!-- DANH SÁCH TẤT CẢ PHÂN CẢNH -->
        <div class="space-y-2">
          <h4 class="text-xs font-bold text-slate-300 flex items-center justify-between">
            <span>Danh sách các phân cảnh đã bóc tách:</span>
            <span class="text-slate-500 text-[11px]">{{ modalSceneClip.scene_metadata?.scenes?.length || 0 }} phân cảnh</span>
          </h4>

          <div class="space-y-2 max-h-60 overflow-y-auto pr-1">
            <div
              v-for="(sc, sIdx) in modalSceneClip.scene_metadata?.scenes || []"
              :key="sIdx"
              class="p-3 rounded-xl border text-xs flex items-center justify-between gap-3"
              :class="sc.is_junk ? 'bg-rose-950/20 border-rose-900/40 text-slate-400 opacity-60' : 'bg-slate-950 border-slate-800 text-slate-200'"
            >
              <div class="flex items-center space-x-2.5">
                <span class="font-mono text-emerald-400 font-bold bg-slate-900 px-2 py-1 rounded text-[11px] shrink-0">
                  {{ sc.start }}s - {{ sc.end }}s
                </span>
                <div>
                  <div class="flex items-center space-x-2">
                    <span
                      class="px-2 py-0.5 rounded text-[10px] font-bold uppercase"
                      :class="sc.is_junk ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30' : 'bg-blue-500/20 text-blue-300 border border-blue-500/30'"
                    >
                      {{ sc.is_junk ? '🚫 Cảnh rác (Bỏ qua)' : sc.tag }}
                    </span>
                    <span v-if="sc.is_hook" class="px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 text-[10px] font-bold">
                      ⭐ Hook
                    </span>
                  </div>
                  <p class="text-xs text-slate-300 mt-1 line-clamp-2">
                    {{ sc.description }}
                  </p>
                </div>
              </div>

              <div class="text-right shrink-0">
                <span class="text-xs font-bold" :class="sc.is_junk ? 'text-rose-400' : 'text-emerald-400'">
                  {{ sc.visual_score }}/10
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- FOOTER BUTTON -->
        <div class="flex items-center justify-between pt-3 border-t border-slate-800">
          <button
            type="button"
            @click="inspectSingleClip(modalSceneClip)"
            :disabled="inspectingClipId === modalSceneClip.id"
            class="px-4 py-2 bg-purple-500/20 hover:bg-purple-500/30 text-purple-300 border border-purple-500/40 text-xs font-bold rounded-xl transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
          >
            <span v-if="inspectingClipId === modalSceneClip.id" class="animate-spin">⏳</span>
            <span v-else>🔄</span>
            <span>Yêu cầu AI Soi Lại Clip Này</span>
          </button>

          <button
            type="button"
            @click="modalSceneClip = null"
            class="px-5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-xl cursor-pointer"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- MODAL BÁO CÁO KẾT QUẢ AI LỌC BỎ ĐOẠN CHỮ (CLEAN TEXT REPORT MODAL)      -->
    <!-- ===================================================================== -->
    <div
      v-if="cleanModalData"
      class="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="cleanModalData = null"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-2xl w-full p-6 space-y-4 shadow-2xl flex flex-col max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div class="flex items-center space-x-2.5">
            <span class="text-2xl">✂️</span>
            <div>
              <h3 class="text-sm font-black text-white uppercase tracking-wider">
                {{ cleanModalData.is_preview ? 'Kế Hoạch AI Đề Xuất Cắt Bỏ Chữ (Chờ Bạn Xác Nhận)' : 'Kết Quả AI Loại Bỏ Phân Đoạn Có Chữ' }}
              </h3>
              <p class="text-xs text-slate-400 mt-0.5">
                {{ cleanModalData.is_preview ? 'AI đã quét tìm ra các đoạn sạch và đoạn dính chữ. Kiểm tra kỹ rồi bấm Xác Nhận Cắt bên dưới.' : 'Cắt bỏ watermark & text đối thủ, ghép nối giữ nguyên cảnh quay sạch 100%' }}
              </p>
            </div>
          </div>
          <button
            type="button"
            @click="cleanModalData = null"
            class="text-slate-400 hover:text-white p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- TỔNG QUAN STATS -->
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          <div class="bg-slate-950 p-3 rounded-xl border border-slate-800 text-center">
            <div class="text-[11px] text-slate-400">Tổng quét</div>
            <div class="text-lg font-black text-white mt-0.5">{{ cleanModalData.stats?.total || 0 }}</div>
          </div>
          <div class="bg-teal-950/30 p-3 rounded-xl border border-teal-500/30 text-center">
            <div class="text-[11px] text-teal-400">{{ cleanModalData.is_preview ? 'Đề xuất cắt' : 'Đã cắt bỏ chữ' }}</div>
            <div class="text-lg font-black text-teal-300 mt-0.5">{{ cleanModalData.is_preview ? (cleanModalData.stats?.suggested || 0) : (cleanModalData.stats?.cleaned || 0) }}</div>
          </div>
          <div class="bg-emerald-950/30 p-3 rounded-xl border border-emerald-500/30 text-center">
            <div class="text-[11px] text-emerald-400">Sạch sẵn 100%</div>
            <div class="text-lg font-black text-emerald-300 mt-0.5">{{ cleanModalData.stats?.already_clean || 0 }}</div>
          </div>
          <div class="bg-rose-950/30 p-3 rounded-xl border border-rose-500/30 text-center">
            <div class="text-[11px] text-rose-400">Dính chữ toàn bộ</div>
            <div class="text-lg font-black text-rose-300 mt-0.5">{{ cleanModalData.stats?.all_text || 0 }}</div>
          </div>
        </div>

        <!-- DANH SÁCH CHI TIẾT TỪNG CLIP -->
        <div class="space-y-2">
          <div class="flex items-center justify-between">
            <h4 class="text-xs font-bold text-slate-300">
              {{ cleanModalData.is_preview ? 'Các đoạn video AI đề xuất cắt (Bấm vào clip để mở Studio xem thử):' : 'Chi tiết từng video clip:' }}
            </h4>
            <span class="text-[10px] text-teal-400 font-medium">💡 Bấm nút '▶️ Xem Thử' để kiểm tra từng mốc cắt</span>
          </div>
          <div class="space-y-2 max-h-72 overflow-y-auto pr-1">
            <div
              v-for="(item, idx) in cleanModalData.results || []"
              :key="idx"
              @click="openTrimmerFromCleanItem(item)"
              class="p-3 rounded-xl border text-xs flex items-center justify-between gap-3 hover:border-teal-400/80 transition-all cursor-pointer group"
              :class="item.status === 'suggested_cut' || item.status === 'cleaned' ? 'bg-teal-950/20 border-teal-500/40 hover:bg-teal-950/40' : item.status === 'clean' ? 'bg-slate-950 border-slate-800 hover:bg-slate-900' : 'bg-rose-950/20 border-rose-900/40 hover:bg-rose-950/30'"
            >
              <div class="flex-1 min-w-0">
                <div class="font-bold text-white truncate text-xs flex items-center space-x-1.5">
                  <span class="group-hover:text-teal-300 transition-colors">{{ item.title || ('Clip #' + (idx + 1)) }}</span>
                  <span class="text-[10px] text-teal-400 opacity-0 group-hover:opacity-100 transition-opacity font-normal">🔍 Bấm xem chi tiết</span>
                </div>
                <div class="text-[11px] text-slate-400 mt-0.5">{{ item.message }}</div>
                <div v-if="item.clean_intervals && item.clean_intervals.length > 0" class="flex flex-wrap gap-1 mt-1">
                  <span
                    v-for="(ci, cIdx) in item.clean_intervals"
                    :key="cIdx"
                    class="px-1.5 py-0.2 rounded bg-teal-500/20 text-teal-300 text-[10px] font-mono"
                  >
                    🌿 Đoạn sạch: {{ ci.start || ci[0] }}s - {{ ci.end || ci[1] }}s
                  </span>
                </div>
              </div>
              <div class="shrink-0 flex items-center space-x-2.5">
                <div class="text-right">
                  <span
                    class="px-2 py-0.5 rounded text-[10px] font-bold"
                    :class="item.status === 'suggested_cut' ? 'bg-amber-500/20 text-amber-300' : item.status === 'cleaned' ? 'bg-teal-500/20 text-teal-300' : item.status === 'clean' ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'"
                  >
                    {{ item.status === 'suggested_cut' ? '✂️ Đề xuất cắt' : item.status === 'cleaned' ? '✂️ Đã cắt sạch' : item.status === 'clean' ? '🌿 Sạch 100%' : '⚠️ Chữ toàn bộ' }}
                  </span>
                  <div v-if="item.old_duration && (item.new_duration || item.suggested_duration)" class="text-[10px] text-slate-400 font-mono mt-0.5">
                    {{ item.old_duration }}s → {{ item.new_duration || item.suggested_duration }}s
                  </div>
                </div>

                <button
                  type="button"
                  @click.stop="openTrimmerFromCleanItem(item)"
                  class="px-2.5 py-1.5 bg-teal-500 hover:bg-teal-400 text-slate-950 font-black text-xs rounded-lg transition-all flex items-center space-x-1 cursor-pointer shadow-md shadow-teal-950 shrink-0"
                  title="Mở Studio để xem video player và xem thử từng đoạn"
                >
                  <span>▶️ Xem Thử</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <div class="flex items-center justify-between pt-3 border-t border-slate-800">
          <button
            type="button"
            @click="cleanModalData = null"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 font-bold text-xs rounded-xl cursor-pointer"
          >
            {{ cleanModalData.is_preview ? '✕ Hủy Bỏ' : 'Đóng' }}
          </button>

          <button
            v-if="cleanModalData.is_preview"
            type="button"
            @click="confirmBatchCleanExecution"
            :disabled="batchCleaningText || (cleanModalData.stats?.suggested || 0) === 0"
            class="px-5 py-2.5 bg-gradient-to-r from-teal-500 via-emerald-500 to-teal-400 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-black text-xs rounded-xl shadow-lg shadow-teal-950 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-40"
          >
            <span v-if="batchCleaningText" class="animate-spin text-sm">⏳</span>
            <span v-else class="text-sm">🔥</span>
            <span>XÁC NHẬN CẮT ({{ cleanModalData.stats?.suggested || 0 }} VIDEO THEO ĐỀ XUẤT)</span>
          </button>
        </div>
      </div>
    </div>

    <!-- ===================================================================== -->
    <!-- MODAL LỒNG TIẾNG LẠI CHO VIDEO THÀNH PHẨM (REVOICE STUDIO - 2 MODES)  -->
    <!-- ===================================================================== -->
    <div
      v-if="modalRevoice"
      class="fixed inset-0 z-50 bg-black/85 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="closeRevoiceModal"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-2xl w-full p-6 space-y-5 shadow-2xl flex flex-col max-h-[92vh] overflow-y-auto">
        <!-- HEADER -->
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div class="flex items-center space-x-2.5">
            <span class="text-2xl">🎙️</span>
            <div>
              <h3 class="text-sm md:text-base font-black text-white uppercase tracking-wider flex items-center space-x-2">
                <span>Studio Lồng Tiếng Video — {{ activeProfile?.name || 'Shop' }}</span>
                <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-teal-500/20 text-teal-300 border border-teal-500/30">
                  {{ isBulkRevoice ? `Hàng Loạt (${selectedRenderedIds.length} video)` : '1 Video' }}
                </span>
              </h3>
              <p class="text-xs text-slate-400 mt-0.5 line-clamp-1">
                {{ isBulkRevoice ? `Đang thao tác trên ${selectedRenderedIds.length} video đã chọn` : modalRevoice.title }}
              </p>
            </div>
          </div>
          <button
            type="button"
            @click="closeRevoiceModal"
            class="text-slate-400 hover:text-white p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-bold cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- 2 CHẾ ĐỘ (2 MODES): CARD TO RÕ -->
        <div class="space-y-3">
          <label class="text-xs font-black text-white tracking-wider uppercase flex items-center space-x-2">
            <span class="text-amber-400">⚙️</span>
            <span>CHỌN 1 TRONG 2 CHẾ ĐỘ LỒNG TIẾNG:</span>
          </label>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <!-- MODE 1 -->
            <button
              type="button"
              @click="revoiceMode = 'ai_generated'"
              class="p-4 rounded-2xl border text-left transition-colors duration-100 cursor-pointer flex flex-col justify-between space-y-2.5 select-none"
              :class="revoiceMode === 'ai_generated' ? 'bg-emerald-950/40 border-emerald-500 ring-1 ring-emerald-500/50 text-white' : 'bg-slate-950 border-slate-800 hover:border-slate-700 text-slate-300'"
            >
              <div class="flex items-center justify-between w-full">
                <span
                  class="px-2.5 py-1 rounded-lg text-xs font-black flex items-center space-x-1"
                  :class="revoiceMode === 'ai_generated' ? 'bg-emerald-500 text-slate-950' : 'bg-slate-800 text-slate-400'"
                >
                  <span>🤖</span>
                  <span>MODE 1</span>
                </span>
                <span v-if="revoiceMode === 'ai_generated'" class="text-emerald-400 text-xs font-bold">✓ ĐANG CHỌN</span>
              </div>
              <div>
                <h4 class="font-black text-xs md:text-sm text-white">
                  AI TỰ SINH TEXT & TỰ ĐỌC GHÉP VÀO VIDEO
                </h4>
                <p class="text-[11px] text-slate-400 mt-1.5 leading-relaxed">
                  AI Gemini tự viết kịch bản giật tít chuẩn SEO TikTok theo hồ sơ {{ activeProfile?.name || 'Shop' }} ➔ AI tự đọc thuyết minh và ghép đè vào video.
                </p>
              </div>
              <div class="text-[10px] font-bold text-emerald-400/90 pt-1 border-t border-slate-800/80">
                ⚡ Không cần nghĩ kịch bản, AI làm tự động 100%
              </div>
            </button>

            <!-- MODE 2 -->
            <button
              type="button"
              @click="revoiceMode = 'custom_script'"
              class="p-4 rounded-2xl border text-left transition-colors duration-100 cursor-pointer flex flex-col justify-between space-y-2.5 select-none"
              :class="revoiceMode === 'custom_script' ? 'bg-teal-950/40 border-teal-500 ring-1 ring-teal-500/50 text-white' : 'bg-slate-950 border-slate-800 hover:border-slate-700 text-slate-300'"
            >
              <div class="flex items-center justify-between w-full">
                <span
                  class="px-2.5 py-1 rounded-lg text-xs font-black flex items-center space-x-1"
                  :class="revoiceMode === 'custom_script' ? 'bg-teal-400 text-slate-950' : 'bg-slate-800 text-slate-400'"
                >
                  <span>✍️</span>
                  <span>MODE 2</span>
                </span>
                <span v-if="revoiceMode === 'custom_script'" class="text-teal-300 text-xs font-bold">✓ ĐANG CHỌN</span>
              </div>
              <div>
                <h4 class="font-black text-xs md:text-sm text-white">
                  ĐƯA KỊCH BẢN SẴN ➔ AI ĐỌC GẮN VÀO VIDEO
                </h4>
                <p class="text-[11px] text-slate-400 mt-1.5 leading-relaxed">
                  Bạn dán trực tiếp lời thoại / kịch bản của riêng bạn ➔ AI Edge-TTS đọc đúng từng câu chữ ➔ Gắn chuẩn xác vào video.
                </p>
              </div>
              <div class="text-[10px] font-bold text-teal-400/90 pt-1 border-t border-slate-800/80">
                🎯 Kiểm soát 100% lời thoại, giá tiền, số điện thoại
              </div>
            </button>
          </div>
        </div>

        <!-- FORM NHẬP LIỆU THEO CHẾ ĐỘ ĐANG CHỌN -->
        <!-- NẾU MODE 1: AI TỰ SINH TEXT -->
        <div v-show="revoiceMode === 'ai_generated'" class="space-y-3 bg-slate-950 p-4 rounded-2xl border border-slate-800">
          <div>
            <label class="block text-xs font-bold text-emerald-400 mb-1">
              Chủ đề hoặc định hướng cho AI tự viết kịch bản:
            </label>
            <input
              type="text"
              v-model="revoiceTopic"
              class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-white placeholder-slate-500 focus:border-emerald-500 focus:outline-none"
              :placeholder="'VD: Báo giá ' + (activeProfile?.main_products || 'sản phẩm') + '... ' + (activeProfile?.usp_highlights || '')"
            />
          </div>

          <div class="space-y-1.5">
            <span class="text-[11px] text-slate-400 font-semibold">Gợi ý chủ đề nhanh:</span>
            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="st in ['Ưu đãi & Báo giá mới nhất', 'Nhu cầu & Nỗi đau khách hàng', 'Điểm mạnh khác biệt (USP)', 'Cam kết bảo hành chính hãng']"
                :key="st"
                type="button"
                @click="revoiceTopic = st"
                class="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-emerald-300 border border-slate-800 text-[11px] transition-all cursor-pointer"
              >
                + {{ st }}
              </button>
            </div>
          </div>
        </div>

        <!-- NẾU MODE 2: ĐƯA KỊCH BẢN SẴN -->
        <div v-show="revoiceMode === 'custom_script'" class="space-y-3 bg-slate-950 p-4 rounded-2xl border border-slate-800">
          <div class="flex items-center justify-between">
            <label class="text-xs font-bold text-teal-300 flex items-center space-x-1.5">
              <span>📝</span>
              <span>Dán kịch bản / lời thoại bạn muốn AI đọc vào đây:</span>
            </label>
            <div class="text-[11px] text-slate-400 flex items-center space-x-2">
              <span>Số từ: <strong class="text-amber-400">{{ revoiceScriptWords }}</strong></span>
              <span>•</span>
              <span>Ước tính: <strong class="text-teal-400">{{ revoiceScriptDuration }}s</strong></span>
            </div>
          </div>

          <textarea
            v-model="revoiceScriptText"
            rows="4"
            class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-white placeholder-slate-500 focus:border-teal-500 focus:outline-none leading-relaxed font-sans"
            :placeholder="'VD: Giới thiệu ' + (activeProfile?.main_products || 'sản phẩm') + ' từ ' + (activeProfile?.name || 'Shop') + '... ' + (activeProfile?.default_cta || 'Nhấp ngay giỏ hàng!')"
          ></textarea>

          <div class="flex flex-wrap items-center justify-between gap-2 text-xs pt-1">
            <span class="text-[11px] text-slate-400 font-semibold">Mẫu kịch bản sẵn:</span>
            <div class="flex items-center space-x-1.5">
              <button
                type="button"
                @click="fillRevoiceSampleText('bao_gia')"
                class="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 text-[11px] border border-slate-800 cursor-pointer"
              >
                Ưu đãi & Báo giá
              </button>
              <button
                type="button"
                @click="fillRevoiceSampleText('noi_dau')"
                class="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 text-[11px] border border-slate-800 cursor-pointer"
              >
                Nhu cầu khách hàng
              </button>
              <button
                type="button"
                @click="fillRevoiceSampleText('usp')"
                class="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 text-[11px] border border-slate-800 cursor-pointer"
              >
                Điểm khác biệt (USP)
              </button>
            </div>
          </div>
        </div>

        <!-- CẤU HÌNH GIỌNG ĐỌC & TÙY CHỌN GHI ĐÈ -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-slate-950 p-4 rounded-2xl border border-slate-800">
          <div>
            <label class="block text-xs font-semibold text-slate-300 mb-1.5">
              Chọn Giọng Đọc AI:
            </label>
            <select
              v-model="revoiceVoice"
              class="w-full bg-slate-900 border border-slate-700 rounded-xl p-2.5 text-xs text-white focus:outline-none focus:border-teal-500 cursor-pointer"
            >
              <option v-for="v in voices" :key="v.id" :value="v.id">
                {{ v.gender === 'female' ? '👩' : (v.gender === 'male' ? '👨' : '🎙️') }} {{ v.name }} [{{ v.badge || v.region }}]
              </option>
            </select>
          </div>

          <div v-if="!isBulkRevoice" class="flex flex-col justify-end">
            <label class="flex items-center space-x-2 text-xs text-slate-300 cursor-pointer py-2">
              <input
                type="checkbox"
                v-model="revoiceReplaceOriginal"
                class="w-4 h-4 accent-teal-400 rounded cursor-pointer"
              />
              <span>Ghi đè trực tiếp video hiện tại (Giữ kho gọn gàng)</span>
            </label>
            <p class="text-[10px] text-slate-500">
              Nếu bỏ chọn, hệ thống sẽ tạo thêm 1 video mới trong kho.
            </p>
          </div>
        </div>

        <!-- NÚT THỰC HIỆN -->
        <div class="flex items-center justify-between pt-2 border-t border-slate-800 gap-3">
          <button
            type="button"
            @click="closeRevoiceModal"
            class="px-5 py-3 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold rounded-xl text-xs cursor-pointer transition-all"
          >
            Hủy Bỏ
          </button>

          <button
            type="button"
            @click="executeRevoice"
            :disabled="revoiceLoading"
            class="flex-1 py-3.5 bg-gradient-to-r from-teal-500 via-emerald-500 to-teal-400 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-black rounded-xl text-xs md:text-sm shadow-lg transition-colors duration-100 flex items-center justify-center space-x-2 cursor-pointer disabled:opacity-50"
          >
            <span v-if="revoiceLoading" class="animate-spin text-base">⏳</span>
            <span v-else class="text-base">🎙️</span>
            <span>
              {{ revoiceLoading ? 'ĐANG TIẾN HÀNH LỒNG TIẾNG...' : (isBulkRevoice ? `BẮT ĐẦU LỒNG TIẾNG CHO ${selectedRenderedIds.length} VIDEO` : (revoiceMode === 'ai_generated' ? 'BẮT ĐẦU: AI TỰ SINH TEXT & TỰ ĐỌC VÀO VIDEO' : 'BẮT ĐẦU: ĐỌC THEO KỊCH BẢN CỦA BẠN')) }}
            </span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { DEFAULT_HASHTAGS } from '~/constants'
import { useBrandProfile } from '~/composables/useBrandProfile'
import { useVoices } from '~/composables/useVoices'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase
const { activeProfile, workspaceVersion } = useBrandProfile()
const { voices, fetchVoices } = useVoices()

// Tab state: 'rendered' (Video đã cook) hoặc 'crawl' (Video crawl thô)
const activeTab = ref('rendered')
const isRefreshing = ref(false)

const workspaceHeaders = computed(() => {
  return activeProfile.value?.id ? { 'X-Workspace-Id': activeProfile.value.id } : {}
})

// 1. Thống kê tổng quan chính xác 100% từ Backend (dùng $fetch client-side tránh SSR payload cache)
const rawStats = ref({ total: 0 })
const loadRawStats = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/stats/`, {
      headers: workspaceHeaders.value
    })
    rawStats.value = res || { total: 0 }
  } catch (err) {
    console.error('Lỗi khi tải thống kê video thô:', err)
  }
}
const refreshRawStats = loadRawStats

const renderedStats = ref({ total: 0, published: 0, unpublished: 0 })
const loadRenderedStats = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/rendered/stats/`, {
      headers: workspaceHeaders.value
    })
    renderedStats.value = res || { total: 0, published: 0, unpublished: 0 }
  } catch (err) {
    console.error('Lỗi khi tải thống kê video thành phẩm:', err)
  }
}
const refreshRenderedStats = loadRenderedStats

// 2. Tab 1 State & Phân trang: Video thành phẩm (Rendered Videos)
const renderedPage = ref(1)
const renderedPageSize = ref(12)
const searchRendered = ref('')
const filterPublished = ref('all') // 'all', 'unpublished', 'published'
const isLoadingRendered = ref(false)

const renderedData = ref({ count: 0, results: [] })

const loadRenderedVideos = async () => {
  isLoadingRendered.value = true
  try {
    const params = new URLSearchParams()
    params.append('page', String(renderedPage.value))
    params.append('page_size', String(renderedPageSize.value))
    if (searchRendered.value.trim()) {
      params.append('search', searchRendered.value.trim())
    }
    if (selectedLineId.value) {
      params.append('line', selectedLineId.value)
    }
    if (filterPublished.value === 'published') {
      params.append('is_published', 'true')
    } else if (filterPublished.value === 'unpublished') {
      params.append('is_published', 'false')
    }
    const res = await $fetch(`${apiBase}/api/v1/videos/rendered/?${params.toString()}`, {
      headers: workspaceHeaders.value
    })
    renderedData.value = res || { count: 0, results: [] }
  } catch (err) {
    console.error('Lỗi khi tải video thành phẩm:', err)
  } finally {
    isLoadingRendered.value = false
  }
}
const refreshRendered = loadRenderedVideos


// Dòng sản phẩm đang chọn (rỗng = tất cả)
const productLines = ref([])
const selectedLineId = ref("")
const fetchProductLines = async () => {
  if (!activeProfile.value?.id) { productLines.value = []; return }
  try {
    const res = await $fetch(`${apiBase}/api/v1/product-lines/`, { headers: workspaceHeaders.value })
    productLines.value = res?.results || res || []
    if (selectedLineId.value && !productLines.value.some((l) => l.id === selectedLineId.value)) selectedLineId.value = ''
  } catch (err) {
    console.error('Không tải được dòng sản phẩm', err)
  }
}
const selectLine = (id) => {
  if (selectedLineId.value === id) return
  selectedLineId.value = id
  renderedPage.value = 1
  loadRenderedVideos()
}
const createProductLine = async () => {
  const name = (window.prompt('Tên dòng sản phẩm (VD: Bạt HDPE):') || '').trim()
  if (!name) return
  try {
    const created = await $fetch(`${apiBase}/api/v1/product-lines/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { name },
    })
    await fetchProductLines()
    if (created?.id) selectLine(created.id)
  } catch (err) {
    window.alert(err?.data?.name?.[0] || 'Không tạo được dòng (có thể trùng tên).')
  }
}
watch(() => activeProfile.value?.id, (id, prev) => {
  if (prev !== undefined) selectedLineId.value = ''
  fetchProductLines()
}, { immediate: true })

const renderedVideos = computed(() => renderedData.value?.results || [])
const renderedTotalCount = computed(() => renderedData.value?.count ?? (renderedStats.value?.total || 0))
const renderedTotalPages = computed(() => Math.max(1, Math.ceil(renderedTotalCount.value / renderedPageSize.value)))

watch([renderedPage, renderedPageSize], () => {
  loadRenderedVideos()
})

watch(searchRendered, () => {
  renderedPage.value = 1
  loadRenderedVideos()
})
watch(filterPublished, () => {
  renderedPage.value = 1
  loadRenderedVideos()
})

const filteredRendered = computed(() => renderedVideos.value)

// 3. Tab 2 State & Phân trang: Video footage thô (Raw Videos)
const rawPage = ref(1)
const rawPageSize = ref(24)
const searchRaw = ref('')
const isLoadingRaw = ref(false)

const rawData = ref({ count: 0, results: [] })

const loadRawVideos = async () => {
  isLoadingRaw.value = true
  try {
    const params = new URLSearchParams()
    params.append('page', String(rawPage.value))
    params.append('page_size', String(rawPageSize.value))
    if (searchRaw.value.trim()) {
      params.append('search', searchRaw.value.trim())
    }
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/?${params.toString()}`, {
      headers: workspaceHeaders.value
    })
    rawData.value = res || { count: 0, results: [] }
  } catch (err) {
    console.error('Lỗi khi tải video thô:', err)
  } finally {
    isLoadingRaw.value = false
  }
}
const refreshRaw = loadRawVideos

const rawVideos = computed(() => rawData.value?.results || [])
const rawTotalCount = computed(() => rawData.value?.count ?? (rawStats.value?.total || 0))
const rawTotalPages = computed(() => Math.max(1, Math.ceil(rawTotalCount.value / rawPageSize.value)))

watch([rawPage, rawPageSize], () => {
  loadRawVideos()
})

watch(searchRaw, () => {
  rawPage.value = 1
  loadRawVideos()
})

// Hàm nạp lại toàn bộ dữ liệu mới nhất từ máy chủ (bỏ qua cache)
const refreshAllData = async () => {
  isRefreshing.value = true
  try {
    await Promise.allSettled([
      refreshRawStats(),
      refreshRenderedStats(),
      refreshRendered(),
      refreshRaw()
    ])
  } finally {
    isRefreshing.value = false
  }
}

// Khi component được mount (ví dụ: chuyển từ menu sang Kho Video), luôn tự động refresh data mới nhất
onMounted(async () => {
  fetchVoices()
  await refreshAllData()
})

// Tự động reload toàn bộ kho video khi chuyển Shop
watch(workspaceVersion, async () => {
  renderedPage.value = 1
  rawPage.value = 1
  selectedRenderedIds.value = []
  selectedRawIds.value = []
  await refreshAllData()
})

watch(activeProfile, async (newProf, oldProf) => {
  if (newProf?.id !== oldProf?.id) {
    await refreshAllData()
  }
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

// Caption default theo hồ sơ Shop đang chọn
const getDefaultCaption = (title) => {
  const p = activeProfile.value
  const name = p?.name || 'Shop'
  const t = (title || `Sản Phẩm ${name}`).replace(/^\[.*?\]\s*/, '')
  const usp = p?.usp_highlights ? `\n✨ ${p.usp_highlights}` : ''
  const hotline = p?.hotline ? `\n📞 Hotline/Zalo: ${p.hotline}` : ''
  const cta = p?.default_cta ? `\n🛒 ${p.default_cta}` : `\n🛒 Nhấp giỏ hàng góc dưới video để đặt mua trực tiếp!`
  const fallbackTags = `#${name.toLowerCase().replace(/[^a-z0-9]/g, '')} #xuhuong #sanphamchinhhang #tiktokshop`
  const tags = p?.default_hashtags || fallbackTags
  return `${t.toUpperCase()}${usp}${hotline}${cta}\n${tags}`
}

// 1-Click Copy Caption
const copyTextToClipboard = (text) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  alert('✅ Đã sao chép toàn bộ Caption & Hashtags chuẩn SEO! Mở TikTok / Reels dán vào là đăng bài được ngay.')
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

// Xóa video rendered đơn lẻ
const deleteRenderedVideo = async (item) => {
  if (!confirm(`Bà con có chắc muốn xóa video thành phẩm "${item.title}" khỏi kho không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/rendered/${item.id}/`, { method: 'DELETE' })
    const idx = selectedRenderedIds.value.indexOf(item.id)
    if (idx > -1) {
      selectedRenderedIds.value.splice(idx, 1)
    }
    await Promise.allSettled([
      refreshRendered(),
      refreshRenderedStats()
    ])
    alert('✅ Đã xóa video thành phẩm khỏi kho!')
  } catch (err) {
    alert('Lỗi: ' + (err.data?.error || err.message))
  }
}

// Xóa hàng loạt video thành phẩm đã chọn
const isDeletingBulkRendered = ref(false)
const deleteBulkRenderedSelected = async () => {
  if (selectedRenderedIds.value.length === 0) return
  const count = selectedRenderedIds.value.length
  if (!confirm(`Bà con có chắc chắn muốn xóa vĩnh viễn ${count} video thành phẩm đã chọn khỏi kho không?\n(Toàn bộ file video và âm thanh sẽ được giải phóng khỏi ổ đĩa)`)) {
    return
  }
  isDeletingBulkRendered.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/rendered/bulk-delete/`, {
      method: 'POST',
      body: { ids: selectedRenderedIds.value }
    })
    alert(res?.message || `✅ Đã xóa thành công ${count} video thành phẩm khỏi kho!`)
    selectedRenderedIds.value = []
    await Promise.allSettled([
      refreshRendered(),
      refreshRenderedStats()
    ])
  } catch (err) {
    alert('Lỗi khi xóa hàng loạt: ' + (err.data?.error || err.message))
  } finally {
    isDeletingBulkRendered.value = false
  }
}

// Selection Tab 1 (Rendered Videos)
const selectedRenderedIds = ref([])
const toggleSelectRendered = (id) => {
  const idx = selectedRenderedIds.value.indexOf(id)
  if (idx > -1) {
    selectedRenderedIds.value.splice(idx, 1)
  } else {
    selectedRenderedIds.value.push(id)
  }
}
const selectAllRendered = () => {
  const pageIds = renderedVideos.value.map(v => v.id)
  const newSet = new Set([...selectedRenderedIds.value, ...pageIds])
  selectedRenderedIds.value = Array.from(newSet)
}
const selectAllRenderedStore = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/rendered/?page_size=1000`, {
      headers: workspaceHeaders.value
    })
    const allIds = (res?.results || []).map(v => v.id)
    selectedRenderedIds.value = allIds
  } catch (err) {
    selectedRenderedIds.value = renderedVideos.value.map(v => v.id)
  }
}
const deselectAllRendered = () => {
  selectedRenderedIds.value = []
}

// Modal Lồng Tiếng Lại Video (Revoice Studio - 2 Modes)
const modalRevoice = ref(null)
const isBulkRevoice = ref(false)
const revoiceMode = ref('ai_generated') // 'ai_generated' hoặc 'custom_script'
const revoiceVoice = ref('vi-VN-NamMinhNeural')
const revoiceTopic = ref('')
const revoiceScriptText = ref('')
const revoiceReplaceOriginal = ref(true)
const revoiceLoading = ref(false)
const revoiceMsg = ref('')

// Thống kê số từ và thời lượng đọc ước tính của kịch bản
const revoiceScriptWords = computed(() => {
  if (!revoiceScriptText.value.trim()) return 0
  return revoiceScriptText.value.trim().split(/\s+/).length
})
const revoiceScriptDuration = computed(() => {
  if (revoiceScriptWords.value === 0) return 0
  return Math.round((revoiceScriptWords.value / 2.8) * 10) / 10
})

const openRevoiceModal = (item) => {
  isBulkRevoice.value = false
  modalRevoice.value = item
  revoiceVoice.value = item.voice_used || 'vi-VN-NamMinhNeural'
  revoiceTopic.value = item.title ? item.title.replace(/^\[.*?\]\s*/, '') : ''
  revoiceScriptText.value = item.caption ? item.caption.split('📞')[0].split('🛒')[0].trim() : ''
  revoiceReplaceOriginal.value = true
  revoiceMsg.value = ''
}

const openBulkRevoiceModal = () => {
  if (selectedRenderedIds.value.length === 0) {
    alert('Vui lòng chọn ít nhất 1 video để lồng tiếng lại!')
    return
  }
  isBulkRevoice.value = true
  modalRevoice.value = {
    title: `${selectedRenderedIds.value.length} video thành phẩm đã chọn`
  }
  revoiceTopic.value = ''
  revoiceScriptText.value = ''
  revoiceReplaceOriginal.value = true
  revoiceMsg.value = ''
}

const closeRevoiceModal = () => {
  modalRevoice.value = null
  revoiceMsg.value = ''
}

const fillRevoiceSampleText = (type) => {
  const p = activeProfile.value
  const name = p?.name || 'Shop'
  const prods = p?.main_products || 'sản phẩm chính hãng'
  const usp = p?.usp_highlights || 'chất lượng vượt trội, bảo hành uy tín'
  const cta = p?.default_cta || 'Nhấp ngay vào giỏ hàng góc dưới video để đặt mua nhé!'

  if (type === 'bao_gia') {
    revoiceScriptText.value = `Báo giá sản phẩm ${prods} mới nhất từ ${name}: Cam kết ${usp}. ${cta}`
  } else if (type === 'nuoi_luon' || type === 'noi_dau') {
    revoiceScriptText.value = `Nếu bạn đang tìm kiếm ${prods} chất lượng và bền bỉ thì đừng bỏ qua các sản phẩm từ ${name}. ${usp}. ${cta}`
  } else if (type === 'ron_xa' || type === 'usp') {
    revoiceScriptText.value = `Điểm khác biệt lớn nhất khiến khách hàng luôn tin tưởng ${name} chính là ${usp}. ${cta}`
  }
}

const executeRevoice = async () => {
  if (revoiceMode.value === 'custom_script' && !revoiceScriptText.value.trim() && !isBulkRevoice.value) {
    alert('Vui lòng nhập nội dung kịch bản lời thoại bạn muốn AI đọc!')
    return
  }

  revoiceLoading.value = true
  revoiceMsg.value = 'Đang tiến hành tạo giọng đọc AI và lồng vào video...'

  try {
    if (isBulkRevoice.value) {
      // Bulk revoice
      const res = await $fetch(`${apiBase}/api/v1/videos/rendered/bulk-revoice/`, {
        method: 'POST',
        body: {
          ids: selectedRenderedIds.value,
          mode: revoiceMode.value,
          voice: revoiceVoice.value,
          script_text: revoiceMode.value === 'custom_script' ? revoiceScriptText.value.trim() : ''
        }
      })
      alert(res.message || '✅ Đã hoàn thành lồng tiếng cho các video đã chọn!')
      closeRevoiceModal()
      selectedRenderedIds.value = []
      await refreshRendered()
      await refreshRenderedStats()
    } else {
      // Single revoice
      const res = await $fetch(`${apiBase}/api/v1/videos/rendered/${modalRevoice.value.id}/revoice/`, {
        method: 'POST',
        body: {
          mode: revoiceMode.value,
          voice: revoiceVoice.value,
          topic: revoiceTopic.value.trim(),
          script_text: revoiceScriptText.value.trim(),
          replace_original: revoiceReplaceOriginal.value
        }
      })
      alert(res.message || '✅ Lồng tiếng mới cho video thành công!')
      closeRevoiceModal()
      await refreshRendered()
      await refreshRenderedStats()
    }
  } catch (err) {
    alert('❌ Lỗi lồng tiếng: ' + (err.data?.error || err.message))
  } finally {
    revoiceLoading.value = false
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
const trimMode = ref('ai') // 'ai' hoặc 'manual'
const activePlayingSegmentId = ref(null) // ID phân đoạn đang phát thử
const isPreviewingRange = ref(false) // Trạng thái đang phát thử mốc thủ công

const openTrimmer = (clip, type = 'raw') => {
  trimmerType.value = type
  trimmerClip.value = clip
  trimMode.value = 'ai'
  trimmerClipDuration.value = clip.duration || 30
  trimStart.value = 0
  trimEnd.value = Number(clip.duration ? clip.duration.toFixed(1) : 15)
  trimmerCurrentTime.value = 0
  activePlayingSegmentId.value = null
  isPreviewingRange.value = false
  aiTimelineSegments.value = []
  aiSuggestionMessage.value = ''
  if (modalPreviewClip.value) {
    modalPreviewClip.value = null
  }
}

const closeTrimmer = () => {
  if (trimmerVideoRef.value) {
    trimmerVideoRef.value.pause()
  }
  activePlayingSegmentId.value = null
  isPreviewingRange.value = false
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
  const video = trimmerVideoRef.value
  if (!video) return

  if (isPreviewingRange.value) {
    video.pause()
    isPreviewingRange.value = false
    return
  }

  isPreviewingRange.value = true
  activePlayingSegmentId.value = null

  // Tạm dừng trước khi set currentTime để tránh xung đột buffer
  video.pause()
  video.currentTime = Math.max(0, trimStart.value)
  video.scrollIntoView({ behavior: 'smooth', block: 'nearest' })

  let started = false
  const startPlay = () => {
    if (started) return
    started = true
    video.removeEventListener('seeked', startPlay)
    video.play().catch(e => console.warn('Lỗi phát preview:', e))
  }

  video.addEventListener('seeked', startPlay, { once: true })
  setTimeout(startPlay, 150)

  const checkStop = () => {
    if (video.currentTime >= trimEnd.value) {
      video.pause()
      isPreviewingRange.value = false
      video.removeEventListener('timeupdate', checkStop)
    }
  }
  video.removeEventListener('timeupdate', checkStop)
  video.addEventListener('timeupdate', checkStop)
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

// =============================
// AI SCENE INSPECTOR LOGIC
// =============================
const modalSceneClip = ref(null)
const inspectingClipId = ref(null)
const batchInspecting = ref(false)

const openSceneModal = (clip) => {
  modalSceneClip.value = clip
}

const inspectSingleClip = async (clip) => {
  if (!clip || !clip.id) return
  inspectingClipId.value = clip.id
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/${clip.id}/inspect/`, {
      method: 'POST'
    })
    
    // Cập nhật reactive dữ liệu mới vào clip
    clip.analyzed_status = 'COMPLETED'
    clip.quality_score = res.quality_score
    clip.hook_scene = res.hook_scene
    clip.scene_metadata = res.scene_metadata
    
    // Mở modal hiển thị ngay kết quả
    modalSceneClip.value = clip
    
    // Đồng bộ lại danh sách
    refreshRaw()
    refreshRawStats()
  } catch (err) {
    alert('Lỗi khi AI soi cảnh video: ' + (err.data?.error || err.message))
  } finally {
    inspectingClipId.value = null
  }
}

// Đếm số lượng video trong danh sách đã chọn (hoặc toàn kho) CHƯA ĐƯỢC SCAN CHỮ
const selectedUnscannedCleanCount = computed(() => {
  const targetVideos = selectedRawIds.value.length > 0
    ? rawVideos.value.filter(v => selectedRawIds.value.includes(v.id))
    : rawVideos.value

  return targetVideos.filter(v => {
    const td = v.scene_metadata?.text_detection
    return !(td && (td.checked_at || td.was_cleaned || td.has_text !== undefined))
  }).length
})

// Đếm số lượng video trong danh sách đã chọn (hoặc toàn kho) CHƯA ĐƯỢC SOI CẢNH
const selectedUnscannedInspectCount = computed(() => {
  const targetVideos = selectedRawIds.value.length > 0
    ? rawVideos.value.filter(v => selectedRawIds.value.includes(v.id))
    : rawVideos.value

  return targetVideos.filter(v => v.analyzed_status !== 'COMPLETED').length
})

const runBatchInspect = async () => {
  if (batchInspecting.value) return
  const isSelected = selectedRawIds.value.length > 0
  const unscanned = selectedUnscannedInspectCount.value
  const totalSelected = isSelected ? selectedRawIds.value.length : rawVideos.value.length

  if (unscanned === 0) {
    alert(`🎉 Toàn bộ ${totalSelected} clip đã chọn đều đã được AI soi cảnh hoàn tất!\nKhông có clip nào cần soi lại.`)
    return
  }

  const confirmMsg = isSelected
    ? `🌟 Bạn đã chọn ${totalSelected} clip (Trong đó có ${unscanned} clip CHƯA SOI CẢNH, ${totalSelected - unscanned} clip đã soi sẽ được tự động bỏ qua).\n\nCho AI chạy ngầm phân tích ${unscanned} clip chưa xử lý này nhé?`
    : `🌟 AI sẽ tìm các clip chưa soi cảnh trong kho để phân tích chạy ngầm.\n\nBạn có muốn bắt đầu không?`

  if (!confirm(confirmMsg)) return

  batchInspecting.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/batch-inspect/`, {
      method: 'POST',
      body: {
        ids: isSelected ? selectedRawIds.value : undefined,
        limit: isSelected ? unscanned : 15
      }
    })
    alert(res.message || '🚀 AI đã bắt đầu quét và soi cảnh ngầm cho các video trong kho!')
    
    setTimeout(() => {
      refreshRaw()
      refreshRawStats()
    }, 5000)
    setTimeout(() => {
      refreshRaw()
      refreshRawStats()
    }, 12000)
  } catch (err) {
    alert('Lỗi khởi chạy AI Soi Cảnh: ' + (err.data?.error || err.message))
  } finally {
    batchInspecting.value = false
  }
}

// =============================
// AI CLEAN TEXT (ĐƯA RA CÁC PHÂN ĐOẠN ĐỀ XUẤT CẮT & CHỜ XÁC NHẬN)
// =============================
const cleaningClipId = ref(null)
const batchCleaningText = ref(false)
const cleanModalData = ref(null)

const aiScanningTrimmer = ref(false)
const aiTimelineSegments = ref([])
const aiSuggestionMessage = ref('')

const aiSelectedCleanCount = computed(() => {
  return aiTimelineSegments.value.filter(s => s.selected).length
})

const aiSelectedTotalDuration = computed(() => {
  const sum = aiTimelineSegments.value
    .filter(s => s.selected)
    .reduce((acc, s) => acc + (s.duration || 0), 0)
  return Number(sum.toFixed(1))
})

const aiScanTrimmerSuggestion = async () => {
  if (!trimmerClip.value || !trimmerClip.value.id) return
  aiScanningTrimmer.value = true
  aiSuggestionMessage.value = ''
  aiTimelineSegments.value = []

  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/${trimmerClip.value.id}/clean-text/`, {
      method: 'POST',
      body: { dry_run: true }
    })
    const resultData = res.result || {}
    if (resultData.status === 'clean') {
      aiSuggestionMessage.value = '🌿 Video này đã 100% sạch chữ, không phát hiện watermark hay text đối thủ!'
      aiTimelineSegments.value = [{
        id: 1,
        start: 0.0,
        end: trimmerClip.value.duration,
        duration: trimmerClip.value.duration,
        percent: 100,
        type: 'clean',
        has_text: false,
        text: '',
        description: 'Video sạch tự nhiên 100%',
        selected: true
      }]
    } else if (resultData.status === 'all_text') {
      aiSuggestionMessage.value = '⚠️ Video bị dính chữ toàn bộ từ đầu đến cuối (' + (resultData.detected_text || 'Watermark toàn màn hình') + '), không có đoạn sạch riêng biệt.'
      aiTimelineSegments.value = [{
        id: 1,
        start: 0.0,
        end: trimmerClip.value.duration,
        duration: trimmerClip.value.duration,
        percent: 100,
        type: 'text',
        has_text: true,
        text: resultData.detected_text,
        description: 'Phủ chữ toàn màn hình',
        selected: false
      }]
    } else if (resultData.segments && resultData.segments.length > 0) {
      aiTimelineSegments.value = resultData.segments
      aiSuggestionMessage.value = resultData.message || 'AI đã phân tách các phân đoạn sạch và dính chữ bên dưới!'

      // Tự động gán mốc start/end theo phân đoạn sạch đầu tiên
      const firstClean = resultData.segments.find(s => s.type === 'clean' && s.selected)
      if (firstClean) {
        trimStart.value = Number(firstClean.start.toFixed(1))
        trimEnd.value = Number(firstClean.end.toFixed(1))
        if (trimmerVideoRef.value) {
          trimmerVideoRef.value.currentTime = trimStart.value
        }
      }
    }
  } catch (err) {
    aiSuggestionMessage.value = 'Lỗi khi AI quét chữ: ' + (err.data?.error || err.message)
  } finally {
    aiScanningTrimmer.value = false
  }
}

const playSegmentPreview = (seg) => {
  const video = trimmerVideoRef.value
  if (!video || !seg) return

  // Nếu đang phát chính đoạn này thì bấm lần 2 sẽ tạm dừng
  if (activePlayingSegmentId.value === seg.id) {
    video.pause()
    activePlayingSegmentId.value = null
    return
  }

  activePlayingSegmentId.value = seg.id
  isPreviewingRange.value = false
  trimStart.value = Number(seg.start.toFixed(1))
  trimEnd.value = Number(seg.end.toFixed(1))

  // 1. Tạm dừng trước khi đặt mốc thời gian để tua mượt mà không xung đột buffer
  video.pause()
  video.currentTime = Math.max(0, seg.start)

  // 2. Tự động cuộn nhẹ video player vào khung nhìn để nhìn thấy ngay
  video.scrollIntoView({ behavior: 'smooth', block: 'nearest' })

  // 3. Đợi seek xong rồi mới phát (hoặc fallback timeout)
  let started = false
  const startPlay = () => {
    if (started) return
    started = true
    video.removeEventListener('seeked', startPlay)
    video.play().catch(e => console.warn('Lỗi phát preview:', e))
  }

  video.addEventListener('seeked', startPlay, { once: true })
  setTimeout(startPlay, 150)

  // 4. Lắng nghe để dừng lại đúng mốc kết thúc của phân đoạn
  const checkStop = () => {
    if (video.currentTime >= seg.end) {
      video.pause()
      activePlayingSegmentId.value = null
      video.removeEventListener('timeupdate', checkStop)
    }
  }
  video.removeEventListener('timeupdate', checkStop)
  video.addEventListener('timeupdate', checkStop)
}

const openTrimmerFromCleanItem = (item) => {
  if (!item) return
  // Tìm clip trong rawVideos hoặc tạo đối tượng clip từ item
  const clip = rawVideos.value.find(v => v.id === item.video_id) || {
    id: item.video_id,
    title: item.title,
    file_url: item.file_url,
    file: item.file_url,
    duration: item.old_duration || item.suggested_duration || 30
  }
  openTrimmer(clip, 'raw')
  if (item.segments && item.segments.length > 0) {
    aiTimelineSegments.value = item.segments
    aiSuggestionMessage.value = item.message || 'AI đã phân tích các phân đoạn sạch và dính chữ bên dưới!'
    const firstClean = item.segments.find(s => s.type === 'clean' && s.selected)
    if (firstClean) {
      trimStart.value = Number(firstClean.start.toFixed(1))
      trimEnd.value = Number(firstClean.end.toFixed(1))
      if (trimmerVideoRef.value) {
        trimmerVideoRef.value.currentTime = trimStart.value
      }
    }
  } else {
    aiScanTrimmerSuggestion()
  }
  cleanModalData.value = null
}

const toggleSegmentSelection = (seg) => {
  seg.selected = !seg.selected
}

const executeMultiSegmentTrim = async () => {
  const selectedSegments = aiTimelineSegments.value.filter(s => s.selected)
  if (!selectedSegments || selectedSegments.length === 0) {
    alert('Vui lòng chọn ít nhất 1 phân đoạn để giữ lại!')
    return
  }

  const cleanIntervals = selectedSegments.map(s => [s.start, s.end])
  const totalDur = selectedSegments.reduce((acc, s) => acc + (s.duration || 0), 0).toFixed(1)

  if (!confirm(`🔥 Bạn có chắc chắn muốn CẮT & GHÉP ${selectedSegments.length} phân đoạn đã chọn (Tổng ${totalDur}s) không?\nCác đoạn thừa và dính chữ sẽ bị loại bỏ hoàn toàn, ghi đè video sạch vào kho!`)) {
    return
  }

  trimLoading.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/${trimmerClip.value.id}/clean-text/`, {
      method: 'POST',
      body: {
        dry_run: false,
        clean_intervals: cleanIntervals
      }
    })
    const r = res.result || {}
    alert(r.message || 'Cắt và làm sạch video thành công!')
    closeTrimmer()
    await refreshRaw()
    await refreshRawStats()
  } catch (err) {
    alert('Lỗi khi cắt ghép video sạch: ' + (err.data?.error || err.message))
  } finally {
    trimLoading.value = false
  }
}

const cleanSingleClipText = async (clip) => {
  if (!clip || !clip.id) return
  // Mở modal Trimmer và AI tự động quét đưa ra các phân đoạn đề xuất cắt ngay!
  openTrimmer(clip, 'raw')
  await aiScanTrimmerSuggestion()
}

const runBatchCleanText = async () => {
  if (batchCleaningText.value) return
  const isSelected = selectedRawIds.value.length > 0
  const unscanned = selectedUnscannedCleanCount.value
  const totalSelected = isSelected ? selectedRawIds.value.length : (rawStats.value?.total ?? rawVideos.value.length)

  // 🛡️ BẢO VỆ: NẾU TẤT CẢ ĐỀU ĐÃ ĐƯỢC QUÉT RỒI THÌ BÁO VÀ BỎ QUA NGAY
  if (unscanned === 0) {
    alert(`🎉 Toàn bộ ${totalSelected} clip đã chọn đều đã được AI quét chữ trước đó!\nKhông có clip mới cần quét. Hệ thống tự động bỏ qua để tiết kiệm tài nguyên và quota API.`)
    return
  }

  const skipped = totalSelected - unscanned
  const confirmMsg = isSelected
    ? `✂️ Bạn đã chọn ${totalSelected} clip.\nTrong đó: ${unscanned} clip CHƯA QUÉT, ${skipped} clip đã quét sẽ được TỰ ĐỘNG BỎ QUA.\n\nBạn có muốn cho AI quét và đưa ra đề xuất cắt cho ${unscanned} clip chưa xử lý này không?`
    : `✂️ AI sẽ quét kho và đưa ra đề xuất cắt cho tối đa 15 clip CHƯA QUÉT (tự động bỏ qua các clip đã quét rồi).\n\nBạn có muốn tiếp tục không?`

  if (!confirm(confirmMsg)) return

  batchCleaningText.value = true
  try {
    const payload = isSelected
      ? { ids: selectedRawIds.value, limit: unscanned, dry_run: true }
      : { limit: 15, dry_run: true }

    const res = await $fetch(`${apiBase}/api/v1/videos/raw/batch-clean-text/`, {
      method: 'POST',
      body: payload
    })

    if (res?.stats?.total === 0) {
      alert(res.message || '🎉 Không có video mới cần quét chữ.')
    } else {
      cleanModalData.value = res
    }
  } catch (err) {
    alert('Lỗi quét đề xuất cắt hàng loạt: ' + (err.data?.error || err.message))
  } finally {
    batchCleaningText.value = false
  }
}

const confirmBatchCleanExecution = async () => {
  if (!cleanModalData.value || !cleanModalData.value.results) return
  const itemsToClean = cleanModalData.value.results
    .filter(r => r.status === 'suggested_cut' && r.clean_intervals && r.clean_intervals.length > 0)

  if (itemsToClean.length === 0) {
    alert('Không có clip nào có phân đoạn sạch để cắt!')
    return
  }

  if (!confirm(`🔥 XÁC NHẬN CẮT ${itemsToClean.length} VIDEO THEO ĐÚNG ĐỀ XUẤT CỦA AI?\nHệ thống sẽ cắt bỏ các đoạn dính chữ và cập nhật video sạch vào kho!`)) {
    return
  }

  batchCleaningText.value = true
  try {
    const payload = {
      confirmed_items: itemsToClean.map(it => ({
        id: it.video_id,
        clean_intervals: it.clean_intervals
      }))
    }
    const res = await $fetch(`${apiBase}/api/v1/videos/raw/batch-clean-text/`, {
      method: 'POST',
      body: payload
    })
    cleanModalData.value = res
    await refreshRaw()
    await refreshRawStats()
    alert('🎉 Đã hoàn tất cắt và làm sạch các video theo đúng xác nhận của bạn!')
  } catch (err) {
    alert('Lỗi khi thực hiện cắt hàng loạt: ' + (err.data?.error || err.message))
  } finally {
    batchCleaningText.value = false
  }
}
</script>
