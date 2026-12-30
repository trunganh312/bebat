<template>
  <div class="max-w-7xl mx-auto space-y-6 pb-16 text-slate-200">
    <!-- HEADER XƯỞNG SẢN XUẤT VIDEO + BỘ CHUYỂN 2 MÀN (2 TABS) -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-5 space-y-4">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div class="flex items-center space-x-2.5">
            <span class="px-2.5 py-1 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 text-xs font-black uppercase tracking-wider">
              🎬 Xưởng Video 3–4s • {{ activeProfile?.name || 'Shop' }}
            </span>
            <span class="text-xs text-slate-400 hidden sm:inline">
              • Cơ chế mới: Cắt sẵn clip <strong>3–4s</strong> chia 3 mục ➔ AI tự viết kịch bản & tự lấy clip ghép hoàn chỉnh
            </span>
          </div>
          <h1 class="text-xl sm:text-2xl font-black text-white mt-1.5">
            Xưởng Sản Xuất Video — {{ activeProfile?.name || 'Shop' }}
          </h1>
        </div>

        <div class="flex flex-wrap items-center gap-2.5">
          <button
            v-if="mainScreen === 'clips'"
            type="button"
            @click="togglePreviewMute"
            class="px-3.5 py-2 rounded-xl text-xs font-bold border transition-all cursor-pointer flex items-center space-x-1.5"
            :class="!previewMuted ? 'bg-teal-500 text-slate-950 border-teal-400 font-black' : 'bg-slate-900 text-slate-300 border-slate-800 hover:border-slate-700'"
          >
            <span>{{ !previewMuted ? '🔊 Âm thanh: BẬT' : '🔇 Âm thanh: TẮT' }}</span>
          </button>

          <button
            type="button"
            @click="refreshAllData"
            class="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-800 text-xs font-bold transition-all cursor-pointer"
          >
            🔄 Làm mới
          </button>
        </div>
      </div>

      <!-- DÒNG SẢN PHẨM THEO CHẤT LIỆU: lọc clip, video thành phẩm và sản phẩm theo dòng (Bạt PVC / Bạt HDPE...) -->
      <div class="flex flex-wrap items-center gap-2 pt-1">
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
          :disabled="lineBusy"
          class="px-3 py-1.5 rounded-lg text-xs font-bold border border-dashed border-slate-700 text-slate-400 hover:text-white hover:border-teal-500 transition-all cursor-pointer disabled:opacity-50"
        >
          + Thêm dòng mới
        </button>
      </div>

      <!-- THANH CHUYỂN 3 TAB KHÉP KÍN: UP VIDEO (3-4S) => AI LÀM VIDEO => SP THÀNH PHẨM & ĐĂNG ĐA KÊNH -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2 border-t border-slate-800/80">
        <!-- TAB 1: UP VIDEO & KHO 3 MỤC CLIP 3-4S -->
        <button
          type="button"
          @click="mainScreen = 'clips'"
          class="p-3.5 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between"
          :class="mainScreen === 'clips'
            ? 'bg-gradient-to-r from-emerald-500/20 to-teal-500/10 border-emerald-500 text-white shadow-lg shadow-emerald-500/10'
            : 'bg-slate-900/70 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'"
        >
          <div class="flex items-center space-x-3">
            <span
              class="w-9 h-9 rounded-xl flex items-center justify-center text-base font-black shrink-0"
              :class="mainScreen === 'clips' ? 'bg-emerald-500 text-slate-950' : 'bg-slate-800 text-slate-400'"
            >
              1
            </span>
            <div>
              <div class="text-xs sm:text-sm font-black uppercase tracking-wide flex items-center space-x-1.5">
                <span>1. Up Video & Kho 3 Mục</span>
              </div>
              <p class="text-[11px] text-slate-400 mt-0.5">
                Tự cắt 3–4s • AI Scan lọc chữ ({{ rawVideos.length }} clip)
              </p>
            </div>
          </div>
          <span class="px-2 py-1 rounded-lg bg-slate-950 border border-emerald-500/30 text-emerald-400 font-mono text-[11px] font-black shrink-0">
            {{ rawVideos.length }} clip
          </span>
        </button>

        <!-- TAB 2: AI TỰ LÀM VIDEO TỪ 3 MỤC CLIP 3-4S -->
        <button
          type="button"
          @click="mainScreen = 'make_video'"
          class="p-3.5 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between"
          :class="mainScreen === 'make_video'
            ? 'bg-gradient-to-r from-teal-500/20 to-emerald-500/10 border-teal-400 text-white shadow-lg shadow-teal-500/10'
            : 'bg-slate-900/70 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'"
        >
          <div class="flex items-center space-x-3">
            <span
              class="w-9 h-9 rounded-xl flex items-center justify-center text-base font-black shrink-0"
              :class="mainScreen === 'make_video' ? 'bg-teal-400 text-slate-950' : 'bg-slate-800 text-slate-400'"
            >
              2
            </span>
            <div>
              <div class="text-xs sm:text-sm font-black uppercase tracking-wide flex items-center space-x-1.5">
                <span>2. AI Tự Làm Video</span>
              </div>
              <p class="text-[11px] text-slate-400 mt-0.5">
                AI tự gen kịch bản & ghép Hook ➔ Trải nghiệm ➔ Chi tiết
              </p>
            </div>
          </div>
          <span class="px-2 py-1 rounded-lg bg-teal-400 text-slate-950 font-black text-[11px] shrink-0">
            🤖 Làm Video
          </span>
        </button>

        <!-- TAB 3: SP THÀNH PHẨM & ĐĂNG ĐA KÊNH -->
        <button
          type="button"
          @click="mainScreen = 'publish_products'"
          class="p-3.5 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between"
          :class="mainScreen === 'publish_products'
            ? 'bg-gradient-to-r from-cyan-500/20 to-teal-500/10 border-cyan-400 text-white shadow-lg shadow-cyan-500/10'
            : 'bg-slate-900/70 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'"
        >
          <div class="flex items-center space-x-3">
            <span
              class="w-9 h-9 rounded-xl flex items-center justify-center text-base font-black shrink-0"
              :class="mainScreen === 'publish_products' ? 'bg-cyan-400 text-slate-950' : 'bg-slate-800 text-slate-400'"
            >
              3
            </span>
            <div>
              <div class="text-xs sm:text-sm font-black uppercase tracking-wide flex items-center space-x-1.5">
                <span>3. SP Thành Phẩm & Đăng Đa Kênh</span>
              </div>
              <p class="text-[11px] text-slate-400 mt-0.5">
                Gắn giỏ hàng & Đăng TikTok • Shopee • Reels • Shorts
              </p>
            </div>
          </div>
          <span class="px-2 py-1 rounded-lg bg-slate-950 border border-cyan-500/40 text-cyan-300 font-mono text-[11px] font-black shrink-0">
            🎬 {{ renderedVideos.length }} SP
          </span>
        </button>
      </div>
    </div>

    <!-- ======================================================================= -->
    <!-- MÀN 1: QUẢN LÝ 3 MỤC CLIP NGẮN (3–4S): HOOK • TRẢI NGHIỆM • CHI TIẾT     -->
    <!-- ======================================================================= -->
    <div v-if="mainScreen === 'clips'" class="space-y-6">
      <!-- 4 THẺ THỐNG KÊ & LỌC NHANH 3 MỤC -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
        <button
          type="button"
          @click="activeBasketFilter = 'ALL'"
          class="p-4 rounded-2xl border text-left transition-all cursor-pointer flex flex-col justify-between"
          :class="activeBasketFilter === 'ALL' ? 'bg-slate-900 border-emerald-500 ring-1 ring-emerald-500/40' : 'bg-slate-950 border-slate-800 hover:border-slate-700'"
        >
          <div class="flex items-center justify-between">
            <span class="text-xs font-black uppercase tracking-wider text-slate-300">📦 Tất Cả 3 Mục</span>
            <span class="text-[11px] px-2 py-0.5 rounded-md bg-slate-800 text-emerald-400 font-mono font-bold">3–4s / clip</span>
          </div>
          <div class="mt-3 flex items-baseline justify-between">
            <span class="text-2xl font-black text-white">{{ rawVideos.length }} <span class="text-xs font-normal text-slate-400">clip</span></span>
            <span class="text-[11px] text-emerald-400 font-semibold">{{ activeBasketFilter === 'ALL' ? '✓ Đang xem cả 3 mục' : 'Bấm xem tất cả' }}</span>
          </div>
        </button>

        <!-- MỤC 1: HOOK -->
        <button
          type="button"
          @click="activeBasketFilter = 'HOOK'"
          class="p-4 rounded-2xl border text-left transition-all cursor-pointer flex flex-col justify-between"
          :class="activeBasketFilter === 'HOOK' ? 'bg-emerald-950/30 border-emerald-500 ring-1 ring-emerald-500/50' : 'bg-slate-950 border-slate-800 hover:border-emerald-500/40'"
        >
          <div class="flex items-center justify-between">
            <span class="text-xs font-black uppercase tracking-wider text-emerald-400">🎯 Mục 1: Hook</span>
            <span class="text-[11px] px-2 py-0.5 rounded-md bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-mono font-bold">Clip 3–4s</span>
          </div>
          <p class="text-[11px] text-slate-400 mt-1">Mở đầu thu hút người xem ngay lập tức</p>
          <div class="mt-2.5 flex items-baseline justify-between">
            <span class="text-2xl font-black text-white">{{ hookClips.length }} <span class="text-xs font-normal text-slate-400">clip</span></span>
            <span class="text-[11px] text-emerald-400 font-semibold">{{ activeBasketFilter === 'HOOK' ? '✓ Đang lọc Mục 1' : 'Xem riêng Mục 1 →' }}</span>
          </div>
        </button>

        <!-- MỤC 2: TRẢI NGHIỆM -->
        <button
          type="button"
          @click="activeBasketFilter = 'EXPERIENCE'"
          class="p-4 rounded-2xl border text-left transition-all cursor-pointer flex flex-col justify-between"
          :class="activeBasketFilter === 'EXPERIENCE' ? 'bg-teal-950/30 border-teal-400 ring-1 ring-teal-400/50' : 'bg-slate-950 border-slate-800 hover:border-teal-500/40'"
        >
          <div class="flex items-center justify-between">
            <span class="text-xs font-black uppercase tracking-wider text-teal-400">✨ Mục 2: Trải Nghiệm</span>
            <span class="text-[11px] px-2 py-0.5 rounded-md bg-teal-500/15 text-teal-300 border border-teal-500/30 font-mono font-bold">Clip 3–4s</span>
          </div>
          <p class="text-[11px] text-slate-400 mt-1">Quay sản phẩm đang sử dụng thực tế</p>
          <div class="mt-2.5 flex items-baseline justify-between">
            <span class="text-2xl font-black text-white">{{ experienceClips.length }} <span class="text-xs font-normal text-slate-400">clip</span></span>
            <span class="text-[11px] text-teal-400 font-semibold">{{ activeBasketFilter === 'EXPERIENCE' ? '✓ Đang lọc Mục 2' : 'Xem riêng Mục 2 →' }}</span>
          </div>
        </button>

        <!-- MỤC 3: CHI TIẾT -->
        <button
          type="button"
          @click="activeBasketFilter = 'DETAIL'"
          class="p-4 rounded-2xl border text-left transition-all cursor-pointer flex flex-col justify-between"
          :class="activeBasketFilter === 'DETAIL' ? 'bg-cyan-950/30 border-cyan-400 ring-1 ring-cyan-400/50' : 'bg-slate-950 border-slate-800 hover:border-cyan-500/40'"
        >
          <div class="flex items-center justify-between">
            <span class="text-xs font-black uppercase tracking-wider text-cyan-400">🔍 Mục 3: Chi Tiết</span>
            <span class="text-[11px] px-2 py-0.5 rounded-md bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 font-mono font-bold">Clip 3–4s</span>
          </div>
          <p class="text-[11px] text-slate-400 mt-1">Cận cảnh chất liệu & tính năng sản phẩm</p>
          <div class="mt-2.5 flex items-baseline justify-between">
            <span class="text-2xl font-black text-white">{{ detailClips.length }} <span class="text-xs font-normal text-slate-400">clip</span></span>
            <span class="text-[11px] text-cyan-400 font-semibold">{{ activeBasketFilter === 'DETAIL' ? '✓ Đang lọc Mục 3' : 'Xem riêng Mục 3 →' }}</span>
          </div>
        </button>
      </div>

      <!-- KHU VỰC NẠP VIDEO LÊN KHO (TỰ ĐỘNG CẮT RA CLIP 3-4 GIÂY & CHIA 3 MỤC) -->
      <div class="bg-slate-950 border border-slate-800 rounded-2xl p-5 space-y-5">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3.5">
          <div>
            <h2 class="text-sm font-black text-white flex items-center space-x-2">
              <span>📥</span>
              <span>Nạp Video Lên Kho (Tự Động Cắt Ra Clip 3–4 Giây & Chia 3 Mục)</span>
            </h2>
            <p class="text-xs text-slate-400 mt-0.5">
              Video dài khi tải lên sẽ được AI tự động cắt thành các clip ngắn <strong>3–4s</strong> và chia đều vào 3 mục: <strong>Hook ➔ Trải nghiệm ➔ Chi tiết</strong> (Xóa bỏ video dài gốc).
            </p>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <input ref="longVideoInput" type="file" multiple accept="video/*" class="hidden" @change="e => handleUpload(e, 'AUTO_SPLIT')" />
            <button
              type="button"
              @click="longVideoInput?.click()"
              :disabled="uploading"
              class="px-4 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black text-xs shadow-md shadow-emerald-500/20 transition-all cursor-pointer flex items-center space-x-1.5 disabled:opacity-50"
            >
              <span v-if="uploading" class="animate-spin">⏳</span>
              <span v-else>⚡</span>
              <span>Up Video Từ Máy ➔ Tự Cắt 3–4s Vào 3 Mục</span>
            </button>

            <button
              type="button"
              @click="mainScreen = 'make_video'"
              class="px-4 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-emerald-400 border border-emerald-500/40 font-black text-xs transition-all cursor-pointer flex items-center space-x-1.5"
            >
              <span>🤖</span>
              <span>Sang Màn 2: Cho AI Làm Video →</span>
            </button>
          </div>
        </div>

        <!-- 3 HỘP UPLOAD RIÊNG CHO TỪNG MỤC + Ô TẢI LINK TIKTOK -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
          <!-- 3 Hộp nạp trực tiếp vào từng mục (7 cols) -->
          <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-3 gap-3">
            <!-- Nạp vào Mục 1: Hook -->
            <div class="bg-slate-900/70 border border-emerald-500/25 rounded-xl p-3.5 flex flex-col justify-between space-y-3">
              <div>
                <div class="flex items-center justify-between">
                  <span class="text-xs font-black text-emerald-400">🎯 1. Hook</span>
                  <span class="text-[10px] font-mono text-slate-400">3–4s/clip</span>
                </div>
                <p class="text-[11px] text-slate-400 mt-1">Nạp clip thẳng vào mục Hook mở đầu</p>
              </div>
              <div class="flex items-center gap-1.5">
                <input ref="hookFileInput" type="file" multiple accept="video/*" class="hidden" @change="e => handleUpload(e, 'HOOK')" />
                <input ref="hookFolderInput" type="file" webkitdirectory directory multiple class="hidden" @change="e => handleUpload(e, 'HOOK')" />
                <button
                  type="button"
                  @click="hookFileInput?.click()"
                  :disabled="uploading"
                  class="flex-1 py-1.5 rounded-lg bg-emerald-500/20 hover:bg-emerald-500 hover:text-slate-950 text-emerald-300 border border-emerald-500/30 text-[11px] font-bold transition-all cursor-pointer"
                >
                  + Chọn File
                </button>
                <button
                  type="button"
                  @click="hookFolderInput?.click()"
                  :disabled="uploading"
                  class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-semibold transition-all cursor-pointer"
                  title="Tải cả thư mục vào mục Hook"
                >
                  📁
                </button>
              </div>
            </div>

            <!-- Nạp vào Mục 2: Trải nghiệm -->
            <div class="bg-slate-900/70 border border-teal-500/25 rounded-xl p-3.5 flex flex-col justify-between space-y-3">
              <div>
                <div class="flex items-center justify-between">
                  <span class="text-xs font-black text-teal-400">✨ 2. Trải Nghiệm</span>
                  <span class="text-[10px] font-mono text-slate-400">3–4s/clip</span>
                </div>
                <p class="text-[11px] text-slate-400 mt-1">Nạp clip thẳng vào mục Trải nghiệm</p>
              </div>
              <div class="flex items-center gap-1.5">
                <input ref="expFileInput" type="file" multiple accept="video/*" class="hidden" @change="e => handleUpload(e, 'EXPERIENCE')" />
                <input ref="expFolderInput" type="file" webkitdirectory directory multiple class="hidden" @change="e => handleUpload(e, 'EXPERIENCE')" />
                <button
                  type="button"
                  @click="expFileInput?.click()"
                  :disabled="uploading"
                  class="flex-1 py-1.5 rounded-lg bg-teal-500/20 hover:bg-teal-400 hover:text-slate-950 text-teal-300 border border-teal-500/30 text-[11px] font-bold transition-all cursor-pointer"
                >
                  + Chọn File
                </button>
                <button
                  type="button"
                  @click="expFolderInput?.click()"
                  :disabled="uploading"
                  class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-semibold transition-all cursor-pointer"
                  title="Tải cả thư mục vào mục Trải nghiệm"
                >
                  📁
                </button>
              </div>
            </div>

            <!-- Nạp vào Mục 3: Chi tiết -->
            <div class="bg-slate-900/70 border border-cyan-500/25 rounded-xl p-3.5 flex flex-col justify-between space-y-3">
              <div>
                <div class="flex items-center justify-between">
                  <span class="text-xs font-black text-cyan-400">🔍 3. Chi Tiết</span>
                  <span class="text-[10px] font-mono text-slate-400">3–4s/clip</span>
                </div>
                <p class="text-[11px] text-slate-400 mt-1">Nạp clip thẳng vào mục Chi tiết</p>
              </div>
              <div class="flex items-center gap-1.5">
                <input ref="detailFileInput" type="file" multiple accept="video/*" class="hidden" @change="e => handleUpload(e, 'DETAIL')" />
                <input ref="detailFolderInput" type="file" webkitdirectory directory multiple class="hidden" @change="e => handleUpload(e, 'DETAIL')" />
                <button
                  type="button"
                  @click="detailFileInput?.click()"
                  :disabled="uploading"
                  class="flex-1 py-1.5 rounded-lg bg-cyan-500/20 hover:bg-cyan-400 hover:text-slate-950 text-cyan-300 border border-cyan-500/30 text-[11px] font-bold transition-all cursor-pointer"
                >
                  + Chọn File
                </button>
                <button
                  type="button"
                  @click="detailFolderInput?.click()"
                  :disabled="uploading"
                  class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-semibold transition-all cursor-pointer"
                  title="Tải cả thư mục vào mục Chi tiết"
                >
                  📁
                </button>
              </div>
            </div>
          </div>

          <!-- Ô Dán Link TikTok Tự Cắt 3–4s Vào 3 Mục (5 cols) -->
          <div class="lg:col-span-5 bg-slate-900/70 border border-slate-800 rounded-xl p-3.5 flex flex-col justify-between space-y-2.5">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-slate-200">🔗 Tải Link TikTok Không Logo ➔ Cắt 3–4s Vào 3 Mục</span>
              <input ref="txtLinkInput" type="file" accept=".txt" class="hidden" @change="handleTxtFileUpload" />
              <button
                type="button"
                @click="txtLinkInput?.click()"
                class="text-[10px] px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 cursor-pointer"
              >
                📄 Chọn file .txt
              </button>
            </div>
            <textarea
              v-model="tiktokUrls"
              rows="2"
              placeholder="Dán 1 hoặc nhiều link TikTok (mỗi dòng 1 link)..."
              class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 font-mono focus:border-emerald-500 focus:outline-none resize-none"
            ></textarea>
            <button
              type="button"
              @click="downloadTikTokAndSplit"
              :disabled="tiktokLoading"
              class="w-full py-2 rounded-lg bg-emerald-500/20 hover:bg-emerald-500 hover:text-slate-950 text-emerald-300 border border-emerald-500/40 text-xs font-black transition-all cursor-pointer flex items-center justify-center space-x-1.5 disabled:opacity-50"
            >
              <span v-if="tiktokLoading" class="animate-spin">⏳</span>
              <span v-else>⬇️</span>
              <span>Tải Link & Tự Cắt 3–4s Chia Vào 3 Mục</span>
            </button>
          </div>
        </div>

        <!-- Thông báo trạng thái -->
        <div
          v-if="statusBanner"
          class="p-3 rounded-xl text-xs font-bold border flex items-center justify-between"
          :class="statusBanner.startsWith('❌') ? 'bg-rose-500/10 text-rose-300 border-rose-500/30' : 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'"
        >
          <span>{{ statusBanner }}</span>
          <button type="button" @click="statusBanner = ''" class="text-slate-400 hover:text-white ml-2 cursor-pointer">✕</button>
        </div>
      </div>

      <!-- THANH AI SCAN CẢNH BÁO DÍNH CHỮ & RÀ SOÁT XÓA NHANH -->
      <div class="bg-slate-950 border rounded-2xl p-4 space-y-3" :class="hasTextClipsCount > 0 ? 'border-rose-500/50 bg-gradient-to-r from-rose-950/25 via-slate-950 to-slate-950' : 'border-slate-800'">
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          <div class="flex items-start sm:items-center space-x-3">
            <span
              class="w-10 h-10 rounded-xl flex items-center justify-center text-lg shrink-0 border"
              :class="hasTextClipsCount > 0 ? 'bg-rose-500/20 border-rose-500/40 text-rose-300' : 'bg-emerald-500/15 border-emerald-500/30 text-emerald-400'"
            >
              {{ hasTextClipsCount > 0 ? '⚠️' : '🛡️' }}
            </span>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <h3 class="text-xs sm:text-sm font-black uppercase tracking-wide" :class="hasTextClipsCount > 0 ? 'text-rose-300' : 'text-emerald-400'">
                  {{ hasTextClipsCount > 0 ? `⚠️ Cảnh Báo: Phát Hiện ${hasTextClipsCount} Clip Nhỏ Bị Dính Chữ / Logo!` : '✅ Toàn Bộ Clip 3–4s Đều Sạch Chữ!' }}
                </h3>
                <span v-if="unscannedClipsCount > 0" class="px-2 py-0.5 rounded bg-amber-500/20 border border-amber-500/40 text-amber-300 text-[10px] font-bold">
                  {{ unscannedClipsCount }} clip chưa quét
                </span>
              </div>
              <p class="text-[11px] text-slate-400 mt-0.5">
                AI tự động soi từng clip 3–4s để phát hiện phụ đề cũ, số điện thoại, logo CapCut đè trên hình. Bạn có thể lọc xem riêng các clip dính chữ để rà soát và xóa sạch!
              </p>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <button
              type="button"
              @click="scanAllClipsText(true)"
              :disabled="scanningTextLoading"
              class="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-teal-300 border border-teal-500/40 text-xs font-black transition-all cursor-pointer flex items-center space-x-1.5 disabled:opacity-50"
            >
              <span v-if="scanningTextLoading" class="animate-spin">⏳</span>
              <span v-else>🔍</span>
              <span>{{ scanningTextLoading ? 'AI Đang Quét Chữ...' : 'AI Quét Lại Chữ Toàn Kho' }}</span>
            </button>

            <button
              v-if="hasTextClipsCount > 0"
              type="button"
              @click="selectAllHasTextClips"
              class="px-3.5 py-2 rounded-xl bg-amber-500/20 hover:bg-amber-500 hover:text-slate-950 text-amber-300 border border-amber-500/40 text-xs font-black transition-all cursor-pointer"
            >
              ☑️ Chọn Hết {{ hasTextClipsCount }} Clip Dính Chữ
            </button>

            <button
              v-if="hasTextClipsCount > 0"
              type="button"
              @click="deleteAllHasTextClips"
              :disabled="deletingTextLoading"
              class="px-4 py-2 rounded-xl bg-rose-500 hover:bg-rose-400 text-white font-black text-xs shadow-lg shadow-rose-500/25 transition-all cursor-pointer flex items-center space-x-1.5 disabled:opacity-50"
            >
              <span v-if="deletingTextLoading" class="animate-spin">⏳</span>
              <span v-else>🗑️</span>
              <span>Xóa Sạch {{ hasTextClipsCount }} Clip Dính Chữ</span>
            </button>
          </div>
        </div>

        <!-- BỘ LỌC TRẠNG THÁI CHỮ + TÌM KIẾM -->
        <div class="pt-3 border-t border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div class="flex flex-wrap items-center gap-2">
            <label class="flex items-center space-x-2 text-xs font-bold text-slate-300 cursor-pointer select-none mr-2">
              <input
                type="checkbox"
                :checked="isAllSelected"
                @change="toggleSelectAll"
                class="w-4 h-4 accent-emerald-500 rounded cursor-pointer"
              />
              <span>Chọn tất cả ({{ displayedVideos.length }})</span>
            </label>

            <!-- 3 Nút lọc theo trạng thái dính chữ -->
            <button
              type="button"
              @click="textFilterMode = 'ALL'"
              class="px-3 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer"
              :class="textFilterMode === 'ALL' ? 'bg-slate-800 text-white border-emerald-500' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
            >
              📦 Tất Cả ({{ rawVideos.length }})
            </button>

            <button
              type="button"
              @click="textFilterMode = 'HAS_TEXT'"
              class="px-3 py-1.5 rounded-xl text-xs font-black border transition-all cursor-pointer flex items-center space-x-1"
              :class="textFilterMode === 'HAS_TEXT' ? 'bg-rose-500 text-white border-rose-400 shadow-md shadow-rose-500/20' : 'bg-rose-950/30 text-rose-300 border-rose-500/40 hover:bg-rose-500/20'"
            >
              <span>⚠️ Chỉ Xem Clip Dính Chữ ({{ hasTextClipsCount }})</span>
            </button>

            <button
              type="button"
              @click="textFilterMode = 'CLEAN'"
              class="px-3 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer"
              :class="textFilterMode === 'CLEAN' ? 'bg-emerald-500 text-slate-950 border-emerald-400 font-black' : 'bg-emerald-950/20 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/20'"
            >
              ✅ Chỉ Xem Clip Sạch ({{ cleanClipsCount }})
            </button>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <div class="relative">
              <input
                v-model="searchQuery"
                type="text"
                placeholder="🔍 Tìm nhanh clip..."
                class="px-3 py-1.5 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500 w-44 sm:w-56"
              />
              <button
                v-if="searchQuery"
                type="button"
                @click="searchQuery = ''"
                class="absolute right-2.5 top-1.5 text-slate-400 hover:text-white text-xs cursor-pointer"
              >
                ✕
              </button>
            </div>

            <button
              v-if="selectedIds.length > 0"
              type="button"
              @click="bulkDeleteSelected"
              class="px-3.5 py-1.5 rounded-xl bg-rose-500 hover:bg-rose-400 text-white text-xs font-black transition-all cursor-pointer shadow-md shadow-rose-500/20"
            >
              🗑️ Xóa {{ selectedIds.length }} clip đã chọn
            </button>

            <button
              type="button"
              @click="quickRebalance3Baskets"
              :disabled="splittingLoading"
              class="px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-teal-300 border border-teal-500/30 text-xs font-bold transition-all cursor-pointer"
            >
              ⚖️ Cân Bằng Đều 3 Mục
            </button>
          </div>
        </div>
      </div>

      <!-- DANH SÁCH CLIP CHIA TÁCH RÕ RÀNG THEO 3 MỤC -->
      <div v-if="rawVideos.length === 0" class="bg-slate-950 border border-dashed border-slate-800 rounded-2xl p-14 text-center space-y-3">
        <span class="text-4xl block">🎬</span>
        <p class="text-sm font-bold text-slate-300">Kho clip 3–4s hiện đang trống</p>
        <p class="text-xs text-slate-500">Hãy tải video từ máy hoặc dán link TikTok ở trên để hệ thống tự cắt thành các clip 3–4s vào 3 mục nhé!</p>
      </div>

      <div v-else class="space-y-8">
        <div
          v-for="section in visibleBasketSections"
          :key="section.key"
          class="bg-slate-950 border rounded-2xl p-5 space-y-4"
          :class="section.borderClass"
        >
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-800/80">
            <div class="flex items-center space-x-3">
              <span class="px-3 py-1 rounded-xl text-xs font-black uppercase tracking-wider border" :class="section.badgeClass">
                {{ section.icon }} {{ section.title }}
              </span>
              <span class="text-xs font-bold text-white">{{ section.items.length }} clip (3–4s / clip)</span>
              <span class="text-xs text-slate-400 hidden md:inline">— {{ section.subtitle }}</span>
            </div>

            <button
              type="button"
              @click="selectSectionClips(section.items)"
              class="px-3 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 text-[11px] font-semibold cursor-pointer w-fit"
            >
              ✓ Chọn cả mục này ({{ section.items.length }})
            </button>
          </div>

          <div v-if="section.items.length > 0" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-3.5">
            <div
              v-for="vid in section.items"
              :key="vid.id"
              class="border rounded-xl overflow-hidden flex flex-col justify-between transition-all group"
              :class="[
                isClipHasText(vid)
                  ? 'bg-rose-950/25 border-rose-500 ring-2 ring-rose-500/40 shadow-lg shadow-rose-500/10'
                  : (selectedIds.includes(vid.id) ? 'bg-slate-900/90 border-emerald-500 ring-2 ring-emerald-500/40' : 'bg-slate-900/90 border-slate-800 hover:border-slate-700')
              ]"
            >
              <div class="aspect-[9/16] bg-black relative overflow-hidden">
                <!-- Chỉ tạo thẻ video khi thẻ hiện trên màn hình (tránh tải hàng trăm video cùng lúc làm treo trang) -->
                <div v-lazy-load="() => markClipLoaded(vid.id)" class="w-full h-full">
                  <video
                    v-if="loadedClipIds.has(vid.id)"
                    :src="formatVideoUrl(vid.file_url || vid.file)"
                    :muted="previewMuted"
                    preload="metadata"
                    playsinline
                    loop
                    class="w-full h-full object-cover cursor-pointer"
                    @mouseenter="onVideoHoverPlay($event)"
                    @mouseleave="onVideoHoverPause($event)"
                    @click="previewRawModal = vid"
                  ></video>
                  <div v-else class="w-full h-full flex items-center justify-center bg-slate-900 text-slate-600 text-2xl cursor-pointer" @click="previewRawModal = vid">▶</div>
                </div>

                <!-- Góc trên trái: Checkbox + Nhãn Mục -->
                <div class="absolute top-2 left-2 z-10 flex items-center space-x-1.5">
                  <input
                    type="checkbox"
                    :checked="selectedIds.includes(vid.id)"
                    @change="toggleSelect(vid.id)"
                    class="w-4 h-4 accent-emerald-500 rounded cursor-pointer shadow"
                  />
                  <span class="px-1.5 py-0.5 rounded bg-slate-950/85 border border-slate-700 text-[10px] font-bold text-slate-200">
                    {{ section.shortLabel }}
                  </span>
                </div>

                <!-- Góc trên phải: Thời lượng -->
                <span class="absolute top-2 right-2 px-2 py-0.5 rounded-md bg-slate-950/90 border border-emerald-500/40 text-[10px] font-mono font-black text-emerald-400">
                  ⏱️ {{ vid.duration ? vid.duration.toFixed(1) + 's' : '3.6s' }}
                </span>

                <!-- BADGE CẢNH BÁO DÍNH CHỮ NỔI BẬT TRÊN VIDEO -->
                <div class="absolute bottom-2 left-2 right-16 z-10">
                  <span
                    v-if="isClipHasText(vid)"
                    class="inline-flex items-center space-x-1 px-2 py-1 rounded-lg bg-rose-600/95 text-white border border-rose-300 text-[10px] font-black shadow-lg"
                  >
                    <span>⚠️ DÍNH CHỮ</span>
                  </span>
                  <span
                    v-else-if="isClipClean(vid)"
                    class="inline-flex items-center space-x-1 px-2 py-0.5 rounded-md bg-slate-950/85 text-emerald-400 border border-emerald-500/40 text-[10px] font-bold"
                  >
                    <span>✅ Sạch chữ</span>
                  </span>
                </div>

                <!-- Nút Cắt & Xóa góc dưới phải -->
                <div class="absolute bottom-2 right-2 z-10 flex items-center space-x-1">
                  <button
                    type="button"
                    @click.stop="openTrimmerFromFactory(vid, 'raw')"
                    class="p-1.5 rounded-lg bg-slate-950/85 hover:bg-emerald-500 hover:text-slate-950 text-slate-200 border border-slate-700 text-[10px] font-bold transition-all cursor-pointer"
                    title="Cắt chỉnh lại clip này"
                  >
                    ✂️
                  </button>
                  <button
                    type="button"
                    @click.stop="deleteSingleClip(vid)"
                    class="p-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white border border-rose-400 text-[10px] font-bold transition-all cursor-pointer shadow"
                    title="Xóa ngay clip này"
                  >
                    🗑️
                  </button>
                </div>
              </div>

              <!-- THÔNG TIN & CẢNH BÁO DÍNH CHỮ DƯỚI CHÂN THẺ -->
              <div class="p-2.5 space-y-2 bg-slate-950">
                <!-- Hộp cảnh báo đỏ nếu clip dính chữ -->
                <div
                  v-if="isClipHasText(vid)"
                  class="p-2 rounded-lg bg-rose-500/15 border border-rose-500/40 space-y-1.5"
                >
                  <div class="text-[10px] font-black text-rose-300 leading-snug">
                    {{ getClipTextDetails(vid) }}
                  </div>
                  <div class="grid grid-cols-2 gap-1">
                    <button
                      type="button"
                      @click="deleteSingleClip(vid, true)"
                      class="py-1 rounded bg-rose-500 hover:bg-rose-400 text-white text-[10px] font-black transition-all cursor-pointer text-center"
                    >
                      🗑️ Xóa ngay
                    </button>
                    <button
                      type="button"
                      @click="toggleClipTextFlag(vid, false)"
                      class="py-1 rounded bg-slate-900 hover:bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-[10px] font-bold transition-all cursor-pointer text-center"
                      title="Xác nhận clip này sạch chữ để giữ lại"
                    >
                      ✅ Giữ lại
                    </button>
                  </div>
                </div>

                <!-- Nếu clip sạch chữ: hiển thị nút nhỏ cho phép đánh dấu dính chữ nếu muốn -->
                <div v-else class="flex items-center justify-between gap-1">
                  <p class="text-[11px] font-bold text-slate-200 line-clamp-1 flex-1" :title="vid.title">
                    {{ cleanClipTitle(vid.title) }}
                  </p>
                  <button
                    type="button"
                    @click="toggleClipTextFlag(vid, true)"
                    class="px-1.5 py-0.5 rounded bg-slate-900 hover:bg-rose-500/20 text-slate-400 hover:text-rose-300 border border-slate-800 text-[9px] font-semibold cursor-pointer shrink-0"
                    title="Đánh dấu clip này bị dính chữ"
                  >
                    ⚠️ Báo chữ
                  </button>
                </div>

                <div class="grid grid-cols-3 gap-1 pt-0.5">
                  <button
                    type="button"
                    @click="changeClipBasket(vid, 'HOOK')"
                    class="py-1 rounded text-[9px] font-bold border transition-all cursor-pointer text-center"
                    :class="vid.basket_type === 'HOOK' ? 'bg-emerald-500 text-slate-950 border-emerald-400 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white'"
                  >
                    Hook
                  </button>
                  <button
                    type="button"
                    @click="changeClipBasket(vid, 'EXPERIENCE')"
                    class="py-1 rounded text-[9px] font-bold border transition-all cursor-pointer text-center"
                    :class="vid.basket_type === 'EXPERIENCE' ? 'bg-teal-400 text-slate-950 border-teal-300 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white'"
                  >
                    Trải nghiệm
                  </button>
                  <button
                    type="button"
                    @click="changeClipBasket(vid, 'DETAIL')"
                    class="py-1 rounded text-[9px] font-bold border transition-all cursor-pointer text-center"
                    :class="vid.basket_type === 'DETAIL' ? 'bg-cyan-400 text-slate-950 border-cyan-300 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white'"
                  >
                    Chi tiết
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div v-else class="p-8 text-center text-xs text-slate-500 border border-dashed border-slate-800 rounded-xl">
            Chưa có clip nào trong {{ section.title }}. Hãy tải video lên ở phía trên nhé!
          </div>
        </div>
      </div>
    </div>

    <!-- ======================================================================= -->
    <!-- MÀN 2: ĐOẠN LÀM VIDEO ĐƠN GIẢN (AI TỰ LẤY CLIP 3–4S TỪ 3 MỤC GHÉP LUÔN) -->
    <!-- ======================================================================= -->
    <div v-else-if="mainScreen === 'make_video'" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- CỘT TRÁI (2 COLS): CỖ MÁY AI TỰ ĐỘNG LÀM VIDEO TỪ 3 MỤC CLIP 3–4S -->
      <div class="lg:col-span-2 space-y-6">
        <div class="bg-gradient-to-r from-emerald-950/40 via-slate-950 to-slate-950 border border-emerald-500/30 p-6 rounded-2xl shadow-xl space-y-6">
          <!-- TIÊU ĐỀ KHỐI LÀM VIDEO -->
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div class="flex items-center space-x-2 text-emerald-400 font-black text-sm sm:text-base">
              <span class="text-xl">🤖</span>
              <span class="tracking-wide uppercase">Cỗ Máy AI Tự Động Làm Video Hàng Loạt — {{ activeProfile?.name || 'Shop' }}</span>
            </div>
            <span class="text-[11px] bg-emerald-500/20 text-emerald-300 font-bold px-3 py-1 rounded-full border border-emerald-500/30 w-fit">
              ⚡ Tự động lấy clip 3–4s từ 3 mục
            </span>
          </div>

          <!-- SƠ ĐỒ TÓM TẮT CƠ CHẾ LÀM VIDEO MỚI (5 BƯỚC KHÉP KÍN) -->
          <div class="bg-slate-950/90 border border-emerald-500/25 rounded-xl p-4 space-y-3">
            <div class="flex items-center justify-between text-xs">
              <span class="font-black text-emerald-400 uppercase tracking-wide">⚙️ Cơ Chế Làm Video Bây Giờ Hoạt Động Như Thế Nào?</span>
              <button
                type="button"
                @click="mainScreen = 'clips'"
                class="text-[11px] text-emerald-400 hover:underline font-semibold cursor-pointer"
              >
                + Nạp thêm clip ở Tab 1 →
              </button>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-5 gap-2 text-[11px]">
              <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-800">
                <span class="text-emerald-400 font-black block">Bước 1: Kho 3–4s</span>
                <span class="text-slate-400 text-[10px]">AI chỉ lấy các clip 3–4s sạch chữ từ 3 mục.</span>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-800">
                <span class="text-teal-400 font-black block">Bước 2: Viết Kịch Bản</span>
                <span class="text-slate-400 text-[10px]">AI tự viết lời thoại bán hàng khớp độ dài.</span>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-800">
                <span class="text-cyan-400 font-black block">Bước 3: Đọc Voice AI</span>
                <span class="text-slate-400 text-[10px]">Sinh giọng đọc TTS & tính số clip cần ghép.</span>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-800">
                <span class="text-emerald-300 font-black block">Bước 4: Ghép 3 Mục</span>
                <span class="text-slate-400 text-[10px]">Mở đầu Hook ➔ Giữa Trải nghiệm ➔ Cuối Chi tiết.</span>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-900/90 border border-slate-800">
                <span class="text-cyan-300 font-black block">Bước 5: Đóng Gói SP</span>
                <span class="text-slate-400 text-[10px]">Đóng Sub Karaoke + tạo 4 Caption ➔ Sang Tab 3 đăng.</span>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs pt-1">
              <div class="p-3 rounded-xl bg-emerald-950/25 border border-emerald-500/30 flex items-center justify-between">
                <div>
                  <span class="font-black text-emerald-400 block">🎯 1. Hook (Mở đầu)</span>
                  <span class="text-[10px] text-slate-400">AI bốc mở đầu thu hút (0–4s)</span>
                </div>
                <span class="px-2.5 py-1 rounded-lg bg-emerald-500/20 text-emerald-300 font-mono font-black">{{ hookClips.length }} clip</span>
              </div>
              <div class="p-3 rounded-xl bg-teal-950/25 border border-teal-500/30 flex items-center justify-between">
                <div>
                  <span class="font-black text-teal-400 block">✨ 2. Trải nghiệm (Giữa)</span>
                  <span class="text-[10px] text-slate-400">AI ghép phần thân video</span>
                </div>
                <span class="px-2.5 py-1 rounded-lg bg-teal-500/20 text-teal-300 font-mono font-black">{{ experienceClips.length }} clip</span>
              </div>
              <div class="p-3 rounded-xl bg-cyan-950/25 border border-cyan-500/30 flex items-center justify-between">
                <div>
                  <span class="font-black text-cyan-400 block">🔍 3. Chi tiết (Cuối)</span>
                  <span class="text-[10px] text-slate-400">AI ghép cận cảnh & chốt đơn</span>
                </div>
                <span class="px-2.5 py-1 rounded-lg bg-cyan-500/20 text-cyan-300 font-mono font-black">{{ detailClips.length }} clip</span>
              </div>
            </div>
          </div>

          <!-- HÀNG 1: SỐ LƯỢNG VIDEO & THỜI LƯỢNG MỖI VIDEO -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- 1. Số lượng video cần làm -->
            <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2.5">
              <div class="flex items-center justify-between">
                <label class="text-xs font-bold text-slate-200">
                  <span class="text-emerald-400 mr-1">1.</span> Số lượng video AI cần làm:
                </label>
                <span class="text-xs font-black text-emerald-400">{{ flowVideoCount }} video</span>
              </div>
              <div class="flex items-center space-x-2">
                <button
                  v-for="cnt in [1, 3, 5, 10, 20]"
                  :key="cnt"
                  type="button"
                  @click="flowVideoCount = cnt"
                  class="flex-1 py-2 rounded-lg text-xs font-bold border transition-all cursor-pointer"
                  :class="flowVideoCount === cnt ? 'bg-emerald-500/20 border-emerald-500 text-emerald-300' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'"
                >
                  {{ cnt }}
                </button>
              </div>
              <input
                type="number"
                v-model.number="flowVideoCount"
                min="1"
                max="50"
                class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2 text-xs text-slate-200"
                placeholder="Hoặc tự nhập số video..."
              />
            </div>

            <!-- 2. Thời lượng mỗi video -->
            <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2.5">
              <div class="flex items-center justify-between">
                <label class="text-xs font-bold text-slate-200">
                  <span class="text-emerald-400 mr-1">2.</span> Thời lượng mỗi video:
                </label>
                <span class="text-xs font-black text-teal-400">{{ flowDuration }} giây</span>
              </div>
              <div class="flex items-center space-x-2">
                <button
                  v-for="d in [15, 25, 30, 40, 60]"
                  :key="d"
                  type="button"
                  @click="flowDuration = d"
                  class="flex-1 py-2 rounded-lg text-xs font-bold border transition-all cursor-pointer"
                  :class="flowDuration === d ? 'bg-teal-500/20 border-teal-400 text-teal-300' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'"
                >
                  {{ d }}s
                </button>
              </div>
              <p class="text-[11px] text-slate-400 leading-relaxed pt-1">
                ⏱️ AI tự động viết kịch bản vừa khít <strong>{{ flowDuration }}s</strong> và ghép khoảng <strong>{{ Math.max(4, Math.round(flowDuration / 3.5)) }} clip (3–4s)</strong> từ 3 mục.
              </p>
            </div>
          </div>

          <!-- HÀNG 2: CHỦ ĐỀ / KỊCH BẢN (ĐỂ TRỐNG AI TỰ NGHĨ HOẶC NHẬP TÙY Ý) -->
          <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-3">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <label class="text-xs font-bold text-slate-200">
                <span class="text-emerald-400 mr-1">3.</span> Chủ đề / Kịch bản cho AI làm video:
              </label>

              <div class="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  @click="aiGenerateFlowKeywords"
                  :disabled="isGeneratingKeywords"
                  class="text-[11px] text-slate-950 bg-gradient-to-r from-emerald-400 to-teal-300 hover:from-emerald-300 hover:to-teal-200 px-3 py-1 rounded-lg font-black shadow-md shadow-emerald-500/20 transition-all flex items-center space-x-1 cursor-pointer disabled:opacity-50"
                >
                  <span v-if="isGeneratingKeywords" class="animate-spin">⏳</span>
                  <span v-else>✨</span>
                  <span>{{ isGeneratingKeywords ? 'Đang tạo...' : `AI Tự Nghĩ ${flowVideoCount} Chủ Đề` }}</span>
                </button>

                <button
                  type="button"
                  @click="fillRandomPresetKeywords"
                  class="text-[11px] text-teal-300 hover:text-teal-200 bg-teal-500/15 hover:bg-teal-500/25 px-2.5 py-1 rounded-lg border border-teal-500/30 transition-all font-semibold cursor-pointer"
                >
                  🎲 Bốc {{ flowVideoCount }} Mẫu
                </button>

                <button
                  v-if="flowKeywordsList"
                  type="button"
                  @click="flowKeywordsList = ''"
                  class="text-[11px] text-slate-400 hover:text-rose-400 px-2 py-1 bg-slate-900 border border-slate-800 rounded-lg cursor-pointer"
                >
                  ✕ Để Trống (Cho AI Tự Nghĩ)
                </button>
              </div>
            </div>

            <div class="relative">
              <textarea
                v-model="flowKeywordsList"
                rows="4"
                class="w-full bg-slate-900 border border-slate-800 rounded-lg p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none leading-relaxed resize-none"
                placeholder="Để trống ô này nếu muốn AI tự động nghĩ chủ đề & kịch bản 100%!&#10;Hoặc nhập mỗi dòng 1 chủ đề / nội dung bạn muốn làm..."
              ></textarea>
              <span
                v-if="flowKeywordsList"
                class="absolute bottom-2 right-2 text-[10px] text-emerald-400 font-mono bg-slate-950/80 px-2 py-0.5 rounded border border-emerald-500/30 font-bold"
              >
                {{ parsedKeywordsCount }} chủ đề
              </span>
            </div>

            <div
              v-if="!flowKeywordsList.trim()"
              class="p-2.5 bg-emerald-500/10 border border-emerald-500/30 rounded-lg flex items-center space-x-2 text-[11px] text-emerald-300"
            >
              <span class="text-base shrink-0">🤖</span>
              <span>
                <strong>Tự động 100%:</strong> Để trống ô này, AI sẽ tự nghĩ kịch bản bán hàng cho <strong>{{ activeProfile?.name || 'Shop' }}</strong>, tự lồng tiếng và ghép clip 3–4s theo thứ tự <strong>Hook ➔ Trải nghiệm ➔ Chi tiết</strong>!
              </span>
            </div>

            <!-- Gợi ý chủ đề bấm 1-click -->
            <div class="flex flex-wrap items-center gap-1.5 pt-0.5">
              <span class="text-[10px] text-slate-400 font-semibold">Gợi ý nhanh:</span>
              <button
                v-for="kw in getSampleKeywordsForShop().slice(0, 4)"
                :key="kw"
                type="button"
                @click="addKeywordToFlow(kw)"
                class="text-[10px] bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-emerald-500/50 text-slate-300 px-2 py-0.5 rounded transition-all cursor-pointer"
              >
                + {{ kw }}
              </button>
            </div>
          </div>

          <!-- HÀNG 3: GIỌNG ĐỌC THUYẾT MINH & HIỂU ỨNG TRÊN VIDEO -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-slate-950/90 border border-slate-800 p-4 rounded-xl text-xs">
            <div>
              <label class="block text-[11px] font-bold text-slate-300 mb-1.5">🎙️ Giọng Đọc Thuyết Minh AI:</label>
              <select v-model="cookVoice" class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none">
                <option v-for="v in voices" :key="v.id" :value="v.id">
                  {{ v.gender === 'female' ? '👩' : (v.gender === 'male' ? '👨' : '🎙️') }} {{ v.name }} [{{ v.badge || v.region }}]
                </option>
              </select>
            </div>

            <div>
              <label class="block text-[11px] font-bold text-slate-300 mb-1.5">⚡ Tốc Độ Đọc Giọng Nói:</label>
              <select v-model.number="flowVoiceSpeed" class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none">
                <option :value="1.0">1.0x (Tự nhiên bình thường)</option>
                <option :value="1.15">1.15x (Chuẩn TikTok giữ chân)</option>
                <option :value="1.25">1.25x (Nhanh, dồn dập, cuốn)</option>
              </select>
            </div>
          </div>

          <!-- HÀNG 4: TÙY CHỌN HOOK BANNER & PHỤ ĐỀ KARAOKE -->
          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div class="p-3 bg-slate-950/90 rounded-xl border border-teal-500/30 flex items-center justify-between">
              <div class="pr-2">
                <span class="text-xs font-bold text-white block">🛡️ AI Lọc Tránh Chữ</span>
                <span class="text-[10px] text-slate-400">Tự bỏ qua {{ hasTextClipsCount }} clip dính chữ</span>
              </div>
              <label class="relative inline-flex items-center cursor-pointer shrink-0">
                <input type="checkbox" v-model="flowAvoidText" class="sr-only peer" />
                <div class="w-10 h-5 bg-slate-800 rounded-full peer peer-checked:after:translate-x-full after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-teal-500"></div>
              </label>
            </div>

            <div class="p-3 bg-slate-950/90 rounded-xl border border-pink-500/30 space-y-1">
              <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-white">🖼️ Tạo Ảnh Bìa (khung hình thật)</span>
                <label class="relative inline-flex items-center cursor-pointer shrink-0">
                  <input type="checkbox" v-model="flowEnableCover" class="sr-only peer" />
                  <div class="w-10 h-5 bg-slate-800 rounded-full peer peer-checked:after:translate-x-full after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-pink-500"></div>
                </label>
              </div>
              <p class="text-[10px] text-slate-400 leading-snug">Tự chọn khung hình đẹp nhất của video, dựng theo mẫu thương hiệu của shop để lưới TikTok đồng bộ. Dùng làm ảnh bìa khi đăng.</p>
              <NuxtLink to="/profiles" class="text-[10px] text-pink-300 hover:text-pink-200 underline">⚙️ Chỉnh kiểu ảnh bìa (màu, font, cỡ chữ...) ở Cấu Hình Shop →</NuxtLink>
            </div>

<div class="p-3 bg-slate-950/90 rounded-xl border border-cyan-500/30 space-y-1.5">
              <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-white">📝 Phụ Đề Karaoke</span>
                <label class="relative inline-flex items-center cursor-pointer shrink-0">
                  <input type="checkbox" v-model="flowEnableSub" class="sr-only peer" />
                  <div class="w-10 h-5 bg-slate-800 rounded-full peer peer-checked:after:translate-x-full after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-cyan-500"></div>
                </label>
              </div>
              <div v-if="flowEnableSub" class="pt-1 border-t border-slate-800">
                <select v-model="flowSubStyle" class="w-full bg-slate-900 border border-slate-800 rounded p-1 text-[10px] text-slate-200">
                  <option value="karaoke_yellow">🔥 Chữ Trắng Nảy Vàng</option>
                  <option value="box_yellow">💛 Hộp Vàng Mờ</option>
                  <option value="box_white">🤍 Hộp Trắng Mờ</option>
                </select>
              </div>
            </div>
          </div>

          <!-- NÚT BẤM DUY NHẤT: BẮT ĐẦU CHO AI TỰ LÀM VIDEO -->
          <button
            type="button"
            @click="startSimpleAiVideoProduction"
            :disabled="flowLoading || rawVideos.length === 0"
            class="w-full py-4 bg-gradient-to-r from-emerald-500 via-teal-400 to-emerald-500 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black rounded-xl text-sm shadow-xl shadow-emerald-500/25 transition-all flex items-center justify-center space-x-2 cursor-pointer disabled:opacity-50"
          >
            <span v-if="flowLoading" class="animate-spin text-lg">⏳</span>
            <span v-else class="text-lg">🚀</span>
            <span class="tracking-wide uppercase">
              BẮT ĐẦU CHO AI TỰ LÀM {{ flowVideoCount }} VIDEO ({{ flowDuration }}s) — GHÉP HOOK ➔ TRẢI NGHIỆM ➔ CHI TIẾT
            </span>
          </button>

          <!-- THÔNG BÁO TIẾN ĐỘ TRỰC TIẾP -->
          <div
            v-if="productionBanner"
            class="p-3.5 rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-xs text-emerald-300 font-bold flex flex-wrap items-center justify-between gap-2"
          >
            <span>{{ productionBanner }}</span>
            <div class="flex items-center space-x-2">
              <button
                type="button"
                @click="mainScreen = 'publish_products'"
                class="px-3 py-1 rounded-lg bg-cyan-400 text-slate-950 font-black text-[11px] cursor-pointer"
              >
                Sang Tab 3: SP Đăng Đa Kênh →
              </button>
              <NuxtLink to="/tasks" class="px-3 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[11px] no-underline">
                Xem Tiến Độ ↗
              </NuxtLink>
            </div>
          </div>
        </div>
      </div>

      <!-- CỘT PHẢI (1 COL): XEM TRƯỚC VIDEO THÀNH PHẨM MỚI NHẤT -->
      <div class="bg-slate-950 border border-slate-800 p-6 rounded-2xl flex flex-col justify-between space-y-4">
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="text-sm font-black text-white uppercase tracking-wider">🎬 Video Thành Phẩm Mới Nhất</h3>
            <button
              type="button"
              @click="mainScreen = 'publish_products'"
              class="text-[11px] text-cyan-400 hover:underline font-black cursor-pointer"
            >
              Mở Tab 3 ({{ renderedVideos.length }} SP) →
            </button>
          </div>

          <div v-if="remixResult" class="space-y-4">
            <div class="aspect-[9/16] bg-black rounded-xl overflow-hidden border border-emerald-500/30 shadow-lg">
              <video :src="formatVideoUrl(remixResult.file_url || remixResult.file)" controls preload="metadata" playsinline class="w-full h-full object-cover"></video>
            </div>
            <div>
              <div class="flex items-center justify-between text-xs text-emerald-400 font-semibold mb-1">
                <span>⏱️ {{ remixResult.duration ? remixResult.duration.toFixed(1) + 's' : '40.0s' }}</span>
                <span>🎯 Hook ➔ ✨ Trải nghiệm ➔ 🔍 Chi tiết ({{ remixResult.slices_count || 9 }} clip)</span>
              </div>
              <h4 class="text-sm font-bold text-white line-clamp-2">{{ remixResult.title }}</h4>
            </div>

            <div class="grid grid-cols-2 gap-2">
              <button
                type="button"
                @click="openQuickPublishModal(remixResult)"
                class="py-2.5 bg-gradient-to-r from-cyan-400 to-teal-300 hover:from-cyan-300 hover:to-teal-200 text-slate-950 font-black text-center text-xs rounded-xl transition-all cursor-pointer flex items-center justify-center space-x-1 shadow"
              >
                <span>🚀</span>
                <span>Đăng Đa Kênh Ngay</span>
              </button>
              <a
                :href="formatVideoUrl(remixResult.file_url || remixResult.file)"
                download
                target="_blank"
                class="py-2.5 bg-slate-900 hover:bg-slate-800 text-emerald-300 border border-emerald-500/30 font-bold text-center text-xs rounded-xl transition-all cursor-pointer no-underline flex items-center justify-center space-x-1"
              >
                <span>⬇️</span>
                <span>Tải Video MP4</span>
              </a>
            </div>

            <div class="p-3 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-bold text-emerald-400">📝 Caption & Hashtags SEO:</span>
                <button
                  type="button"
                  @click="copyCaption(remixResult.caption || getDefaultCaption(remixResult.title))"
                  class="px-2.5 py-1 bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 rounded-lg text-[10px] font-bold border border-emerald-500/30 cursor-pointer"
                >
                  {{ captionCopied ? '✅ Đã Chép!' : '📋 Sao Chép' }}
                </button>
              </div>
              <textarea
                readonly
                rows="4"
                :value="remixResult.caption || getDefaultCaption(remixResult.title)"
                class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-[11px] text-slate-300 resize-none focus:outline-none"
              ></textarea>
            </div>
          </div>

          <div v-else class="py-20 text-center text-slate-500 border border-dashed border-slate-800 rounded-xl space-y-2">
            <span class="text-4xl block">📱</span>
            <p class="text-xs font-bold text-slate-400">Chưa có video thành phẩm mới</p>
            <p class="text-[11px] text-slate-500 px-4">
              Bấm nút <strong>"BẮT ĐẦU CHO AI TỰ LÀM VIDEO"</strong> bên trái, video làm xong sẽ hiển thị ngay tại đây!
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- ======================================================================= -->
    <!-- MÀN 3: SP THÀNH PHẨM & ĐĂNG ĐA KÊNH (TÍCH HỢP CHUNG TRONG 1 MÀN)        -->
    <!-- ======================================================================= -->
    <div v-else class="space-y-6">
      <!-- THỐNG KÊ NHANH & BỘ LỌC VIDEO THÀNH PHẨM -->
      <div class="bg-slate-950 border border-cyan-500/30 rounded-2xl p-5 space-y-4">
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <div class="flex items-center space-x-2">
              <span class="text-lg">🚀</span>
              <h2 class="text-base sm:text-lg font-black text-white uppercase tracking-wide">
                Kho Sản Phẩm Video Đã Làm ({{ renderedVideos.length }} SP) & Đăng Đa Kênh
              </h2>
            </div>
            <p class="text-xs text-slate-400 mt-1">
              Mỗi video thành phẩm đã được AI đính kèm <strong>4 bộ Caption riêng biệt</strong> (TikTok Shop • Shopee Video • FB Reels • YouTube Shorts). Bạn có thể gắn giỏ hàng & đăng đa kênh ngay tại đây!
            </p>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <button
              type="button"
              @click="mainScreen = 'make_video'"
              class="px-3.5 py-2 rounded-xl bg-teal-500/20 hover:bg-teal-500/30 text-teal-300 border border-teal-500/40 text-xs font-black cursor-pointer"
            >
              + Làm Thêm Video Mới
            </button>
            <NuxtLink
              to="/channels"
              class="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-cyan-300 border border-cyan-500/30 text-xs font-bold no-underline"
            >
              📡 Quản Lý Kênh & Lịch Đăng ↗
            </NuxtLink>
          </div>
        </div>

        <!-- THANH LỌC TRẠNG THÁI ĐĂNG + TÌM KIẾM + XÓA HÀNG LOẠT -->
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 pt-3 border-t border-slate-800/80">
          <div class="flex flex-wrap items-center gap-2">
            <button
              type="button"
              @click="publishStatusFilter = 'ALL'"
              class="px-3.5 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer"
              :class="publishStatusFilter === 'ALL' ? 'bg-cyan-500 text-slate-950 border-cyan-400 font-black' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white'"
            >
              📦 Tất cả SP ({{ renderedVideos.length }})
            </button>
            <button
              type="button"
              @click="publishStatusFilter = 'UNPUBLISHED'"
              class="px-3.5 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer"
              :class="publishStatusFilter === 'UNPUBLISHED' ? 'bg-amber-500 text-slate-950 border-amber-400 font-black' : 'bg-slate-900 text-amber-300 border-amber-500/30 hover:bg-amber-500/15'"
            >
              🔴 Chưa đăng ({{ unpublishedRenderedCount }})
            </button>
            <button
              type="button"
              @click="publishStatusFilter = 'PUBLISHED'"
              class="px-3.5 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer"
              :class="publishStatusFilter === 'PUBLISHED' ? 'bg-emerald-500 text-slate-950 border-emerald-400 font-black' : 'bg-slate-900 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/15'"
            >
              🟢 Đã đăng ({{ publishedRenderedCount }})
            </button>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <input
              v-model="renderedSearchQuery"
              type="text"
              placeholder="🔍 Tìm video thành phẩm..."
              class="bg-slate-900 border border-slate-800 rounded-xl px-3.5 py-1.5 text-xs text-slate-200 focus:border-cyan-400 focus:outline-none w-52"
            />
            <button
              v-if="selectedRenderedIds.length > 0"
              type="button"
              @click="bulkDeleteRendered"
              class="px-3 py-1.5 rounded-xl bg-rose-500 hover:bg-rose-400 text-white text-xs font-black cursor-pointer"
            >
              🗑️ Xóa {{ selectedRenderedIds.length }} SP đã chọn
            </button>
          </div>
        </div>
      </div>

      <!-- DANH SÁCH THẺ VIDEO THÀNH PHẨM (SP) -->
      <div v-if="filteredRenderedVideos.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <div
          v-for="item in filteredRenderedVideos"
          :key="item.id"
          class="bg-slate-950 border rounded-2xl overflow-hidden flex flex-col justify-between transition-all shadow-lg"
          :class="item.is_published ? 'border-emerald-500/40' : 'border-slate-800 hover:border-cyan-500/50'"
        >
          <div>
            <!-- KHUNG VIDEO 9:16 -->
            <div class="aspect-[9/16] bg-black relative">
              <video
                :src="formatVideoUrl(item.file_url || item.file)"
                controls
                preload="metadata"
                playsinline
                class="w-full h-full object-cover"
              ></video>

              <!-- Checkbox chọn xóa & Trạng thái Đã đăng / Chưa đăng -->
              <div class="absolute top-3 left-3 right-3 flex items-center justify-between pointer-events-none">
                <label class="pointer-events-auto flex items-center space-x-1.5 bg-slate-950/85 border border-slate-700 px-2.5 py-1 rounded-lg cursor-pointer">
                  <input
                    type="checkbox"
                    :checked="selectedRenderedIds.includes(item.id)"
                    @change="toggleSelectRendered(item.id)"
                    class="w-3.5 h-3.5 accent-cyan-400 rounded cursor-pointer"
                  />
                  <span class="text-[10px] font-mono text-emerald-400 font-bold">
                    ⏱️ {{ item.duration ? item.duration.toFixed(1) + 's' : '40.0s' }}
                  </span>
                </label>

                <button
                  type="button"
                  @click="toggleRenderedPublishStatus(item)"
                  class="pointer-events-auto px-2.5 py-1 rounded-lg text-[10px] font-black border transition-all cursor-pointer shadow"
                  :class="item.is_published
                    ? 'bg-emerald-500 text-slate-950 border-emerald-300'
                    : 'bg-slate-950/90 text-amber-300 border-amber-500/40 hover:bg-amber-500 hover:text-slate-950'"
                  title="Bấm để đổi trạng thái Đã đăng / Chưa đăng"
                >
                  {{ item.is_published ? '🟢 ĐÃ ĐĂNG ĐA KÊNH' : '🔴 CHƯA ĐĂNG (Bấm đổi)' }}
                </button>
              </div>
            </div>

            <!-- THÔNG TIN & 4 TAB CAPTION ĐA KÊNH -->
            <div class="p-4 space-y-3">
              <div class="flex items-start justify-between gap-2">
                <h3 class="text-xs sm:text-sm font-black text-white line-clamp-2 leading-snug" :title="item.title">
                  {{ item.title }}
                </h3>
                <span class="px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-[10px] text-slate-400 font-mono shrink-0">
                  {{ item.slices_count || 9 }} clip
                </span>
              </div>

              <!-- 4 TAB CHỌN CAPTION THEO KÊNH -->
              <div class="space-y-2 bg-slate-900/80 border border-slate-800 rounded-xl p-2.5">
                <div class="flex items-center justify-between gap-1">
                  <div class="flex items-center gap-1 flex-wrap">
                    <button
                      v-for="plat in captionPlatforms"
                      :key="plat.key"
                      type="button"
                      @click="setCardPlatformTab(item.id, plat.key)"
                      class="px-2 py-1 rounded-lg text-[10px] font-bold border transition-all cursor-pointer"
                      :class="getCardPlatformTab(item.id) === plat.key
                        ? 'bg-cyan-400 text-slate-950 border-cyan-300 font-black'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-white'"
                    >
                      {{ plat.icon }} {{ plat.label }}
                    </button>
                  </div>

                  <button
                    type="button"
                    @click="regenerate4CaptionsForVideo(item, getCardPlatformTab(item.id))"
                    :disabled="regeneratingCaptionId === item.id"
                    class="px-2 py-1 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-500/30 text-[10px] font-bold cursor-pointer shrink-0"
                    title="Nhờ AI viết lại caption cho kênh đang chọn"
                  >
                    {{ regeneratingCaptionId === item.id ? '⏳...' : '✨ AI Viết Lại Ô Này' }}
                  </button>
                </div>

                <textarea
                  readonly
                  rows="5"
                  :value="getPlatformCaptionText(item, getCardPlatformTab(item.id))"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 resize-y focus:outline-none leading-relaxed"
                ></textarea>

                <div class="flex items-center justify-between">
                  <span class="text-[11px] text-slate-400">
                    Đang xem caption: <strong class="text-cyan-300">{{ getCardPlatformTab(item.id).toUpperCase() }}</strong>
                    <span class="ml-1.5 font-mono text-[10px] text-slate-500">({{ getPlatformCaptionText(item, getCardPlatformTab(item.id)).length }} ký tự)</span>
                  </span>
                  <button
                    type="button"
                    @click="copyCardCaption(item.id, getPlatformCaptionText(item, getCardPlatformTab(item.id)))"
                    class="px-2.5 py-1 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 border border-cyan-500/30 text-[11px] font-bold cursor-pointer"
                  >
                    {{ copiedCardId === item.id ? '✅ Đã sao chép!' : '📋 Sao chép Caption' }}
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- CỤM NÚT HÀNH ĐỘNG ĐĂNG ĐA KÊNH NGAY -->
          <div class="p-4 pt-0 space-y-2">
            <button
              type="button"
              @click="openQuickPublishModal(item)"
              class="w-full py-3 rounded-xl bg-gradient-to-r from-cyan-400 via-teal-300 to-emerald-400 hover:from-cyan-300 hover:to-emerald-300 text-slate-950 font-black text-xs shadow-lg shadow-cyan-500/20 transition-all cursor-pointer flex items-center justify-center space-x-1.5"
            >
              <span>🚀</span>
              <span>ĐĂNG ĐA KÊNH • ĐIỀN ID SP & HẸN GIỜ</span>
            </button>

            <div class="grid grid-cols-3 gap-2">
              <a
                :href="formatVideoUrl(item.file_url || item.file)"
                download
                target="_blank"
                class="py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-emerald-300 border border-slate-800 text-[11px] font-bold text-center no-underline flex items-center justify-center space-x-1"
              >
                <span>⬇️</span>
                <span>Tải MP4</span>
              </a>
              <NuxtLink
                :to="`/channels?video_id=${item.id}`"
                class="py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-cyan-300 border border-slate-800 text-[11px] font-bold text-center no-underline flex items-center justify-center space-x-1"
              >
                <span>📡</span>
                <span>Sang Kênh</span>
              </NuxtLink>
              <button
                type="button"
                @click="deleteSingleRendered(item)"
                class="py-2 rounded-xl bg-rose-500/15 hover:bg-rose-500 text-rose-300 hover:text-white border border-rose-500/30 text-[11px] font-bold transition-all cursor-pointer flex items-center justify-center space-x-1"
              >
                <span>🗑️</span>
                <span>Xóa SP</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="p-16 bg-slate-950 border border-dashed border-slate-800 rounded-2xl text-center space-y-3">
        <span class="text-4xl block">🎬</span>
        <p class="text-sm font-black text-white">Chưa có video thành phẩm nào trong mục này</p>
        <p class="text-xs text-slate-400">Hãy chuyển sang Tab 2 để AI tự động ghép các clip 3–4s thành video hoàn chỉnh nhé!</p>
        <button
          type="button"
          @click="mainScreen = 'make_video'"
          class="px-5 py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs cursor-pointer"
        >
          🤖 Sang Tab 2: Cho AI Tự Làm Video Ngay →
        </button>
      </div>
    </div>

    <!-- MODAL ĐĂNG ĐA KÊNH & GẮN GIỎ HÀNG NGAY TẠI CHỖ (GỌN GÀNG, CỐ ĐỊNH HEADER/FOOTER, KHÔNG TRÀN MÀN HÌNH) -->
    <div
      v-if="quickPublishVideo"
      class="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4"
      @click.self="quickPublishVideo = null"
    >
      <div class="bg-slate-950 border border-cyan-500/40 rounded-2xl max-w-5xl w-full max-h-[90vh] flex flex-col overflow-hidden shadow-2xl">
        <!-- HEADER CỐ ĐỊNH -->
        <div class="flex items-center justify-between gap-3 px-5 py-3.5 border-b border-slate-800 shrink-0 bg-slate-950">
          <div class="min-w-0">
            <span class="px-2.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 text-[11px] font-black uppercase">
              🚀 Xuất Bản Đa Kênh • Điền ID Sản Phẩm E2E & Hẹn Giờ
            </span>
            <h3 class="text-sm sm:text-base font-black text-white mt-1 truncate">
              {{ quickPublishVideo.title }}
            </h3>
          </div>
          <button
            type="button"
            @click="quickPublishVideo = null"
            class="px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white text-xs font-bold cursor-pointer shrink-0"
          >
            ✕ Đóng
          </button>
        </div>

        <!-- BODY CUỘN MƯỢT BÊN TRONG -->
        <div class="p-4 sm:p-5 overflow-y-auto flex-1 space-y-4 [scrollbar-width:thin] [scrollbar-color:#334155_transparent]">
          <!-- 1. CHỌN CÁC KÊNH MUỐN ĐĂNG -->
          <div class="space-y-2">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <label class="text-xs sm:text-sm font-black text-slate-200">
                1. Chọn các kênh muốn đăng đồng thời ({{ quickPublishPlatforms.length }} kênh):
              </label>
              <div class="flex items-center gap-2">
                <button
                  type="button"
                  @click="quickPublishPlatforms = ['TIKTOK', 'SHOPEE']"
                  class="px-2.5 py-1 rounded-lg bg-amber-500/20 text-amber-300 border border-amber-500/30 text-xs font-bold cursor-pointer"
                >
                  🛒 Chỉ TikTok + Shopee
                </button>
                <button
                  type="button"
                  @click="quickPublishPlatforms = ['TIKTOK', 'SHOPEE', 'FACEBOOK', 'YOUTUBE']"
                  class="px-2.5 py-1 rounded-lg bg-slate-900 text-cyan-300 border border-cyan-500/30 text-xs font-bold cursor-pointer"
                >
                  ✓ Chọn cả 4 kênh
                </button>
              </div>
            </div>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              <button
                v-for="p in availablePublishPlatforms"
                :key="p.id"
                type="button"
                @click="toggleQuickPublishPlatform(p.id)"
                class="p-2.5 rounded-xl border text-left transition-all cursor-pointer flex items-center justify-between"
                :class="quickPublishPlatforms.includes(p.id)
                  ? 'bg-cyan-500/20 border-cyan-400 text-white font-black shadow-md shadow-cyan-500/10'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'"
              >
                <span class="text-xs sm:text-sm">{{ p.icon }} {{ p.name }}</span>
                <span v-if="quickPublishPlatforms.includes(p.id)" class="text-cyan-300 text-xs font-black">✓</span>
              </button>
            </div>
          </div>

          <!-- DÒNG THÔNG TIN GIỎ HÀNG E2E TỰ ĐỘNG LẤY TỪ CẤU HÌNH SHOP -->
          <div class="bg-slate-900/90 border border-slate-800 rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
            <div class="flex flex-wrap items-center gap-x-3 gap-y-1">
              <span class="font-black text-amber-400">🛒 Giỏ Hàng E2E (Theo Cấu Hình Shop):</span>
              <span class="text-slate-300">
                🎵 TikTok ID: <strong class="font-mono text-emerald-300">{{ activeProfile?.default_product_id || '1729384756' }}</strong>
              </span>
              <span class="text-slate-300">
                🧡 Shopee ID: <strong class="font-mono text-amber-300">{{ activeProfile?.default_shopee_product_id || activeProfile?.default_product_id || '2481920394' }}</strong>
              </span>
              <span class="text-slate-400">
                • Tên hiển thị: <strong class="text-white">{{ activeProfile?.default_product_title || 'Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung' }}</strong>
              </span>
            </div>
            <NuxtLink
              to="/profiles"
              class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-cyan-500/30 text-[11px] font-bold no-underline shrink-0"
            >
              ⚙️ Sửa ở Cấu Hình Shop
            </NuxtLink>
          </div>

          <!-- 2. NỘI DUNG CAPTION CHO 4 KÊNH (TRONG MỖI Ô CÓ NÚT AI VIẾT LẠI RIÊNG) -->
          <div class="space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <label class="text-xs sm:text-sm font-black text-slate-200">
                📝 2. Nội dung Caption & Hashtags cho từng kênh (Bấm ✨ AI Viết Lại ở từng ô hoặc cả 4 ô):
              </label>
              <button
                type="button"
                @click="regenerateSingleModalCaption('all')"
                :disabled="regeneratingChannel !== null"
                class="px-3 py-1 rounded-xl bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/30 text-xs font-black cursor-pointer disabled:opacity-50"
              >
                {{ regeneratingChannel === 'all' ? '⏳ AI đang viết cả 4...' : '✨ AI Viết Lại Cả 4 Ô' }}
              </button>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
              <!-- CAPTION TIKTOK SHOP -->
              <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-1.5">
                <div class="flex items-center justify-between gap-2">
                  <span class="text-xs font-black text-emerald-400">🎵 Caption TikTok Shop:</span>
                  <div class="flex items-center gap-1.5">
                    <button
                      type="button"
                      @click="regenerateSingleModalCaption('tiktok')"
                      :disabled="regeneratingChannel !== null"
                      class="px-2 py-0.5 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/30 text-[10px] font-bold cursor-pointer disabled:opacity-50"
                    >
                      {{ regeneratingChannel === 'tiktok' ? '⏳ Đang viết...' : '✨ AI Viết Lại' }}
                    </button>
                    <button
                      v-if="modalCaptionTikTok.length > 150"
                      type="button"
                      @click="trimModalCaption150('tiktok')"
                      class="px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/40 text-[10px] font-bold cursor-pointer"
                    >
                      ✂️ Rút gọn 150
                    </button>
                    <span
                      class="text-[11px] font-mono font-bold px-2 py-0.5 rounded"
                      :class="modalCaptionTikTok.length > 150 ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40' : 'bg-slate-950 text-emerald-400'"
                    >
                      {{ modalCaptionTikTok.length }}/150
                    </span>
                  </div>
                </div>
                <textarea
                  v-model="modalCaptionTikTok"
                  rows="4"
                  class="w-full bg-slate-950 border border-slate-800 focus:border-emerald-400 rounded-xl p-2.5 text-xs sm:text-sm text-slate-100 leading-relaxed resize-none focus:outline-none [scrollbar-width:thin] [scrollbar-color:#334155_transparent]"
                ></textarea>
              </div>

              <!-- CAPTION SHOPEE VIDEO -->
              <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-1.5">
                <div class="flex items-center justify-between gap-2">
                  <span class="text-xs font-black text-amber-400">🧡 Caption Shopee Video:</span>
                  <div class="flex items-center gap-1.5">
                    <button
                      type="button"
                      @click="regenerateSingleModalCaption('shopee')"
                      :disabled="regeneratingChannel !== null"
                      class="px-2 py-0.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/30 text-[10px] font-bold cursor-pointer disabled:opacity-50"
                    >
                      {{ regeneratingChannel === 'shopee' ? '⏳ Đang viết...' : '✨ AI Viết Lại' }}
                    </button>
                    <button
                      v-if="modalCaptionShopee.length > 150"
                      type="button"
                      @click="trimModalCaption150('shopee')"
                      class="px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/40 text-[10px] font-bold cursor-pointer"
                    >
                      ✂️ Rút gọn 150
                    </button>
                    <span
                      class="text-[11px] font-mono font-bold px-2 py-0.5 rounded"
                      :class="modalCaptionShopee.length > 150 ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40' : 'bg-slate-950 text-amber-400'"
                    >
                      {{ modalCaptionShopee.length }}/150
                    </span>
                  </div>
                </div>
                <textarea
                  v-model="modalCaptionShopee"
                  rows="4"
                  class="w-full bg-slate-950 border border-slate-800 focus:border-amber-400 rounded-xl p-2.5 text-xs sm:text-sm text-slate-100 leading-relaxed resize-none focus:outline-none [scrollbar-width:thin] [scrollbar-color:#334155_transparent]"
                ></textarea>
              </div>

              <!-- CAPTION FACEBOOK REELS (KÈM LINK SHOPEE & TIKTOK SHOP) -->
              <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-1.5">
                <div class="flex items-center justify-between gap-2">
                  <span class="text-xs font-black text-cyan-400">💙 Caption Facebook Reels (Có Link Shopee + TikTok):</span>
                  <div class="flex items-center gap-1.5">
                    <button
                      type="button"
                      @click="regenerateSingleModalCaption('facebook')"
                      :disabled="regeneratingChannel !== null"
                      class="px-2 py-0.5 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 border border-cyan-500/30 text-[10px] font-bold cursor-pointer disabled:opacity-50"
                    >
                      {{ regeneratingChannel === 'facebook' ? '⏳ Đang viết...' : '✨ AI Viết Lại' }}
                    </button>
                    <span class="text-[11px] font-mono text-slate-400">{{ modalCaptionFacebook.length }} ký tự</span>
                  </div>
                </div>
                <textarea
                  v-model="modalCaptionFacebook"
                  rows="5"
                  class="w-full bg-slate-950 border border-slate-800 focus:border-cyan-400 rounded-xl p-2.5 text-xs sm:text-sm text-slate-100 leading-relaxed resize-none focus:outline-none [scrollbar-width:thin] [scrollbar-color:#334155_transparent]"
                ></textarea>
              </div>

              <!-- CAPTION YOUTUBE SHORTS (KÈM LINK SHOPEE & TIKTOK SHOP) -->
              <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-1.5">
                <div class="flex items-center justify-between gap-2">
                  <span class="text-xs font-black text-rose-400">🔴 Caption YouTube Shorts (Có Link Shopee + TikTok):</span>
                  <div class="flex items-center gap-1.5">
                    <button
                      type="button"
                      @click="regenerateSingleModalCaption('youtube')"
                      :disabled="regeneratingChannel !== null"
                      class="px-2 py-0.5 rounded-lg bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/30 text-[10px] font-bold cursor-pointer disabled:opacity-50"
                    >
                      {{ regeneratingChannel === 'youtube' ? '⏳ Đang viết...' : '✨ AI Viết Lại' }}
                    </button>
                    <span class="text-[11px] font-mono text-slate-400">{{ modalCaptionYoutube.length }} ký tự</span>
                  </div>
                </div>
                <textarea
                  v-model="modalCaptionYoutube"
                  rows="5"
                  class="w-full bg-slate-950 border border-slate-800 focus:border-rose-400 rounded-xl p-2.5 text-xs sm:text-sm text-slate-100 leading-relaxed resize-none focus:outline-none [scrollbar-width:thin] [scrollbar-color:#334155_transparent]"
                ></textarea>
              </div>
            </div>
          </div>

          <!-- 3. THỜI GIAN XUẤT BẢN (ĐĂNG NGAY HOẶC ĐẶT LỊCH HẸN GIỜ) -->
          <div class="p-3.5 sm:p-4 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs sm:text-sm font-black text-teal-300 flex items-center space-x-2">
                <span>⏰</span>
                <span>3. Thời Gian Xuất Bản (Đăng Ngay Hoặc Đặt Lịch Hẹn Giờ)</span>
              </span>
              <span class="text-xs text-slate-400 font-mono">
                {{ quickPublishTimeMode === 'now' ? 'Xuất bản tức thì' : (quickPublishTimeMode === 'slots' ? 'Tự chọn khung giờ trống' : 'Tự động đăng theo lịch') }}
              </span>
            </div>

            <!-- CHỌN CHẾ ĐỘ ĐĂNG NGAY / HẸN GIỜ -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              <button
                type="button"
                @click="quickPublishTimeMode = 'now'"
                class="p-3 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-3"
                :class="quickPublishTimeMode === 'now' ? 'bg-emerald-500/15 border-emerald-500 text-emerald-300 font-bold shadow-md' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-lg">⚡</span>
                <div>
                  <p class="text-xs sm:text-sm font-black">Đăng Ngay Lập Tức</p>
                  <p class="text-[11px] text-slate-400">Xuất bản video ngay khi bấm xác nhận</p>
                </div>
              </button>

              <button
                type="button"
                @click="enableQuickScheduleMode"
                class="p-3 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-3"
                :class="quickPublishTimeMode === 'schedule' ? 'bg-purple-500/15 border-purple-500 text-purple-300 font-bold shadow-md' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-lg">⏰</span>
                <div>
                  <p class="text-xs sm:text-sm font-black">Đặt Lịch Hẹn Giờ</p>
                  <p class="text-[11px] text-slate-400">Chọn ngày & khung giờ vàng kéo tương tác</p>
                </div>
              </button>

              <button
                type="button"
                @click="enableQuickSlotsMode"
                class="p-3 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-3"
                :class="quickPublishTimeMode === 'slots' ? 'bg-amber-500/15 border-amber-500 text-amber-300 font-bold shadow-md' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-lg">🎯</span>
                <div>
                  <p class="text-xs sm:text-sm font-black">Đăng Theo Khung Giờ</p>
                  <p class="text-[11px] text-slate-400">Tự chọn khung giờ trống kế tiếp của shop</p>
                </div>
              </button>
            </div>

            <!-- CHẾ ĐỘ 3: TỰ CHỌN KHUNG GIỜ TRỐNG THEO CẤU HÌNH SHOP -->
            <div v-if="quickPublishTimeMode === 'slots'" class="p-3.5 bg-amber-950/20 border border-amber-500/30 rounded-xl space-y-2">
              <template v-if="nextSlotInfo.slots.length">
                <p class="text-xs text-slate-300">
                  Khung giờ của shop:
                  <span v-for="t in nextSlotInfo.slots" :key="t" class="inline-block mx-0.5 px-1.5 py-0.5 rounded bg-slate-900 border border-slate-700 font-mono text-[11px] text-amber-200">{{ t }}</span>
                </p>
                <p class="text-sm font-black text-amber-300">
                  🎯 Sẽ đăng vào: {{ nextSlotInfo.next_slot_label || 'Đã hết khung trống trong 4 tuần tới' }}
                </p>
                <p class="text-[11px] text-slate-400">Hôm nay khung nào còn trống thì đăng vào khung đó, hết thì sang khung kế tiếp / ngày mai (mỗi khung 1 video).</p>
              </template>
              <p v-else class="text-xs text-rose-300">Shop chưa cấu hình khung giờ. Vào <strong>Cấu Hình Shop</strong> → "Khung giờ đăng bài" để thêm (ví dụ 01:00, 02:00, 19:00, 20:00).</p>
            </div>

            <!-- BẢNG CHỌN NGÀY & KHUNG GIỜ VÀNG KHI BẬT ĐẶT LỊCH -->
            <div v-if="quickPublishTimeMode === 'schedule'" class="p-3.5 bg-purple-950/20 border border-purple-500/30 rounded-xl space-y-3">
              <!-- 1. CHỌN NGÀY ĐĂNG -->
              <div class="space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center space-x-1.5">
                    <span>📅</span>
                    <span>1. Chọn Ngày Đăng:</span>
                  </label>
                  <input
                    type="date"
                    v-model="quickScheduleDate"
                    class="bg-slate-950 border border-purple-500/50 rounded-lg px-3 py-1 text-white text-xs font-mono focus:outline-none focus:border-purple-400"
                  />
                </div>
                <div class="grid grid-cols-4 sm:grid-cols-7 gap-2">
                  <button
                    v-for="day in quickWeekDayOptions"
                    :key="day.dateStr"
                    type="button"
                    @click="quickScheduleDate = day.dateStr"
                    class="p-1.5 rounded-xl text-center border transition-all cursor-pointer flex flex-col items-center justify-center"
                    :class="quickScheduleDate === day.dateStr
                      ? 'bg-purple-600 text-white border-purple-400 shadow-md shadow-purple-500/25 font-black ring-1 ring-purple-300'
                      : 'bg-slate-900 text-slate-300 border-slate-800 hover:bg-slate-800'"
                  >
                    <span class="text-xs font-bold">{{ day.shortLabel }}</span>
                    <span class="text-[10px] font-mono opacity-85">{{ day.dateFormatted }}</span>
                  </button>
                </div>
              </div>

              <!-- 2. CHỌN GIỜ ĐĂNG (KHUNG GIỜ VÀNG) -->
              <div class="space-y-2 pt-2.5 border-t border-purple-900/40">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center space-x-1.5">
                    <span>⏰</span>
                    <span>2. Chọn Giờ Đăng (Khung Giờ Vàng):</span>
                  </label>
                  <input
                    type="time"
                    v-model="quickScheduleTime"
                    class="bg-slate-950 border border-purple-500/50 rounded-lg px-3 py-1 text-white text-xs font-mono focus:outline-none focus:border-purple-400"
                  />
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  <button
                    type="button"
                    @click="quickScheduleTime = '11:30'"
                    class="p-2 rounded-xl text-xs border transition-all text-left cursor-pointer"
                    :class="quickScheduleTime === '11:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌤️ 11:30 Trưa</p>
                    <p class="text-[10px] text-slate-500">Giờ nghỉ trưa</p>
                  </button>
                  <button
                    type="button"
                    @click="quickScheduleTime = '19:30'"
                    class="p-2 rounded-xl text-xs border transition-all text-left cursor-pointer"
                    :class="quickScheduleTime === '19:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌙 19:30 Tối</p>
                    <p class="text-[10px] text-slate-500">Vàng TikTok</p>
                  </button>
                  <button
                    type="button"
                    @click="quickScheduleTime = '20:30'"
                    class="p-2 rounded-xl text-xs border transition-all text-left cursor-pointer"
                    :class="quickScheduleTime === '20:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">✨ 20:30 Tối</p>
                    <p class="text-[10px] text-slate-500">Tương tác cao</p>
                  </button>
                  <button
                    type="button"
                    @click="quickScheduleTime = '07:30'"
                    class="p-2 rounded-xl text-xs border transition-all text-left cursor-pointer"
                    :class="quickScheduleTime === '07:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌅 07:30 Sáng</p>
                    <p class="text-[10px] text-slate-500">Đầu ngày</p>
                  </button>
                </div>
              </div>

              <!-- DÒNG XÁC NHẬN LỊCH HẸN -->
              <div class="p-2.5 bg-purple-900/30 border border-purple-500/40 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
                <span class="text-purple-200 font-bold flex items-center space-x-1.5">
                  <span>🎯</span>
                  <span>Lịch hẹn phát sóng:</span>
                </span>
                <span class="font-mono font-black text-amber-300 text-xs sm:text-sm">
                  {{ formattedQuickSchedulePreview }}
                </span>
              </div>
            </div>
          </div>

          <div v-if="quickPublishFeedback" class="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-xs sm:text-sm text-emerald-300 font-bold">
            {{ quickPublishFeedback }}
          </div>
        </div>

        <!-- FOOTER CỐ ĐỊNH -->
        <div class="flex flex-wrap items-center justify-end gap-3 px-5 py-3.5 border-t border-slate-800 shrink-0 bg-slate-950">
          <button
            type="button"
            @click="quickPublishVideo = null"
            class="px-5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-300 text-xs sm:text-sm font-bold cursor-pointer"
          >
            Đóng
          </button>
          <button
            type="button"
            @click="executeQuickPublishNow"
            :disabled="quickPublishingLoading || quickPublishPlatforms.length === 0 || (quickPublishTimeMode === 'slots' && !nextSlotInfo.next_slot)"
            class="px-6 py-2.5 rounded-xl font-black text-xs sm:text-sm shadow-lg cursor-pointer disabled:opacity-50"
            :class="quickPublishTimeMode === 'schedule'
              ? 'bg-gradient-to-r from-purple-500 to-indigo-400 hover:from-purple-400 hover:to-indigo-300 text-white shadow-purple-500/20'
              : (quickPublishTimeMode === 'slots'
                ? 'bg-gradient-to-r from-amber-500 to-orange-400 hover:from-amber-400 hover:to-orange-300 text-slate-950 shadow-amber-500/20'
                : 'bg-gradient-to-r from-cyan-400 via-teal-300 to-emerald-400 hover:from-cyan-300 hover:to-emerald-300 text-slate-950 shadow-cyan-500/20')"
          >
            {{ quickPublishingLoading ? '⏳ Đang xử lý...' : (quickPublishTimeMode === 'schedule' ? `⏰ XÁC NHẬN ĐẶT LỊCH (${quickPublishPlatforms.length} KÊNH)` : (quickPublishTimeMode === 'slots' ? `🎯 ĐĂNG VÀO KHUNG GIỜ TRỐNG (${quickPublishPlatforms.length} KÊNH)` : `🚀 XUẤT BẢN LÊN ${quickPublishPlatforms.length} KÊNH NGAY`)) }}
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL XEM PHÓNG TO CLIP KHO -->
    <div
      v-if="previewRawModal"
      class="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4"
      @click.self="previewRawModal = null"
    >
      <div class="bg-slate-950 border border-slate-800 rounded-2xl max-w-sm w-full overflow-hidden shadow-2xl">
        <div class="p-3.5 border-b border-slate-800 flex items-center justify-between">
          <div class="truncate pr-2">
            <h4 class="text-xs font-bold text-white truncate">{{ previewRawModal.title }}</h4>
            <p class="text-[11px] text-emerald-400 font-mono">
              ⏱️ {{ previewRawModal.duration ? previewRawModal.duration.toFixed(1) + 's' : '3.6s' }}
            </p>
          </div>
          <button type="button" @click="previewRawModal = null" class="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 hover:text-white text-xs font-bold cursor-pointer">✕</button>
        </div>
        <div class="aspect-[9/16] bg-black">
          <video :src="formatVideoUrl(previewRawModal.file_url || previewRawModal.file)" controls autoplay playsinline class="w-full h-full object-contain"></video>
        </div>
      </div>
    </div>

    <!-- MODAL CẮT CHỈNH LẠI CLIP -->
    <div
      v-if="trimmerClip"
      class="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-4"
      @click.self="closeTrimmer"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-2xl max-w-xl w-full p-5 space-y-4 shadow-2xl">
        <div class="flex items-center justify-between pb-2 border-b border-slate-800">
          <h3 class="text-sm font-black text-emerald-400">✂️ Cắt Chỉnh Clip (Giữ chuẩn 3–4s)</h3>
          <button type="button" @click="closeTrimmer" class="px-2.5 py-1 bg-slate-800 rounded-lg text-xs text-slate-300 hover:text-white cursor-pointer">✕</button>
        </div>
        <div class="aspect-video bg-black rounded-xl overflow-hidden">
          <video
            :src="formatVideoUrl(trimmerClip.file_url || trimmerClip.file)"
            controls
            playsinline
            class="w-full h-full object-contain"
          ></video>
        </div>
        <div class="grid grid-cols-2 gap-3 text-xs">
          <div>
            <label class="block text-slate-400 mb-1">Giây bắt đầu (s):</label>
            <input type="number" v-model.number="trimStart" step="0.1" min="0" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-white font-mono" />
          </div>
          <div>
            <label class="block text-slate-400 mb-1">Giây kết thúc (s):</label>
            <input type="number" v-model.number="trimEnd" step="0.1" :min="trimStart + 0.5" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-white font-mono" />
          </div>
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button type="button" @click="closeTrimmer" class="px-4 py-2 rounded-xl bg-slate-800 text-slate-300 text-xs font-bold cursor-pointer">Hủy</button>
          <button type="button" @click="executeTrim(true)" :disabled="trimLoading" class="px-5 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 text-xs font-black cursor-pointer">
            {{ trimLoading ? '⏳ Đang lưu...' : '💾 Lưu Cắt Đè Clip' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted, onUnmounted } from 'vue'
import { useBrandProfile } from '~/composables/useBrandProfile'
import { useVoices } from '~/composables/useVoices'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase
const route = useRoute()
const { activeProfile, workspaceVersion } = useBrandProfile()
const { voices, fetchVoices } = useVoices()

const workspaceHeaders = computed(() => {
  return activeProfile.value?.id ? { 'X-Workspace-Id': activeProfile.value.id } : {}
})

// 3 Màn chính khép kín trong Xưởng: 'clips' (Tab 1: Up Video & Kho 3 Mục) | 'make_video' (Tab 2: AI Làm Video) | 'publish_products' (Tab 3: SP & Đăng Đa Kênh)
const mainScreen = ref<'clips' | 'make_video' | 'publish_products'>('clips')

// Fetch danh sách clip 3-4s từ kho
// Dòng sản phẩm đang chọn (rỗng = tất cả). Đổi dòng là useFetch tự tải lại danh sách theo ?line=
const productLines = ref<any[]>([])
const selectedLineId = ref<string>('')
const lineBusy = ref(false)
const lineQuery = computed(() => (selectedLineId.value ? `&line=${selectedLineId.value}` : ''))

const { data: rawData, refresh: refreshRaw } = await useFetch<any>(() => `${apiBase}/api/v1/videos/raw/?page_size=1000${lineQuery.value}`, {
  headers: workspaceHeaders,
  default: () => ({ results: [] })
})
const rawVideos = computed<any[]>(() => rawData.value?.results || rawData.value || [])

const fetchProductLines = async () => {
  if (!activeProfile.value?.id) { productLines.value = []; return }
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/product-lines/`, { headers: workspaceHeaders.value })
    productLines.value = res?.results || res || []
    if (selectedLineId.value && !productLines.value.some((l: any) => l.id === selectedLineId.value)) selectedLineId.value = ''
  } catch (e) {
    console.error('Không tải được dòng sản phẩm', e)
  }
}

const selectLine = (id: string) => {
  selectedLineId.value = id
}

const createProductLine = async () => {
  const name = (window.prompt('Tên dòng sản phẩm (VD: Bạt HDPE):') || '').trim()
  if (!name) return
  lineBusy.value = true
  try {
    const created: any = await $fetch(`${apiBase}/api/v1/product-lines/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { name },
    })
    await fetchProductLines()
    if (created?.id) selectedLineId.value = created.id
  } catch (e: any) {
    window.alert(e?.data?.name?.[0] || 'Không tạo được dòng (có thể trùng tên).')
  } finally {
    lineBusy.value = false
  }
}

watch(() => activeProfile.value?.id, (id, prev) => {
  if (prev !== undefined) selectedLineId.value = ''
  fetchProductLines()
}, { immediate: true })


// Lazy load video: chỉ dựng thẻ <video> khi cuộn tới (IntersectionObserver)
const loadedClipIds = reactive(new Set<string>())
const markClipLoaded = (id: string) => { loadedClipIds.add(id) }
const vLazyLoad = {
  mounted(el: any, binding: any) {
    el._lazyIO = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        binding.value?.()
        el._lazyIO?.disconnect()
      }
    }, { rootMargin: '300px' })
    el._lazyIO.observe(el)
  },
  unmounted(el: any) {
    el._lazyIO?.disconnect()
  },
}

// Fetch toàn bộ danh sách video thành phẩm (SP) để phục vụ cả Tab 2 & Tab 3
const { data: renderedData, refresh: refreshRendered } = await useFetch<any>(() => `${apiBase}/api/v1/videos/rendered/?page_size=200${lineQuery.value}`, {
  headers: workspaceHeaders,
  default: () => ({ results: [] })
})
const renderedVideos = computed<any[]>(() => renderedData.value?.results || renderedData.value || [])

const remixResult = ref<any>(null)
watch(renderedData, (val) => {
  const list = val?.results || val || []
  if (list.length > 0) {
    remixResult.value = list[0]
  }
}, { immediate: true })

// State Màn 1 (Quản lý 3 mục clip 3-4s & AI Scan kiểm tra chữ)
const activeBasketFilter = ref<'ALL' | 'HOOK' | 'EXPERIENCE' | 'DETAIL'>('ALL')
const textFilterMode = ref<'ALL' | 'HAS_TEXT' | 'CLEAN'>('ALL')
const searchQuery = ref('')
const selectedIds = ref<string[]>([])
const previewMuted = ref(false)
const uploading = ref(false)
const tiktokUrls = ref('')
const tiktokLoading = ref(false)
const splittingLoading = ref(false)
const scanningTextLoading = ref(false)
const deletingTextLoading = ref(false)
const statusBanner = ref('')
const previewRawModal = ref<any>(null)

const longVideoInput = ref<HTMLInputElement | null>(null)
const hookFileInput = ref<HTMLInputElement | null>(null)
const hookFolderInput = ref<HTMLInputElement | null>(null)
const expFileInput = ref<HTMLInputElement | null>(null)
const expFolderInput = ref<HTMLInputElement | null>(null)
const detailFileInput = ref<HTMLInputElement | null>(null)
const detailFolderInput = ref<HTMLInputElement | null>(null)
const txtLinkInput = ref<HTMLInputElement | null>(null)

// Helpers kiểm tra trạng thái dính chữ trên từng clip nhỏ
const isClipHasText = (vid: any): boolean => {
  if (typeof vid?.has_text === 'boolean') return vid.has_text === true
  const td = vid?.scene_metadata?.text_detection
  return Boolean(td && td.has_text === true)
}

const isClipClean = (vid: any): boolean => {
  if (typeof vid?.has_text === 'boolean') return vid.has_text === false
  const td = vid?.scene_metadata?.text_detection
  return Boolean(td && td.has_text === false)
}

const getClipTextDetails = (vid: any): string => {
  if (vid?.text_details) return vid.text_details
  const td = vid?.scene_metadata?.text_detection
  return td?.details || '⚠️ Phát hiện dính chữ / logo trên khung hình'
}

const hasTextClipsCount = computed(() => rawVideos.value.filter(v => isClipHasText(v)).length)
const cleanClipsCount = computed(() => rawVideos.value.filter(v => isClipClean(v)).length)
const unscannedClipsCount = computed(() => Math.max(0, rawVideos.value.length - hasTextClipsCount.value - cleanClipsCount.value))

const filterBySearch = (list: any[]) => {
  let filtered = list
  if (textFilterMode.value === 'HAS_TEXT') {
    filtered = filtered.filter(v => isClipHasText(v))
  } else if (textFilterMode.value === 'CLEAN') {
    filtered = filtered.filter(v => isClipClean(v))
  }
  if (!searchQuery.value.trim()) return filtered
  const q = searchQuery.value.toLowerCase().trim()
  return filtered.filter(v => (v.title || '').toLowerCase().includes(q) || (v.srt_transcript || '').toLowerCase().includes(q))
}

const hookClips = computed(() => filterBySearch(rawVideos.value.filter(v => v.basket_type === 'HOOK')))
const experienceClips = computed(() => filterBySearch(rawVideos.value.filter(v => v.basket_type === 'EXPERIENCE')))
const detailClips = computed(() => filterBySearch(rawVideos.value.filter(v => v.basket_type === 'DETAIL' || v.basket_type === 'GENERAL' || !v.basket_type)))

const allBasketSections = computed(() => [
  {
    key: 'HOOK',
    icon: '🎯',
    title: 'Mục 1: Hook (Mở đầu)',
    shortLabel: '🎯 Hook',
    subtitle: 'Các clip 3–4s thu hút người xem ngay giây đầu tiên',
    borderClass: 'border-emerald-500/30',
    badgeClass: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    items: hookClips.value
  },
  {
    key: 'EXPERIENCE',
    icon: '✨',
    title: 'Mục 2: Trải nghiệm (Sử dụng thực tế)',
    shortLabel: '✨ Trải nghiệm',
    subtitle: 'Các clip 3–4s quay cảnh sản phẩm đang dùng thực tế',
    borderClass: 'border-teal-500/30',
    badgeClass: 'bg-teal-500/15 text-teal-300 border-teal-500/30',
    items: experienceClips.value
  },
  {
    key: 'DETAIL',
    icon: '🔍',
    title: 'Mục 3: Chi tiết (Cận cảnh & Tính năng)',
    shortLabel: '🔍 Chi tiết',
    subtitle: 'Các clip 3–4s quay cận cảnh chất liệu, tính năng & kêu gọi mua hàng',
    borderClass: 'border-cyan-500/30',
    badgeClass: 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30',
    items: detailClips.value
  }
])

const visibleBasketSections = computed(() => {
  if (activeBasketFilter.value === 'ALL') return allBasketSections.value
  return allBasketSections.value.filter(s => s.key === activeBasketFilter.value)
})

const displayedVideos = computed(() => visibleBasketSections.value.flatMap(s => s.items))

const isAllSelected = computed(() => {
  return displayedVideos.value.length > 0 && displayedVideos.value.every(v => selectedIds.value.includes(v.id))
})

const toggleSelectAll = () => {
  if (isAllSelected.value) {
    const visibleSet = new Set(displayedVideos.value.map(v => v.id))
    selectedIds.value = selectedIds.value.filter(id => !visibleSet.has(id))
  } else {
    selectedIds.value = Array.from(new Set([...selectedIds.value, ...displayedVideos.value.map(v => v.id)]))
  }
}

const selectSectionClips = (items: any[]) => {
  const ids = items.map(v => v.id)
  const allIn = ids.length > 0 && ids.every(id => selectedIds.value.includes(id))
  if (allIn) {
    const idSet = new Set(ids)
    selectedIds.value = selectedIds.value.filter(id => !idSet.has(id))
  } else {
    selectedIds.value = Array.from(new Set([...selectedIds.value, ...ids]))
  }
}

const toggleSelect = (id: string) => {
  const idx = selectedIds.value.indexOf(id)
  if (idx > -1) selectedIds.value.splice(idx, 1)
  else selectedIds.value.push(id)
}

const togglePreviewMute = () => {
  previewMuted.value = !previewMuted.value
}

const onVideoHoverPlay = (e: Event) => {
  const video = e.target as HTMLVideoElement
  if (video) {
    video.muted = previewMuted.value
    video.play().catch(() => {})
  }
}

const onVideoHoverPause = (e: Event) => {
  const video = e.target as HTMLVideoElement
  if (video) {
    video.pause()
    video.currentTime = 0
  }
}

const formatVideoUrl = (raw?: string) => {
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) return raw
  const clean = raw.startsWith('/') ? raw : `/${raw}`
  return `${apiBase}${clean}`
}

const cleanClipTitle = (title?: string) => {
  if (!title) return 'Clip 3-4s'
  return title.replace(/^\[.*?\]\s*/, '')
}

// Upload video (tự động cắt 3-4s chia vào 3 mục)
const handleUpload = async (event: Event, targetMode: 'AUTO_SPLIT' | 'HOOK' | 'EXPERIENCE' | 'DETAIL') => {
  const input = event.target as HTMLInputElement
  const files = input?.files
  if (!files || files.length === 0) return

  uploading.value = true
  statusBanner.value = `⏳ Đang tải lên ${files.length} video và cắt thành clip 3–4s...`

  const formData = new FormData()
  for (let i = 0; i < files.length; i++) {
    const f = files[i]
    if (f.type.startsWith('video/') || /\.(mp4|mov|mkv|webm)$/i.test(f.name)) {
      formData.append('videos', f)
    }
  }

  formData.append('auto_split_3_baskets', 'true')
  formData.append('basket_type', targetMode === 'AUTO_SPLIT' ? 'GENERAL' : targetMode)

  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/batch-upload/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: formData
    })
    statusBanner.value = `✅ ${res?.message || 'Đã nhận video, đang cắt clip ở nền...'}`
    await refreshRaw()
    // clip được cắt ở nền: làm mới danh sách vài lần cho đến khi xong
    for (let i = 0; i < 40; i++) {
      await new Promise(r => setTimeout(r, 3000))
      await refreshRaw()
      if (!(rawVideos.value || []).some((v: any) => (res?.ids || []).includes(v.id) && !v.duration)) break
    }
    statusBanner.value = `✅ Đã cắt xong ${res?.queued || ''} video nguồn vào kho.`
  } catch (err: any) {
    statusBanner.value = `❌ Lỗi tải video: ${err?.data?.error || err?.message}`
  } finally {
    uploading.value = false
    if (input) input.value = ''
  }
}

const handleTxtFileUpload = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input?.files?.[0]
  if (!file) return
  const text = await file.text()
  tiktokUrls.value = (tiktokUrls.value ? tiktokUrls.value + '\n' : '') + text.trim()
  if (input) input.value = ''
}

const downloadTikTokAndSplit = async () => {
  if (!tiktokUrls.value.trim()) {
    alert('Vui lòng dán ít nhất 1 đường link TikTok!')
    return
  }
  tiktokLoading.value = true
  statusBanner.value = '⏳ Đang tải video TikTok không logo và tự động cắt thành các clip 3–4s vào 3 mục...'
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/batch-download-tiktok/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {
        urls: tiktokUrls.value,
        auto_remix: false,
        auto_split_3_baskets: true
      }
    })
    statusBanner.value = `✅ ${res?.message || 'Đã tải và cắt thành clip 3–4s vào 3 mục!'}`
    tiktokUrls.value = ''
    await refreshRaw()
  } catch (err: any) {
    statusBanner.value = `❌ Lỗi tải link: ${err?.data?.error || err?.message}`
  } finally {
    tiktokLoading.value = false
  }
}

const changeClipBasket = async (vid: any, newBasket: 'HOOK' | 'EXPERIENCE' | 'DETAIL') => {
  if (vid.basket_type === newBasket) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/raw/${vid.id}/change-basket/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { basket_type: newBasket }
    })
    vid.basket_type = newBasket
    await refreshRaw()
  } catch (err: any) {
    alert('Lỗi chuyển mục: ' + (err?.data?.error || err?.message))
  }
}

const quickRebalance3Baskets = async () => {
  splittingLoading.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/raw/quick-distribute-3-baskets/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {}
    })
    statusBanner.value = `✅ ${res?.message || 'Đã cân bằng đều các clip 3–4s vào 3 mục!'}`
    await refreshRaw()
  } catch (err: any) {
    statusBanner.value = `❌ Lỗi: ${err?.data?.error || err?.message}`
  } finally {
    splittingLoading.value = false
  }
}

const deleteSingleClip = async (vid: any, skipConfirm = false) => {
  if (!skipConfirm && !confirm(`Xóa clip "${vid.title}" khỏi kho?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/raw/${vid.id}/`, {
      method: 'DELETE',
      headers: workspaceHeaders.value
    })
    selectedIds.value = selectedIds.value.filter(id => id !== vid.id)
    await refreshRaw()
  } catch (err: any) {
    alert('Lỗi xóa clip: ' + (err?.data?.error || err?.message))
  }
}

const scanAllClipsText = async (force = true) => {
  scanningTextLoading.value = true
  statusBanner.value = '⏳ AI đang quét từng khung hình của toàn bộ clip 3–4s để phát hiện chữ / logo / phụ đề...'
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/raw/scan-text/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { limit: 300, force }
    })
    statusBanner.value = `✅ ${res?.message || 'Đã quét chữ hoàn tất!'}`
    await refreshRaw()
  } catch (err: any) {
    statusBanner.value = `❌ Lỗi quét chữ: ${err?.data?.error || err?.message}`
  } finally {
    scanningTextLoading.value = false
  }
}

const toggleClipTextFlag = async (vid: any, hasText: boolean) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/raw/${vid.id}/toggle-text-flag/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { has_text: hasText }
    })
    statusBanner.value = res?.message || 'Đã cập nhật trạng thái chữ của clip!'
    await refreshRaw()
  } catch (err: any) {
    alert('Lỗi cập nhật trạng thái chữ: ' + (err?.data?.error || err?.message))
  }
}

const selectAllHasTextClips = () => {
  const dirtyIds = rawVideos.value.filter(v => isClipHasText(v)).map(v => v.id)
  selectedIds.value = Array.from(new Set([...selectedIds.value, ...dirtyIds]))
  textFilterMode.value = 'HAS_TEXT'
  statusBanner.value = `☑️ Đã chọn toàn bộ ${dirtyIds.length} clip bị cảnh báo dính chữ để bạn rà soát hoặc xóa!`
}

const deleteAllHasTextClips = async () => {
  const dirtyCount = hasTextClipsCount.value
  if (dirtyCount === 0) return
  if (!confirm(`Xóa sạch toàn bộ ${dirtyCount} clip đang bị cảnh báo dính chữ/logo khỏi kho?`)) return
  deletingTextLoading.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/raw/delete-text-videos/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {}
    })
    selectedIds.value = []
    textFilterMode.value = 'ALL'
    statusBanner.value = `✅ ${res?.message || `Đã xóa sạch ${dirtyCount} clip dính chữ!`}`
    await refreshRaw()
  } catch (err: any) {
    statusBanner.value = `❌ Lỗi xóa clip dính chữ: ${err?.data?.error || err?.message}`
  } finally {
    deletingTextLoading.value = false
  }
}

const bulkDeleteSelected = async () => {
  if (selectedIds.value.length === 0) return
  if (!confirm(`Bạn có chắc muốn xóa ${selectedIds.value.length} clip đã chọn?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/raw/bulk-delete/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { ids: selectedIds.value }
    })
    selectedIds.value = []
    await refreshRaw()
  } catch (err: any) {
    alert('Lỗi xóa hàng loạt: ' + (err?.data?.error || err?.message))
  }
}

// =====================================================
// STATE MÀN 2: AI TỰ LÀM VIDEO TỪ 3 MỤC CLIP 3-4S
// =====================================================
const flowVideoCount = ref(5)
const flowDuration = ref(40)
const flowKeywordsList = ref('')
const isGeneratingKeywords = ref(false)
const cookVoice = ref('vi-VN-NamMinhNeural')
const flowVoiceSpeed = ref(1.15)
const flowAvoidText = ref(true)
const flowEnableHook = ref(false)
const flowEnableCover = ref(true)
const flowHookStyle = ref('intro_3s')
const flowHookColor = ref('yellow')
const flowEnableSub = ref(true)
const flowSubStyle = ref('karaoke_yellow')
const flowLoading = ref(false)
const productionBanner = ref('')
const captionCopied = ref(false)

const parsedKeywordsCount = computed(() => {
  if (!flowKeywordsList.value) return 0
  return flowKeywordsList.value.split('\n').map(s => s.trim()).filter(Boolean).length
})

const getSampleKeywordsForShop = () => {
  const niche = (activeProfile.value?.niche || '').toLowerCase()
  const products = (activeProfile.value?.main_products || '').toLowerCase()
  const name = activeProfile.value?.name || 'Shop'

  if (niche.includes('bạt') || niche.includes('thủy sản') || products.includes('bạt') || products.includes('lươn')) {
    return [
      'Bể bạt PVC 5 zem xanh bộ đội nuôi lươn không bùn',
      'Cách gắn rốn xả đáy chống rò rỉ nước tự gom phân cặn',
      'Nuôi ốc bươu đen trong bể bạt vốn ít lời nhanh',
      'Độ bền bạt PVC 5 zem thực tế 3-5 năm ngoài trời',
      'Bể bạt may sẵn có van xả giao hàng tận nhà toàn quốc'
    ]
  }
  const pProd = activeProfile.value?.main_products || activeProfile.value?.niche || 'Sản phẩm'
  return [
    `Báo giá ${pProd} chính hãng từ ${name} mới nhất`,
    `Tại sao nên chọn mua ${pProd} chất lượng cao từ ${name}`,
    `Đánh giá độ bền và tính năng thực tế của ${pProd}`,
    `Ưu đãi độc quyền ${pProd} hôm nay trên giỏ hàng video`
  ]
}

const aiGenerateFlowKeywords = async () => {
  isGeneratingKeywords.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/content/generate-ideas/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {
        count: flowVideoCount.value,
        keyword: ''
      }
    })
    if (res?.ideas && res.ideas.length > 0) {
      flowKeywordsList.value = res.ideas.join('\n')
    }
  } catch (err: any) {
    alert('Lỗi khi AI tự gen chủ đề: ' + (err.data?.error || err.message))
  } finally {
    isGeneratingKeywords.value = false
  }
}

const fillRandomPresetKeywords = () => {
  const pool = getSampleKeywordsForShop()
  const count = flowVideoCount.value
  const shuffled = [...pool].sort(() => 0.5 - Math.random())
  const selected: string[] = []
  for (let i = 0; i < count; i++) {
    selected.push(shuffled[i % shuffled.length])
  }
  flowKeywordsList.value = selected.join('\n')
}

const addKeywordToFlow = (kw: string) => {
  if (!flowKeywordsList.value.includes(kw)) {
    flowKeywordsList.value = (flowKeywordsList.value.trim() + '\n' + kw).trim()
  }
}

// Bắt đầu cho AI tự làm video (1 video -> chạy Remix Job nhanh, nhiều video -> chạy Auto Flow)
let pollTimer: any = null

const startSimpleAiVideoProduction = async () => {
  if (rawVideos.value.length === 0) {
    alert('Kho clip 3–4s đang trống! Vui lòng nạp video ở Màn 1 trước nhé.')
    mainScreen.value = 'clips'
    return
  }

  flowLoading.value = true
  productionBanner.value = ''
  try {
    const shopName = activeProfile.value?.name || 'Shop'
    if (flowVideoCount.value === 1) {
      // Nếu chỉ làm 1 video -> đưa thẳng vào Remix Queue để nhận video cực nhanh
      const singleTopic = flowKeywordsList.value.split('\n').map(s => s.trim()).filter(Boolean)[0] || ''
      await $fetch(`${apiBase}/api/v1/render/remix/`, {
        method: 'POST',
        headers: workspaceHeaders.value,
        body: {
          topic: singleTopic,
          custom_script: '',
          target_seconds: flowDuration.value,
          voice: cookVoice.value,
          speed: flowVoiceSpeed.value,
          remix_mode: 'ai',
          video_ids: [],
          avoid_text: flowAvoidText.value,
          slice_pacing: 'fast',
          enable_hook: false,
          enable_cover: flowEnableCover.value,
          hook_text: '',
          hook_style: flowHookStyle.value,
          hook_color: flowHookColor.value,
          enable_sub: flowEnableSub.value,
          sub_style: flowSubStyle.value
        }
      })
      productionBanner.value = '🚀 AI đang tự viết kịch bản & lấy clip 3–4s từ 3 mục (Hook ➔ Trải nghiệm ➔ Chi tiết) để dựng 1 video...'
    } else {
      // Nếu làm nhiều video -> chạy Auto Flow hàng loạt
      await $fetch(`${apiBase}/api/v1/flows/`, {
        method: 'POST',
        headers: workspaceHeaders.value,
        body: {
          name: `AI Làm ${flowVideoCount.value} Video (${flowDuration.value}s • Ghép 3 Mục) - ${shopName}`,
          crawl_count: 0,
          video_count: flowVideoCount.value,
          duration_per_video: flowDuration.value,
          sources_per_video: Math.max(8, Math.round(flowDuration.value / 3.2)),
          keywords_list: flowKeywordsList.value,
          competitors_list: '',
          voice: cookVoice.value,
          remix_mode: 'ai',
          avoid_text: flowAvoidText.value,
          enable_hook: false,
          enable_cover: flowEnableCover.value,
          hook_style: flowHookStyle.value,
          hook_color: flowHookColor.value,
          enable_sub: flowEnableSub.value,
          sub_style: flowSubStyle.value,
          voice_speed: flowVoiceSpeed.value,
          slice_pacing: 'fast',
          video_ids: []
        }
      })
      productionBanner.value = `🚀 Đã kích hoạt AI tự động làm ${flowVideoCount.value} video (${flowDuration.value}s) ghép từ 3 mục Hook ➔ Trải nghiệm ➔ Chi tiết!`
    }
    startPolling()
  } catch (err: any) {
    alert('Lỗi khi bắt đầu làm video: ' + (err.data?.error || err.message))
  } finally {
    flowLoading.value = false
  }
}

const getDefaultCaption = (topicTitle?: string) => {
  const brand = activeProfile.value?.name || 'Shop'
  const title = (topicTitle || `Sản Phẩm ${brand} Chính Hãng`).replace(/^\[.*?\]\s*/, '')
  const usp = activeProfile.value?.usp_highlights || activeProfile.value?.slogan || 'Chất lượng hàng đầu, bảo hành uy tín'
  const cta = activeProfile.value?.default_cta || 'Nhấp giỏ hàng góc dưới video để đặt mua trực tiếp nhé!'
  const tags = activeProfile.value?.default_hashtags || '#xuhuong #tiktokshop'
  return `${title.toUpperCase()}\n✨ ${usp}\n🛒 ${cta}\n${tags}`
}

const copyCaption = (text: string) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  captionCopied.value = true
  setTimeout(() => {
    captionCopied.value = false
  }, 2000)
}

// =====================================================
// STATE MÀN 3: SP THÀNH PHẨM & ĐĂNG ĐA KÊNH
// =====================================================
const publishStatusFilter = ref<'ALL' | 'UNPUBLISHED' | 'PUBLISHED'>('ALL')
const renderedSearchQuery = ref('')
const selectedRenderedIds = ref<string[]>([])
const cardPlatformTab = ref<Record<string, string>>({})
const copiedCardId = ref<string | null>(null)
const regeneratingCaptionId = ref<string | null>(null)

const captionPlatforms = [
  { key: 'tiktok', icon: '🎵', label: 'TikTok' },
  { key: 'shopee', icon: '🧡', label: 'Shopee' },
  { key: 'facebook', icon: '💙', label: 'Reels' },
  { key: 'youtube', icon: '🔴', label: 'Shorts' }
]

const availablePublishPlatforms = [
  { id: 'TIKTOK', icon: '🎵', name: 'TikTok Shop' },
  { id: 'SHOPEE', icon: '🧡', name: 'Shopee Video' },
  { id: 'FACEBOOK', icon: '💙', name: 'FB Reels' },
  { id: 'YOUTUBE', icon: '🔴', name: 'YouTube Shorts' }
]

const unpublishedRenderedCount = computed(() => renderedVideos.value.filter(v => !v.is_published).length)
const publishedRenderedCount = computed(() => renderedVideos.value.filter(v => v.is_published).length)

const filteredRenderedVideos = computed(() => {
  let list = renderedVideos.value
  if (publishStatusFilter.value === 'UNPUBLISHED') {
    list = list.filter(v => !v.is_published)
  } else if (publishStatusFilter.value === 'PUBLISHED') {
    list = list.filter(v => v.is_published)
  }
  if (renderedSearchQuery.value.trim()) {
    const q = renderedSearchQuery.value.toLowerCase().trim()
    list = list.filter(v =>
      (v.title || '').toLowerCase().includes(q) ||
      (v.caption || '').toLowerCase().includes(q)
    )
  }
  return list
})

const getCardPlatformTab = (videoId: string) => {
  return cardPlatformTab.value[videoId] || 'tiktok'
}

const setCardPlatformTab = (videoId: string, key: string) => {
  cardPlatformTab.value[videoId] = key
}

const getPlatformCaptionText = (item: any, platformKey: string) => {
  if (platformKey === 'tiktok' && item.caption_tiktok) return item.caption_tiktok
  if (platformKey === 'shopee' && item.caption_shopee) return item.caption_shopee
  if (platformKey === 'facebook' && item.caption_facebook) return item.caption_facebook
  if (platformKey === 'youtube' && item.caption_youtube) return item.caption_youtube
  return item.caption || getDefaultCaption(item.title)
}

const copyCardCaption = (videoId: string, text: string) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  copiedCardId.value = videoId
  setTimeout(() => {
    if (copiedCardId.value === videoId) copiedCardId.value = null
  }, 2000)
}

const toggleSelectRendered = (id: string) => {
  const idx = selectedRenderedIds.value.indexOf(id)
  if (idx > -1) selectedRenderedIds.value.splice(idx, 1)
  else selectedRenderedIds.value.push(id)
}

const toggleRenderedPublishStatus = async (item: any) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/rendered/${item.id}/toggle-publish/`, {
      method: 'POST',
      headers: workspaceHeaders.value
    })
    item.is_published = res?.is_published ?? !item.is_published
    await refreshRendered()
  } catch (err: any) {
    alert('Lỗi cập nhật trạng thái đăng: ' + (err?.data?.error || err?.message))
  }
}

const deleteSingleRendered = async (item: any) => {
  if (!confirm(`Xóa video thành phẩm "${item.title}"?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/rendered/${item.id}/`, {
      method: 'DELETE',
      headers: workspaceHeaders.value
    })
    selectedRenderedIds.value = selectedRenderedIds.value.filter(id => id !== item.id)
    await refreshRendered()
  } catch (err: any) {
    alert('Lỗi xóa video thành phẩm: ' + (err?.data?.error || err?.message))
  }
}

const bulkDeleteRendered = async () => {
  if (selectedRenderedIds.value.length === 0) return
  if (!confirm(`Xóa ${selectedRenderedIds.value.length} video thành phẩm đã chọn?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/rendered/bulk-delete/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { ids: selectedRenderedIds.value }
    })
    selectedRenderedIds.value = []
    await refreshRendered()
  } catch (err: any) {
    alert('Lỗi xóa hàng loạt: ' + (err?.data?.error || err?.message))
  }
}

const regenerate4CaptionsForVideo = async (item: any, channel = 'all') => {
  regeneratingCaptionId.value = item.id
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/generate-captions/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { video_id: item.id, channel }
    })
    if (res) {
      if (channel === 'all' || channel === 'tiktok') item.caption_tiktok = res.caption_tiktok || res.captions?.tiktok || item.caption_tiktok
      if (channel === 'all' || channel === 'shopee') item.caption_shopee = res.caption_shopee || res.captions?.shopee || item.caption_shopee
      if (channel === 'all' || channel === 'facebook') item.caption_facebook = res.caption_facebook || res.captions?.facebook || item.caption_facebook
      if (channel === 'all' || channel === 'youtube') item.caption_youtube = res.caption_youtube || res.captions?.youtube || item.caption_youtube
    }
    await refreshRendered()
  } catch (err: any) {
    alert('Lỗi khi AI viết lại caption: ' + (err?.data?.error || err?.message))
  } finally {
    regeneratingCaptionId.value = null
  }
}

// Modal Đăng Đa Kênh & Gắn Giỏ Hàng Ngay (Lấy Giỏ Hàng E2E từ Cấu Hình Shop + Chọn Thời Gian Hẹn Giờ)
const quickPublishVideo = ref<any>(null)
const quickPublishPlatforms = ref<string[]>(['TIKTOK', 'SHOPEE', 'FACEBOOK', 'YOUTUBE'])
const modalCaptionTikTok = ref('')
const modalCaptionShopee = ref('')
const modalCaptionFacebook = ref('')
const modalCaptionYoutube = ref('')
const quickPublishingLoading = ref(false)
const quickPublishFeedback = ref('')
const regeneratingChannel = ref<string | null>(null)

// Chế độ thời gian đăng: 'now' (Đăng ngay) | 'schedule' (Hẹn giờ)
const quickPublishTimeMode = ref<'now' | 'schedule' | 'slots'>('now')
const nextSlotInfo = ref<{ slots: string[]; next_slot: string | null; next_slot_label: string | null }>({ slots: [], next_slot: null, next_slot_label: null })

const loadNextSlot = async () => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/next-slot/`, { headers: workspaceHeaders.value, params: { platforms: (quickPublishPlatforms.value || []).join(',') } })
    nextSlotInfo.value = { slots: res?.slots || [], next_slot: res?.next_slot || null, next_slot_label: res?.next_slot_label || null }
  } catch {
    nextSlotInfo.value = { slots: [], next_slot: null, next_slot_label: null }
  }
}

// Mặc định chọn "Đăng Theo Khung Giờ" khi shop đã cấu hình khung giờ; chưa có thì dùng "Đăng Ngay"
const applyDefaultQuickMode = async () => {
  quickPublishTimeMode.value = 'now'
  await loadNextSlot()
  quickPublishTimeMode.value = nextSlotInfo.value.slots.length ? 'slots' : 'now'
}

watch(() => [...(quickPublishPlatforms.value || [])], () => {
  if (quickPublishTimeMode.value === 'slots') loadNextSlot()
})

const enableQuickSlotsMode = async () => {
  quickPublishTimeMode.value = 'slots'
  await loadNextSlot()
}
const quickScheduleDate = ref('')
const quickScheduleTime = ref('19:30')

const enableQuickScheduleMode = () => {
  quickPublishTimeMode.value = 'schedule'
  if (!quickScheduleDate.value) {
    const today = new Date()
    const yyyy = today.getFullYear()
    const mm = String(today.getMonth() + 1).padStart(2, '0')
    const dd = String(today.getDate()).padStart(2, '0')
    quickScheduleDate.value = `${yyyy}-${mm}-${dd}`
  }
  if (!quickScheduleTime.value) {
    quickScheduleTime.value = '19:30'
  }
}

const quickWeekDayOptions = computed(() => {
  const days = []
  const dayNames = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7']
  const now = new Date()
  for (let i = 0; i < 7; i++) {
    const d = new Date(now)
    d.setDate(now.getDate() + i)
    const yyyy = d.getFullYear()
    const mm = String(d.getMonth() + 1).padStart(2, '0')
    const dd = String(d.getDate()).padStart(2, '0')
    const dateStr = `${yyyy}-${mm}-${dd}`
    const shortLabel = i === 0 ? 'Hôm Nay' : i === 1 ? 'Ngày Mai' : dayNames[d.getDay()]
    days.push({
      dateStr,
      shortLabel,
      dateFormatted: `${dd}/${mm}`
    })
  }
  return days
})

const formattedQuickSchedulePreview = computed(() => {
  if (!quickScheduleDate.value) return 'Chưa chọn ngày'
  const parts = quickScheduleDate.value.split('-')
  if (parts.length !== 3) return `${quickScheduleTime.value || '19:30'} - ${quickScheduleDate.value}`
  const [yyyy, mm, dd] = parts
  const d = new Date(Number(yyyy), Number(mm) - 1, Number(dd))
  const fullDayNames = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy']
  const dayLabel = fullDayNames[d.getDay()] || ''
  return `${quickScheduleTime.value || '19:30'} - ${dayLabel}, ngày ${dd}/${mm}/${yyyy}`
})

const fitCaptionMax150 = (raw: string) => {
  if (!raw || raw.length <= 150) return raw
  const words = raw.trim().split(/\s+/)
  const bodyWords = words.filter(w => !w.startsWith('#'))
  const tagWords = words.filter(w => w.startsWith('#'))
  let body = bodyWords.join(' ').trim()
  if (body.length > 149) {
    let trimmed = ''
    for (const w of bodyWords) {
      if ((trimmed + ' ' + w).trim().length <= 148) trimmed = (trimmed + ' ' + w).trim()
      else break
    }
    return trimmed + '!'
  }
  let res = body
  for (const tag of tagWords) {
    if ((res + ' ' + tag).length <= 150) res += ' ' + tag
  }
  return res.trim()
}

const trimModalCaption150 = (target: 'tiktok' | 'shopee') => {
  if (target === 'tiktok' && modalCaptionTikTok.value.length > 150) {
    modalCaptionTikTok.value = fitCaptionMax150(modalCaptionTikTok.value)
  } else if (target === 'shopee' && modalCaptionShopee.value.length > 150) {
    modalCaptionShopee.value = fitCaptionMax150(modalCaptionShopee.value)
  }
}

const openQuickPublishModal = (video: any) => {
  quickPublishVideo.value = video
  quickPublishFeedback.value = ''
  quickPublishTimeMode.value = 'now'
  applyDefaultQuickMode()
  const today = new Date()
  quickScheduleDate.value = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
  quickScheduleTime.value = '19:30'

  modalCaptionTikTok.value = fitCaptionMax150(video.caption_tiktok || video.caption || getDefaultCaption(video.title))
  modalCaptionShopee.value = fitCaptionMax150(video.caption_shopee || video.caption || getDefaultCaption(video.title))
  modalCaptionFacebook.value = video.caption_facebook || video.caption || getDefaultCaption(video.title)
  modalCaptionYoutube.value = video.caption_youtube || video.caption || getDefaultCaption(video.title)
}

const toggleQuickPublishPlatform = (platId: string) => {
  const idx = quickPublishPlatforms.value.indexOf(platId)
  if (idx > -1) quickPublishPlatforms.value.splice(idx, 1)
  else quickPublishPlatforms.value.push(platId)
}

const regenerateSingleModalCaption = async (channel: 'tiktok' | 'shopee' | 'facebook' | 'youtube' | 'all') => {
  if (!quickPublishVideo.value) return
  regeneratingChannel.value = channel
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/generate-captions/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: { video_id: quickPublishVideo.value.id, channel }
    })
    if (res) {
      if (channel === 'all' || channel === 'tiktok') {
        modalCaptionTikTok.value = fitCaptionMax150(res.caption_tiktok || res.captions?.tiktok || modalCaptionTikTok.value)
      }
      if (channel === 'all' || channel === 'shopee') {
        modalCaptionShopee.value = fitCaptionMax150(res.caption_shopee || res.captions?.shopee || modalCaptionShopee.value)
      }
      if (channel === 'all' || channel === 'facebook') {
        modalCaptionFacebook.value = res.caption_facebook || res.captions?.facebook || modalCaptionFacebook.value
      }
      if (channel === 'all' || channel === 'youtube') {
        modalCaptionYoutube.value = res.caption_youtube || res.captions?.youtube || modalCaptionYoutube.value
      }
    }
    await refreshRendered()
  } catch (err: any) {
    alert('Lỗi khi AI viết lại caption: ' + (err?.data?.error || err?.message))
  } finally {
    regeneratingChannel.value = null
  }
}

const executeQuickPublishNow = async () => {
  if (!quickPublishVideo.value || quickPublishPlatforms.value.length === 0) return
  quickPublishingLoading.value = true
  quickPublishFeedback.value = ''
  try {
    const p = activeProfile.value
    const finalTikTokId = String(p?.default_product_id || '1729384756').trim()
    const finalTikTokTitle = String(p?.default_product_title || 'Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung').trim()
    const finalShopeeId = String(p?.default_shopee_product_id || p?.default_product_id || '2481920394').trim()
    const finalShopeeTitle = String(p?.default_shopee_product_title || p?.default_product_title || 'Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung').trim()

    let scheduledIso: string | null = null
    if (quickPublishTimeMode.value === 'schedule' && quickScheduleDate.value) {
      scheduledIso = `${quickScheduleDate.value}T${quickScheduleTime.value || '19:30'}:00`
    }

    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/publish-now/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {
        video_id: quickPublishVideo.value.id,
        platforms: quickPublishPlatforms.value,
        scheduled_at: scheduledIso,
        schedule_mode: quickPublishTimeMode.value === 'slots' ? 'auto_slot' : undefined,
        caption_tiktok: modalCaptionTikTok.value,
        caption_shopee: modalCaptionShopee.value,
        caption_facebook: modalCaptionFacebook.value,
        caption_youtube: modalCaptionYoutube.value,
        caption_ecommerce: modalCaptionTikTok.value,
        caption_social: modalCaptionFacebook.value,
        tiktok_product: {
          product_id: finalTikTokId,
          product_title: finalTikTokTitle,
          product_url: p?.tiktok_shop_url || ''
        },
        shopee_product: {
          product_id: finalShopeeId,
          product_title: finalShopeeTitle,
          product_url: p?.shopee_shop_url || ''
        },
        attached_product: {
          product_id: finalTikTokId,
          product_title: finalTikTokTitle
        }
      }
    })

    // Đánh dấu video thành phẩm là đã đăng nếu chưa đánh dấu
    if (!quickPublishVideo.value.is_published) {
      await $fetch(`${apiBase}/api/v1/videos/rendered/${quickPublishVideo.value.id}/toggle-publish/`, {
        method: 'POST',
        headers: workspaceHeaders.value
      }).catch(() => {})
    }

    const modeMsg = quickPublishTimeMode.value === 'schedule'
      ? `⏰ Đã đặt lịch hẹn giờ (${formattedQuickSchedulePreview.value}) lên ${quickPublishPlatforms.value.length} kênh!`
      : quickPublishTimeMode.value === 'slots'
      ? `🎯 Đã đặt vào khung giờ ${res?.task?.scheduled_at ? new Date(res.task.scheduled_at).toLocaleString('vi-VN') : ''} lên ${quickPublishPlatforms.value.length} kênh!`
      : `✅ ${res?.message || `Đã xuất bản video thành công lên ${quickPublishPlatforms.value.length} kênh!`}`
    quickPublishFeedback.value = modeMsg
    await refreshRendered()
  } catch (err: any) {
    quickPublishFeedback.value = `❌ Lỗi khi xuất bản đa kênh: ${err?.data?.error || err?.message}`
  } finally {
    quickPublishingLoading.value = false
  }
}

// Trimmer
const trimmerClip = ref<any>(null)
const trimmerType = ref('raw')
const trimStart = ref(0)
const trimEnd = ref(3.6)
const trimLoading = ref(false)

const openTrimmerFromFactory = (clip: any, type = 'raw') => {
  trimmerType.value = type
  trimmerClip.value = clip
  trimStart.value = 0
  trimEnd.value = Number((clip.duration || 3.6).toFixed(1))
}

const closeTrimmer = () => {
  trimmerClip.value = null
}

const executeTrim = async (replaceOriginal = true) => {
  if (!trimmerClip.value) return
  trimLoading.value = true
  try {
    await $fetch(`${apiBase}/api/v1/videos/raw/${trimmerClip.value.id}/trim/`, {
      method: 'POST',
      headers: workspaceHeaders.value,
      body: {
        start_time: trimStart.value,
        end_time: trimEnd.value,
        replace_original: replaceOriginal
      }
    })
    closeTrimmer()
    await refreshRaw()
  } catch (err: any) {
    alert('Lỗi khi cắt clip: ' + (err.data?.error || err.message))
  } finally {
    trimLoading.value = false
  }
}

const refreshAllData = async () => {
  await Promise.all([refreshRaw(), refreshRendered()])
}

const startPolling = () => {
  if (pollTimer) return
  pollTimer = setInterval(async () => {
    await refreshRendered()
    const list = renderedData.value?.results || renderedData.value || []
    if (list.length > 0) {
      remixResult.value = list[0]
    }
  }, 3000)
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

watch(workspaceVersion, async () => {
  selectedIds.value = []
  selectedRenderedIds.value = []
  await refreshAllData()
})

onMounted(() => {
  fetchVoices()
  if (route.query.tab === 'publish_products') {
    mainScreen.value = 'publish_products'
  } else if (route.query.topic || route.query.tab === 'make_video') {
    mainScreen.value = 'make_video'
    if (route.query.topic) {
      flowKeywordsList.value = String(route.query.topic)
    }
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>
