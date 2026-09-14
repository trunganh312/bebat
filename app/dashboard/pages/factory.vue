<template>
  <div class="max-w-6xl mx-auto space-y-8">
    <!-- TITLE -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h2 class="text-2xl font-black text-white flex items-center">
          <span class="mr-2.5">🎬</span> Xưởng Sản Xuất Video — Bể Bạt Trọng Trung
        </h2>
        <p class="text-slate-400 text-sm mt-1">
          Cắt lát <strong>4.0s – 7.0s</strong> mượt mà không bị giật, xáo trộn lách bản quyền, chuẩn hóa dọc điện thoại 9:16 Full HD, thuyết minh thương hiệu bạt <strong>5 ZEM (0.5mm)</strong>, CTA nhấp giỏ hàng TikTok Shop!
        </p>
      </div>
      <div class="flex items-center space-x-2 text-xs font-bold px-3.5 py-2 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
        <span>🛡️ Bạt PVC 2 Lớp Dày 5 Zem (0.5mm)</span>
      </div>
    </div>

    <!-- 4 TÍNH NĂNG CỐT LÕI (TABS) -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6">
      <div class="flex border-b border-slate-800 space-x-2 pb-4 overflow-x-auto text-xs font-bold">
        <button
          v-for="t in tabs"
          :key="t.id"
          @click="activeTab = t.id"
          class="px-4 py-2.5 rounded-xl transition-all flex items-center space-x-2 whitespace-nowrap"
          :class="activeTab === t.id ? 'bg-emerald-500 text-slate-950 shadow-md shadow-emerald-500/20' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
        >
          <span>{{ t.icon }}</span>
          <span>{{ t.label }}</span>
        </button>
      </div>

      <!-- TAB 1: UP NHIỀU VIDEO TỪ MÁY (LƯU THẲNG VÀO KHO) -->
      <div v-if="activeTab === 'upload'" class="pt-6 space-y-5">
        <div class="border-2 border-dashed border-slate-800 hover:border-emerald-500/50 rounded-2xl p-8 text-center transition-all">
          <input type="file" multiple accept="video/mp4,video/mov,video/mkv" @change="handleFileUpload" id="multi_upload" class="hidden" />
          <label for="multi_upload" class="cursor-pointer space-y-2 block">
            <span class="text-4xl block">📤</span>
            <p class="text-sm font-bold text-white">Kéo thả hoặc Bấm để tải nhiều clip lên Kho Video</p>
            <p class="text-xs text-slate-400">Hỗ trợ các clip quay thực tế xưởng may bạt, ao nuôi lươn, nuôi ốc (.mp4, .mov) — Tự động lưu vào Kho</p>
          </label>
        </div>
        <div v-if="uploadStatus" class="text-xs p-3 rounded-xl bg-emerald-500/10 text-emerald-300 font-semibold border border-emerald-500/20">
          {{ uploadStatus }}
        </div>
      </div>

      <!-- TAB 2: UP NHIỀU LINK TIKTOK (BÓC LOGO -> TỰ TRỘN HOẶC LƯU VÀO KHO) -->
      <div v-if="activeTab === 'tiktok'" class="pt-6 space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-300">
            Dán danh sách liên kết video TikTok (Mỗi dòng 1 link):
          </label>
          <p class="text-[11px] text-slate-400 mt-0.5">
            Hệ thống tự động tải tốc độ cao, bóc sạch logo watermark và cắt bỏ outro 2s đen cuối clip.
          </p>
        </div>

        <textarea
          v-model="tiktokUrls"
          rows="4"
          placeholder="https://www.tiktok.com/@user/video/1234567890&#10;https://vt.tiktok.com/ZSxxxxxx/&#10;..."
          class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3.5 text-xs text-slate-200 font-mono focus:border-emerald-500 focus:outline-none"
        ></textarea>

        <div class="flex flex-wrap items-center gap-3">
          <!-- NÚT 1: TẢI & TỰ ĐỘNG CẮT TRỘN COOK LUÔN (1-CLICK PIPELINE) -->
          <button
            @click="downloadBatchTikTok(true)"
            :disabled="tiktokLoading"
            class="px-5 py-3 bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-slate-950 font-black rounded-xl text-xs shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-2 cursor-pointer"
          >
            <span v-if="tiktokLoading" class="animate-spin">⏳</span>
            <span v-else>🚀</span>
            <span>TẢI VỀ & TỰ ĐỘNG CẮT TRỘN VIDEO LUÔN (1-CLICK PIPELINE)</span>
          </button>

          <!-- NÚT 2: CHỈ TẢI VÀO KHO -->
          <button
            @click="downloadBatchTikTok(false)"
            :disabled="tiktokLoading"
            class="px-4 py-3 bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-700 text-xs font-semibold rounded-xl transition-all flex items-center space-x-2 cursor-pointer"
          >
            <span>📁</span>
            <span>Chỉ Tải Vào Kho (Để tự chọn cắt ghép sau)</span>
          </button>
        </div>

        <p class="text-[11px] text-slate-400">
          💡 <strong>Quy trình tự trộn (1-Click):</strong> Bấm <strong>"TẢI VỀ & TỰ ĐỘNG CẮT TRỘN VIDEO LUÔN"</strong> để máy tự động bóc logo ➔ Cắt lát ngẫu nhiên 4-7s ➔ Xáo trộn thứ tự lách bản quyền ➔ Lồng giọng AI Bể Bạt Trọng Trung 5 Zem ➔ Cook ra video Full HD 9:16 chạy ngầm trong máy!
        </p>

        <p v-if="tiktokMsg" class="text-xs p-3 rounded-xl border" :class="tiktokMsg.startsWith('✅') ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20' : 'bg-rose-500/10 text-rose-300 border-rose-500/20'">
          {{ tiktokMsg }}
        </p>
      </div>

      <!-- TAB 3: CRAWL VIDEO VỚI 2 CHẾ ĐỘ (TỰ ĐỘNG & KÊNH ĐỐI THỦ) -->
      <div v-if="activeTab === 'crawl'" class="pt-6 space-y-5">
        <!-- BỘ CHUYỂN ĐỔI 2 CHẾ ĐỘ CRAWL -->
        <div class="flex items-center space-x-3 p-1.5 bg-slate-900 rounded-xl w-fit border border-slate-800 text-xs font-bold">
          <button
            type="button"
            @click="crawlMode = 'auto'"
            class="px-4 py-2 rounded-lg transition-all flex items-center space-x-2"
            :class="crawlMode === 'auto' ? 'bg-emerald-500 text-slate-950 shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            <span>🕷️</span>
            <span>Chế độ 1: Cào Tự Động Theo Ngành</span>
          </button>
          <button
            type="button"
            @click="crawlMode = 'competitor'"
            class="px-4 py-2 rounded-lg transition-all flex items-center space-x-2"
            :class="crawlMode === 'competitor' ? 'bg-emerald-500 text-slate-950 shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            <span>🎯</span>
            <span>Chế độ 2: Cào Kênh Đối Thủ (Video Nhà Khác)</span>
          </button>
        </div>

        <!-- FORM CHẾ ĐỘ 1: CÀO TỰ ĐỘNG -->
        <div v-if="crawlMode === 'auto'" class="space-y-2">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div class="md:col-span-2">
              <label class="block text-xs font-bold text-slate-300 mb-1">
                Điền cụm từ tìm kiếm (hoặc dán link search TikTok):
              </label>
              <input
                type="text"
                v-model="crawlKeyword"
                class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
                placeholder="bể bạt, bể bạt nuôi lươn, nuôi ốc nhồi..."
              />
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-300 mb-1">Số clip cần cào (Không giới hạn):</label>
              <input
                type="number"
                v-model.number="crawlCount"
                min="1"
                max="1000"
                placeholder="VD: 10, 30, 100, 500..."
                class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>
          <div v-if="generatedSearchUrl" class="text-[11px] text-emerald-400 font-mono bg-slate-900/80 px-3 py-2 rounded-xl border border-slate-800 flex items-center justify-between">
            <span class="truncate">🔗 Link TikTok Search tự động nối: <strong>{{ generatedSearchUrl }}</strong></span>
            <span class="text-xs text-slate-400 whitespace-nowrap ml-2">🛡️ Lọc trùng 100%</span>
          </div>
        </div>

        <!-- FORM CHẾ ĐỘ 2: CÀO KÊNH ĐỐI THỦ -->
        <div v-else class="space-y-2">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div class="md:col-span-2">
              <label class="block text-xs font-bold text-slate-300 mb-1">
                Link kênh TikTok hoặc @username của nhà khác / đối thủ:
              </label>
              <input
                type="text"
                v-model="competitorChannel"
                class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-200 font-mono focus:border-emerald-500 focus:outline-none"
                placeholder="https://www.tiktok.com/@bebatthinhtheu hoặc @tongkhobatluoiminhkhang..."
              />
              <div class="flex flex-wrap items-center justify-between mt-2 gap-2 px-1">
                <span class="text-[11px] text-slate-400 font-semibold">Chọn nhanh kênh đối thủ:</span>
                <div class="flex items-center space-x-2">
                  <button
                    type="button"
                    @click="competitorChannel = 'https://www.tiktok.com/@bebatthinhtheu'"
                    class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition-all cursor-pointer"
                    :class="competitorChannel.includes('@bebatthinhtheu') ? 'bg-teal-500/20 text-teal-300 border-teal-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
                  >
                    🎯 @bebatthinhtheu
                  </button>
                  <button
                    type="button"
                    @click="competitorChannel = 'https://www.tiktok.com/@tongkhobatluoiminhkhang'"
                    class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition-all cursor-pointer"
                    :class="competitorChannel.includes('@tongkhobatluoiminhkhang') ? 'bg-blue-500/20 text-blue-300 border-blue-500/50' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
                  >
                    🎯 @tongkhobatluoiminhkhang
                  </button>
                </div>
              </div>
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-300 mb-1">Số clip muốn cào về (Không giới hạn):</label>
              <input
                type="number"
                v-model.number="crawlCount"
                min="1"
                max="1000"
                placeholder="VD: 10, 30, 100, 500..."
                class="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
              />
            </div>
          </div>
          <div v-if="generatedCompetitorUrl" class="text-[11px] text-teal-300 font-mono bg-slate-900/80 px-3 py-2 rounded-xl border border-slate-800 flex items-center justify-between">
            <span class="truncate">🎯 Link quét kênh đối thủ: <strong>{{ generatedCompetitorUrl }}</strong></span>
            <span class="text-xs text-emerald-400 whitespace-nowrap ml-2">🛡️ Cuộn tự động & Lọc trùng 100%</span>
          </div>
        </div>


        <div class="flex flex-wrap items-center gap-3">
          <button
            @click="crawlVideos"
            :disabled="crawlLoading"
            class="px-5 py-2.5 bg-slate-800 hover:bg-slate-700 text-emerald-400 border border-slate-700 text-xs font-bold rounded-xl transition-all flex items-center space-x-2"
          >
            <span v-if="crawlLoading" class="animate-spin">⏳</span>
            <span v-else>{{ crawlMode === 'competitor' ? '🎯' : '🕷️' }}</span>
            <span>
              {{ crawlMode === 'competitor' ? 'Bắt Đầu Cào Video Kênh Đối Thủ Vào Kho (Chạy Ngầm)' : 'Bắt Đầu Cào Video Sạch Không Logo Vào Kho (Chạy Ngầm)' }}
            </span>
          </button>
          <a
            href="http://localhost:8000/admin/core/dynamicconstant/"
            target="_blank"
            class="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 text-teal-300 border border-teal-500/30 text-xs font-semibold rounded-xl transition-all flex items-center space-x-1.5"
          >
            <span>⚡</span>
            <span>Cấu Hình Nguồn Cào / Hằng Số Động (Admin)</span>
          </a>
        </div>

        <div v-if="crawlMsg" class="text-xs p-3.5 rounded-xl border" :class="crawlMsg.startsWith('✅') ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30' : 'bg-rose-500/10 text-rose-300 border-rose-500/30'">
          {{ crawlMsg }}
        </div>
      </div>

      <!-- TAB 4: FLOW ĐI NGỦ (OVERNIGHT AUTOMATION) -->
      <div v-if="activeTab === 'sleep'" class="pt-6 space-y-6">
        <div class="bg-gradient-to-r from-emerald-950/40 via-slate-900 to-slate-900 border border-emerald-500/20 p-6 rounded-2xl shadow-xl">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div class="flex items-center space-x-2 text-emerald-400 font-bold text-sm">
              <span class="text-xl">🌙</span>
              <span class="tracking-wide uppercase">Tính Năng Flow Đi Ngủ — Bể Bạt Trọng Trung</span>
            </div>
            <span class="text-[11px] bg-emerald-500/20 text-emerald-300 font-semibold px-2.5 py-1 rounded-full border border-emerald-500/30 inline-block w-fit">
              ⚡ Treo Máy Cả Đêm — Tự Động 100%
            </span>
          </div>

          <p class="text-xs text-slate-300 mt-2 leading-relaxed">
            Cài đặt 1 lần rồi an tâm tắt màn hình đi ngủ! Hệ thống tự động:
            <strong>Quét cào clip theo List từ khóa & List kênh đối thủ ➔ Lưu nguyên liệu vào kho ➔ Bốc ngẫu nhiên K clip nguồn để xào trộn ➔ Cắt lát đổi hash lách TikTok ➔ Đè giọng AI Trọng Trung ➔ Đóng gói Full Caption SEO & 5 Hashtags</strong>. Sáng dậy vào <NuxtLink to="/footage" class="text-emerald-400 underline font-semibold">Kho Video</NuxtLink> là có sẵn video chỉ việc copy caption đăng TikTok Shop!
          </p>

          <!-- 5 CẤU HÌNH TRỌNG TÂM CỦA FLOW ĐI NGỦ -->
          <div class="mt-6 space-y-5">
            <!-- HÀNG 1: 3 THÔNG SỐ CỐT LÕI (Tổng số video - 1 video trộn từ mấy video - Độ dài) -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
              <!-- Cấu hình 1: Tổng số video cần cook -->
              <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center">
                    <span class="mr-1.5 text-emerald-400">1.</span> Tổng số video cần cook:
                  </label>
                  <span class="text-xs font-black text-emerald-400">{{ flowVideoCount }} video</span>
                </div>
                <div class="flex items-center space-x-2">
                  <button
                    v-for="cnt in [3, 5, 10, 20]"
                    :key="cnt"
                    type="button"
                    @click="flowVideoCount = cnt"
                    class="flex-1 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer"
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
                  class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2 text-xs text-slate-200 mt-1"
                  placeholder="Hoặc nhập số lượng tùy thích..."
                />
              </div>

              <!-- Cấu hình 2: 1 video trộn từ mấy video -->
              <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center">
                    <span class="mr-1.5 text-emerald-400">2.</span> 1 video trộn từ mấy video:
                  </label>
                  <span class="text-xs font-black text-teal-400">{{ flowSourcesPerVideo }} clip</span>
                </div>
                <div class="flex items-center space-x-2">
                  <button
                    v-for="srcCount in [2, 3, 4, 5]"
                    :key="srcCount"
                    type="button"
                    @click="flowSourcesPerVideo = srcCount"
                    class="flex-1 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer"
                    :class="flowSourcesPerVideo === srcCount ? 'bg-teal-500/20 border-teal-500 text-teal-300' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'"
                  >
                    {{ srcCount }} clip
                  </button>
                </div>
                <p class="text-[10px] text-slate-400 leading-tight">
                  ⚡ Mỗi video thành phẩm sẽ bốc ngẫu nhiên {{ flowSourcesPerVideo }} clip khác nhau trong kho để cắt lát xào trộn, đảm bảo không trùng lặp.
                </p>
              </div>

              <!-- Cấu hình 3: Độ dài mỗi video -->
              <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center">
                    <span class="mr-1.5 text-emerald-400">3.</span> Độ dài mỗi video:
                  </label>
                  <span class="text-xs font-black text-amber-400">{{ flowDuration }} giây</span>
                </div>
                <div class="flex items-center space-x-1.5">
                  <button
                    v-for="d in [15, 30, 40, 60]"
                    :key="d"
                    type="button"
                    @click="flowDuration = d"
                    class="flex-1 py-1.5 rounded-lg text-xs font-bold border transition-all cursor-pointer"
                    :class="flowDuration === d ? 'bg-amber-500/20 border-amber-500 text-amber-300' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'"
                  >
                    {{ d }}s
                  </button>
                </div>
                <p class="text-[10px] text-slate-400 leading-tight">
                  ⏱️ AI Gemini tự động căn chỉnh số từ kịch bản vừa vặn {{ flowDuration }} giây đọc.
                </p>
              </div>
            </div>

            <!-- HÀNG 2: LIST TỪ KHÓA & LIST ĐỐI THỦ -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <!-- Cấu hình 4: List từ khóa -->
              <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center">
                    <span class="mr-1.5 text-emerald-400">4.</span> List từ khóa cào clip (Mỗi dòng 1 từ):
                  </label>
                  <span class="text-[11px] text-emerald-400 font-mono">{{ parsedKeywordsCount }} từ khóa</span>
                </div>
                <textarea
                  v-model="flowKeywordsList"
                  rows="4"
                  class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 font-mono focus:border-emerald-500 focus:outline-none leading-relaxed resize-none"
                  placeholder="bể bạt nuôi cá&#10;bể bạt nuôi lươn không bùn&#10;bể bạt nuôi ốc bươu đen..."
                ></textarea>
                <div class="flex flex-wrap items-center gap-1.5 pt-1">
                  <span class="text-[10px] text-slate-400 font-semibold">Gợi ý nhanh:</span>
                  <button
                    v-for="kw in ['bể bạt nuôi cá', 'bể bạt nuôi lươn không bùn', 'bể bạt nuôi ốc nhồi', 'bể bạt pvc 5 zem', 'bể bạt may sẵn có van xả']"
                    :key="kw"
                    type="button"
                    @click="addKeywordToFlow(kw)"
                    class="text-[10px] bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-emerald-500/50 text-slate-300 px-2 py-0.5 rounded transition-all cursor-pointer"
                  >
                    + {{ kw }}
                  </button>
                </div>
              </div>

              <!-- Cấu hình 5: List đối thủ -->
              <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-xl space-y-2">
                <div class="flex items-center justify-between">
                  <label class="text-xs font-bold text-slate-200 flex items-center">
                    <span class="mr-1.5 text-emerald-400">5.</span> List kênh đối thủ (Mỗi dòng 1 link/kênh):
                  </label>
                  <span class="text-[11px] text-teal-400 font-mono">{{ parsedCompetitorsCount }} đối thủ</span>
                </div>
                <textarea
                  v-model="flowCompetitorsList"
                  rows="4"
                  class="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 font-mono focus:border-teal-500 focus:outline-none leading-relaxed resize-none"
                  placeholder="https://www.tiktok.com/@tongkhobatluoiminhkhang&#10;@bebatmientay&#10;@luoibatgiasi..."
                ></textarea>
                <div class="flex flex-wrap items-center gap-1.5 pt-1">
                  <span class="text-[10px] text-slate-400 font-semibold">Gợi ý nhanh:</span>
                  <button
                    v-for="comp in ['https://www.tiktok.com/@bebatthinhtheu', 'https://www.tiktok.com/@tongkhobatluoiminhkhang', '@bebatmientay', '@luoibatgiasi']"
                    :key="comp"
                    type="button"
                    @click="addCompetitorToFlow(comp)"
                    class="text-[10px] bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-teal-500/50 text-slate-300 px-2 py-0.5 rounded transition-all cursor-pointer"
                  >
                    + {{ comp.includes('@') ? '@' + comp.split('@')[1] : comp }}
                  </button>
                </div>
              </div>
            </div>

            <!-- HÀNG 3: GIỌNG ĐỌC & SỐ CLIP CÀO MỖI NGUỒN -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-semibold text-slate-400 mb-1">Giọng Đọc AI Thuyết Minh:</label>
                <select v-model="cookVoice" class="w-full bg-slate-950 border border-slate-800 rounded-xl p-2.5 text-xs text-slate-200 focus:border-emerald-500">
                  <option value="vi-VN-NamMinhNeural">Nam Miền Bắc (Nam Minh - Trầm ấm, uy tín, bán hàng cực tốt)</option>
                  <option value="vi-VN-HoaiMyNeural">Nữ Miền Bắc (Hoài My - Nhẹ nhàng, truyền cảm)</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-semibold text-slate-400 mb-1">Số clip cào mỗi nguồn (Làm giàu kho):</label>
                <input type="number" v-model.number="flowCrawlPerSource" min="1" max="15" class="w-full bg-slate-950 border border-slate-800 rounded-xl p-2.5 text-xs text-slate-200" />
              </div>
            </div>
          </div>

          <!-- NÚT KÍCH HOẠT FLOW ĐI NGỦ -->
          <button
            @click="triggerSleepFlow"
            :disabled="flowLoading"
            class="mt-6 w-full py-4 bg-gradient-to-r from-emerald-600 via-teal-500 to-emerald-500 hover:from-emerald-500 hover:to-teal-400 text-slate-950 font-black rounded-xl text-sm shadow-xl shadow-emerald-500/25 transition-all flex items-center justify-center space-x-2 cursor-pointer"
          >
            <span v-if="flowLoading" class="animate-spin text-lg">⏳</span>
            <span v-else class="text-lg">🌙</span>
            <span class="tracking-wide uppercase">KÍCH HOẠT FLOW ĐI NGỦ — TỰ ĐỘNG COOK {{ flowVideoCount }} VIDEO ({{ flowDuration }}s)</span>
          </button>
        </div>

        <!-- FLOW HISTORY & LOGS -->
        <div v-if="flowList.length > 0" class="space-y-3">
          <div class="flex items-center justify-between">
            <h4 class="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center">
              <span class="mr-1.5">📜</span> Lịch Sử Các Flow Đi Ngủ Đã Khởi Chạy:
            </h4>
            <button @click="refreshFlows" class="text-[11px] text-slate-400 hover:text-emerald-400 transition-colors">
              🔄 Làm mới
            </button>
          </div>

          <div class="grid grid-cols-1 gap-3">
            <div
              v-for="f in flowList"
              :key="f.id"
              class="p-4 rounded-xl bg-slate-900 border border-slate-800 hover:border-slate-700 transition-all flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs"
            >
              <div class="space-y-1">
                <div class="font-bold text-white flex items-center space-x-2">
                  <span>{{ f.name }}</span>
                  <span
                    class="px-2 py-0.5 rounded text-[10px] font-bold"
                    :class="f.status === 'COMPLETED' ? 'bg-emerald-500/20 text-emerald-300' : (f.status === 'FAILED' ? 'bg-rose-500/20 text-rose-300' : 'bg-amber-500/20 text-amber-300 animate-pulse')"
                  >
                    {{ f.status_display }}
                  </span>
                </div>
                <div class="text-slate-400 text-[11px] flex flex-wrap gap-x-4 gap-y-1">
                  <span>🎯 Tiến độ: <strong class="text-emerald-400">{{ f.created_videos_count }}/{{ f.video_count }}</strong> video</span>
                  <span>⏱️ Độ dài: <strong>{{ f.duration_per_video }}s</strong></span>
                  <span>🔀 Trộn: <strong>{{ f.sources_per_video || 3 }} clip</strong>/video</span>
                  <span v-if="f.keywords_list">🔍 Từ khóa: <strong>{{ f.keywords_list.split('\n').filter(Boolean).length }} từ</strong></span>
                  <span v-if="f.competitors_list">🎯 Đối thủ: <strong>{{ f.competitors_list.split('\n').filter(Boolean).length }} kênh</strong></span>
                </div>
              </div>

              <div class="flex items-center space-x-2 shrink-0">
                <button
                  @click="openFlowLog(f)"
                  class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all cursor-pointer"
                >
                  <span>📜</span>
                  <span>Xem Log</span>
                </button>
                <NuxtLink
                  to="/footage"
                  class="px-3 py-1.5 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 rounded-lg text-xs font-semibold flex items-center space-x-1.5 transition-all"
                >
                  <span>🎬</span>
                  <span>Kho Video</span>
                </NuxtLink>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- FOOTAGE SELECTOR (CHỌN VIDEO TỪ KHO ĐỂ GEN) -->
    <div class="bg-slate-950 border border-slate-800 p-6 rounded-2xl space-y-4">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
        <div>
          <h3 class="text-sm font-bold text-white flex items-center">
            <span class="mr-2">🗄️</span> Chọn Video Từ Kho Để Cắt Ghép (Footage Mixer)
          </h3>
          <p class="text-xs text-slate-400 mt-0.5">
            <span v-if="selectedVideoIds.length === 0" class="text-amber-400 font-semibold">
              ⚡ Đang chọn tự động TOÀN BỘ {{ rawVideos.length }} clip trong kho
            </span>
            <span v-else class="text-emerald-400 font-semibold">
              ✅ Đã chọn thủ công: {{ selectedVideoIds.length }} / {{ rawVideos.length }} clip trong kho
            </span>
          </p>
        </div>
        <div class="flex items-center space-x-2">
          <button
            type="button"
            @click="selectAllFootage"
            class="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white rounded-lg text-xs font-semibold border border-slate-700 transition-all"
          >
            ✓ Chọn Tất Cả ({{ rawVideos.length }})
          </button>
          <button
            type="button"
            @click="deselectAllFootage"
            class="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-400 hover:text-slate-200 rounded-lg text-xs font-semibold border border-slate-700 transition-all"
          >
            ✕ Bỏ Chọn
          </button>
        </div>
      </div>

      <!-- GRID CÁC VIDEO TRONG KHO -->
      <div v-if="rawVideos.length > 0" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3 max-h-72 overflow-y-auto pr-1">
        <div
          v-for="vid in rawVideos"
          :key="vid.id"
          @click="toggleVideoSelection(vid.id)"
          :class="[
            'p-3 rounded-xl border text-xs cursor-pointer transition-all flex flex-col justify-between space-y-2 select-none relative group',
            selectedVideoIds.includes(vid.id)
              ? 'bg-emerald-500/15 border-emerald-500/70 shadow-md shadow-emerald-950'
              : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 opacity-80'
          ]"
        >
          <div class="flex items-center justify-between">
            <input
              type="checkbox"
              :checked="selectedVideoIds.includes(vid.id)"
              @click.stop="toggleVideoSelection(vid.id)"
              class="w-4 h-4 accent-emerald-500 rounded cursor-pointer"
            />
            <div class="flex items-center space-x-1">
              <button
                type="button"
                @click.stop="previewRawVideo(vid)"
                class="px-1.5 py-0.5 bg-emerald-500/20 hover:bg-emerald-500 hover:text-slate-950 text-emerald-400 text-[10px] font-bold rounded border border-emerald-500/30 transition-all flex items-center space-x-0.5 cursor-pointer"
                title="Bấm để xem trước clip này"
              >
                <span>▶️ Xem</span>
              </button>
              <button
                type="button"
                @click.stop="openTrimmerFromFactory(vid)"
                class="px-1.5 py-0.5 bg-amber-500/20 hover:bg-amber-500 hover:text-slate-950 text-amber-300 text-[10px] font-bold rounded border border-amber-500/30 transition-all flex items-center space-x-0.5 cursor-pointer"
                title="Cắt bỏ đoạn thừa clip này"
              >
                <span>✂️</span>
              </button>
              <span class="text-[10px] font-mono text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded">
                ⏱️ {{ vid.duration ? vid.duration.toFixed(1) + 's' : 'Clip' }}
              </span>
            </div>
          </div>
          <div class="space-y-1">
            <p class="font-bold text-slate-200 line-clamp-2 text-[11px] leading-tight">
              {{ vid.title || 'Clip thô' }}
            </p>
            <p class="text-[10px] text-slate-500 truncate">
              📁 {{ vid.file ? vid.file.split('/').pop() : '' }}
            </p>
          </div>
        </div>
      </div>
      <div v-else class="p-8 text-center text-slate-500 text-xs border border-dashed border-slate-800 rounded-xl">
        Chưa có clip nào trong kho. Hãy Up video hoặc Crawl clip ở trên để nạp vào kho nhé!
      </div>
    </div>

    <!-- SECTION: COOK VIDEO & PREVIEW -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- CẤU HÌNH KỊCH BẢN & NÚT COOK (2 COLS) -->
      <div class="lg:col-span-2 space-y-6">
        <div class="bg-slate-950 border border-slate-800 p-6 rounded-2xl space-y-5">
          <div class="flex items-center justify-between">
            <h3 class="text-sm font-bold text-white uppercase tracking-wider flex items-center">
              <span>✍️</span>
              <span class="ml-2">Chủ Đề & Kịch Bản Video (Bạt 5 Zem)</span>
            </h3>
            <span class="text-xs text-emerald-400 font-semibold">
              {{ selectedVideoIds.length > 0 ? selectedVideoIds.length : rawVideos.length }} clip sẽ đem trộn
            </span>
          </div>

          <!-- GỢI Ý TIÊU ĐỀ CHUẨN SEO SẾP GIAO (TẶNG KÈM VAN XẢ ĐÁY) -->
          <div class="space-y-2">
            <div class="flex items-center justify-between">
              <label class="block text-xs font-bold text-amber-400 flex items-center space-x-1.5">
                <span>🎯</span>
                <span>Tiêu Đề Chuẩn SEO Sếp Giao (Khách Nhu Cầu Cao - Tặng Kèm Van Xả):</span>
              </label>
              <NuxtLink
                to="/ideas"
                class="px-2.5 py-1 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-500/40 text-[11px] font-bold transition-all flex items-center space-x-1"
              >
                <span>💡</span>
                <span>Máy Đẻ Content (11 Trụ Cột) →</span>
              </NuxtLink>
            </div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="(st, sIdx) in seoTitlesBoss"
                :key="'seo_' + sIdx"
                type="button"
                @click="customTopic = st"
                class="px-2.5 py-1.5 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 hover:text-amber-200 border border-amber-500/30 text-[11px] font-semibold transition-all text-left"
              >
                🎯 {{ st.length > 38 ? st.slice(0, 38) + '...' : st }}
              </button>
            </div>
          </div>

          <!-- GỢI Ý CHỦ ĐỀ CHUNG KHÁC -->
          <div>
            <div class="flex items-center justify-between mb-2">
              <label class="block text-xs font-semibold text-slate-400">Gợi ý chủ đề xưởng & kỹ thuật:</label>
              <button
                type="button"
                @click="customTopic = ''"
                class="px-2.5 py-1 rounded-lg bg-slate-900/60 hover:bg-rose-950/40 text-slate-400 hover:text-rose-300 border border-slate-800 text-[11px] transition-all"
              >
                ✕ Xóa chủ đề (Để AI tự sinh chung chung)
              </button>
            </div>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="(tip, idx) in generalTopics.slice(seoTitlesBoss.length)"
                :key="idx"
                type="button"
                @click="customTopic = tip"
                class="px-2.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-emerald-300 border border-slate-800 text-[11px] transition-all text-left"
              >
                {{ tip.length > 40 ? tip.slice(0, 40) + '...' : tip }}
              </button>
            </div>
          </div>

          <!-- Ô TỰ GHI CHỦ ĐỀ -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <label class="text-xs font-semibold text-slate-300">
                Chủ đề / Yêu cầu riêng cho video (Để trống nếu muốn AI làm chung chung):
              </label>
              <span class="text-[11px] text-slate-500 font-mono">Tùy chọn tự do</span>
            </div>
            <textarea
              v-model="customTopic"
              rows="3"
              class="w-full bg-slate-900 border border-slate-700 text-slate-200 text-sm rounded-xl p-3.5 focus:border-emerald-500 focus:outline-none placeholder-slate-500 leading-relaxed"
              placeholder="Nhập nội dung nếu anh muốn nhấn mạnh riêng (ví dụ: Bể bạt nuôi lươn không bùn tại Cà Mau...). Nếu để trống, hệ thống sẽ tự sinh kịch bản chung giới thiệu xưởng Bể Bạt Trọng Trung & bạt 5 zem 2 lớp bền bỉ 3-5 năm."
            ></textarea>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-slate-400 mb-1.5">
                Thời lượng video: <span class="text-emerald-400 font-bold">{{ durationSec }}s</span>
              </label>
              <input type="range" v-model.number="durationSec" min="15" max="60" step="5" class="w-full accent-emerald-500 cursor-pointer" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-400 mb-1.5">Giọng đọc AI:</label>
              <select v-model="cookVoice" class="w-full bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-xl p-2.5 focus:border-emerald-500 focus:outline-none">
                <option value="vi-VN-NamMinhNeural">Nam - Nam Minh (Hào sảng, uy tín, chuẩn nhà nông)</option>
                <option value="vi-VN-HoaiMyNeural">Nữ - Hoài My (Rõ ràng, truyền cảm)</option>
              </select>
            </div>
          </div>

          <!-- NÚT BẤM COOK CHẠY NỀN -->
          <button
            @click="cookManualRemix"
            :disabled="rawVideos.length === 0"
            class="w-full py-4 rounded-xl font-bold text-base transition-all flex items-center justify-center space-x-2 shadow-lg"
            :class="rawVideos.length === 0 ? 'bg-slate-800 text-slate-500 cursor-not-allowed' : 'bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-emerald-500/25 active:scale-[0.99] cursor-pointer'"
          >
            <span class="text-xl">🚀</span>
            <span>ĐƯA VÀO HÀNG ĐỢI SẢN XUẤT VIDEO (CHẠY NGẦM KHÔNG CẦN CHỜ)</span>
          </button>
          <p class="text-center text-[11px] text-slate-400">
            ⚡ Bạn có thể bấm tạo liên tiếp 5 – 10 video với nhiều chủ đề khác nhau, hệ thống sẽ tự động xếp hàng và xử lý ngầm trong máy!
          </p>
        </div>
      </div>

      <!-- RESULT PREVIEW (1 COL) -->
      <div class="bg-slate-950 border border-slate-800 p-6 rounded-2xl flex flex-col justify-between">
        <div>
          <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-4">Video Thành Phẩm Mới Nhất</h3>

          <div v-if="remixResult" class="space-y-4">
            <div class="aspect-[9/16] bg-black rounded-xl overflow-hidden border border-emerald-500/30 shadow-lg">
              <video :src="formatVideoUrl(remixResult.file_url || remixResult.file)" controls preload="metadata" playsinline class="w-full h-full object-cover"></video>
            </div>
            <div>
              <div class="flex items-center justify-between text-xs text-emerald-400 font-semibold mb-1">
                <span>{{ remixResult.duration ? remixResult.duration.toFixed(1) + 's' : '40.0s' }}</span>
                <span>{{ remixResult.slices_count || 0 }} phân đoạn 4-7s</span>
              </div>
              <h4 class="text-sm font-bold text-white line-clamp-2">{{ remixResult.title }}</h4>
            </div>
            <div class="grid grid-cols-2 gap-2">
              <a
                :href="formatVideoUrl(remixResult.file_url || remixResult.file)"
                download
                target="_blank"
                class="py-3 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-center text-xs rounded-xl shadow-md transition-all cursor-pointer flex items-center justify-center space-x-1"
              >
                <span>⬇️</span>
                <span>Tải Video MP4</span>
              </a>
              <button
                type="button"
                @click="openTrimmerFromFactory(remixResult, 'rendered')"
                class="py-3 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 font-bold text-center text-xs rounded-xl shadow-md transition-all cursor-pointer flex items-center justify-center space-x-1"
                title="Cắt lấy đoạn ưng ý, bỏ đoạn thừa của video cook này"
              >
                <span>✂️</span>
                <span>Cắt Video Cook</span>
              </button>
            </div>

            <!-- KHỐI CAPTION & HASHTAGS CHUẨN SEO CỦA SẾP -->
            <div class="p-3.5 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-bold text-amber-400 flex items-center space-x-1">
                  <span>📝</span>
                  <span>Caption & Hashtags Chuẩn SEO:</span>
                </span>
                <button
                  type="button"
                  @click="copyCaption(remixResult.caption || getDefaultCaption(remixResult.title))"
                  class="px-2.5 py-1 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 rounded-lg text-[11px] font-bold border border-amber-500/40 transition-all flex items-center space-x-1 cursor-pointer"
                >
                  <span>{{ captionCopied ? '✅ Đã Chép!' : '📋 Sao Chép Đăng Bài' }}</span>
                </button>
              </div>
              <textarea
                readonly
                rows="5"
                :value="remixResult.caption || getDefaultCaption(remixResult.title)"
                class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-[11px] text-slate-300 leading-relaxed font-sans resize-none focus:outline-none select-all"
              ></textarea>
            </div>
          </div>

          <div v-else class="py-20 text-center text-slate-600 border border-dashed border-slate-800 rounded-xl space-y-2">
            <span class="text-4xl block">📱</span>
            <p class="text-xs font-medium text-slate-400">Chưa có video được chọn xem trước.</p>
            <p class="text-[11px] text-slate-500">Các video sau khi hàng đợi chạy xong sẽ xuất hiện bên dưới hoặc bấm nút xem trực tiếp!</p>
          </div>
        </div>
      </div>
    </div>

    <!-- HÀNG ĐỢI CÔNG VIỆC CHẠY NỀN (JOBS QUEUE WIDGET) -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6 space-y-4">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
        <div class="flex items-center space-x-3">
          <span class="text-xl">⚡</span>
          <div>
            <h3 class="text-sm font-bold text-white flex items-center space-x-2">
              <span>Hàng Đợi Công Việc Chạy Nền (Jobs Queue)</span>
              <span v-if="activeJobCount > 0" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 animate-pulse">
                {{ activeJobCount }} đang chạy
              </span>
            </h3>
            <p class="text-xs text-slate-400 mt-0.5">
              Hệ thống xử lý đa luồng chạy ngầm: Tự động cập nhật tiến độ, không làm đơ trình duyệt.
            </p>
          </div>
        </div>
        <div class="flex items-center space-x-2 self-start sm:self-auto">
          <button
            v-if="jobList.length > 0"
            type="button"
            @click="clearAllJobs"
            class="px-3.5 py-1.5 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 hover:text-rose-200 rounded-xl text-xs font-semibold border border-rose-500/30 transition-all flex items-center space-x-1.5 cursor-pointer"
          >
            <span>🗑️</span>
            <span>Dọn sạch hàng đợi</span>
          </button>
          <button
            type="button"
            @click="refreshJobs"
            class="px-3.5 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white rounded-xl text-xs font-semibold border border-slate-700 transition-all flex items-center space-x-1.5 cursor-pointer"
          >
            <span>🔄</span>
            <span>Làm mới hàng đợi</span>
          </button>
        </div>
      </div>

      <!-- DANH SÁCH CÁC JOBS -->
      <div v-if="jobList.length > 0" class="space-y-3">
        <div
          v-for="job in jobList"
          :key="job.id"
          class="p-4 rounded-xl border transition-all text-xs space-y-2.5"
          :class="[
            job.status === 'PROCESSING' ? 'bg-slate-900/90 border-blue-500/40 shadow-sm shadow-blue-950' :
            job.status === 'COMPLETED' ? 'bg-slate-900/60 border-slate-800' :
            job.status === 'FAILED' ? 'bg-rose-950/20 border-rose-800/40' :
            'bg-slate-900/40 border-slate-800/80'
          ]"
        >
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div class="flex items-center space-x-2.5">
              <span class="text-base">
                {{ job.job_type === 'REMIX' ? '🎬' : job.job_type === 'BATCH_TIKTOK' ? '⚡' : job.job_type === 'CRAWL_COMPETITOR' ? '🎯' : '🕷️' }}
              </span>
              <div>
                <span class="font-bold text-white text-sm">{{ job.title }}</span>
                <span class="ml-2 text-[10px] text-slate-500 font-mono">
                  {{ formatTime(job.created_at) }}
                </span>
              </div>
            </div>

            <!-- TRẠNG THÁI BADGE -->
            <div class="flex items-center space-x-2">
              <span
                class="px-2.5 py-1 rounded-md text-[11px] font-bold"
                :class="[
                  job.status === 'COMPLETED' ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30' :
                  job.status === 'PROCESSING' ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30' :
                  job.status === 'FAILED' ? 'bg-rose-500/20 text-rose-300 border border-rose-500/30' :
                  'bg-amber-500/20 text-amber-300 border border-amber-500/30'
                ]"
              >
                {{ job.status_display }} ({{ job.progress }}%)
              </span>
            </div>
          </div>

          <!-- THANH TIẾN ĐỘ PROGRESS BAR -->
          <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
            <div
              class="h-full rounded-full transition-all duration-500 ease-out"
              :class="job.status === 'FAILED' ? 'bg-rose-500' : 'bg-gradient-to-r from-teal-500 to-emerald-400'"
              :style="{ width: `${Math.max(job.progress, 5)}%` }"
            ></div>
          </div>

          <!-- MÔ TẢ BƯỚC VÀ NÚT TÁC VỤ -->
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[11px]">
            <p class="text-slate-400 font-medium">
              <span v-if="job.status === 'PROCESSING'" class="inline-block animate-spin mr-1">⏳</span>
              <span>{{ job.progress_message || 'Đang xử lý...' }}</span>
            </p>

            <!-- NÚT XEM VIDEO HOẶC TẢI XUỐNG KHI HOÀN THÀNH -->
            <div v-if="job.status === 'COMPLETED' && job.result_data && (job.result_data.file || job.result_data.file_url)" class="flex flex-wrap items-center gap-2">
              <button
                type="button"
                @click="previewJobVideo(job)"
                class="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-bold transition-all cursor-pointer"
              >
                ▶️ Xem Trực Tiếp
              </button>
              <button
                type="button"
                @click="copyCaption(job.result_data.caption || getDefaultCaption(job.result_data.title || job.title))"
                class="px-2.5 py-1 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 font-bold transition-all cursor-pointer flex items-center space-x-1"
                title="Sao chép Caption & Hashtags chuẩn SEO"
              >
                <span>📋 Copy Caption</span>
              </button>
              <a
                :href="formatVideoUrl(job.result_data.file_url || job.result_data.file)"
                download
                target="_blank"
                class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-white font-bold transition-all cursor-pointer"
              >
                ⬇️ Tải Video
              </a>
            </div>

            <!-- BÁO LỖI NẾU THẤT BẠI KÈM NÚT THỬ LẠI & XÓA -->
            <div v-else-if="job.status === 'FAILED'" class="flex flex-wrap items-center gap-2">
              <span class="text-rose-400 font-semibold" v-if="job.error_message">⚠️ {{ job.error_message }}</span>
              <button
                type="button"
                @click="retryJob(job)"
                class="px-2.5 py-1 rounded-lg bg-teal-500/20 hover:bg-teal-500/30 text-teal-300 border border-teal-500/40 font-bold transition-all cursor-pointer flex items-center space-x-1"
                title="Bấm để khởi động lại công việc này"
              >
                <span>🔄 Thử Lại</span>
              </button>
              <button
                type="button"
                @click="deleteJob(job)"
                class="px-2 py-1 rounded-lg bg-slate-800 hover:bg-rose-500/20 text-slate-400 hover:text-rose-300 border border-slate-700 font-bold transition-all cursor-pointer"
                title="Xóa công việc này khỏi hàng đợi"
              >
                ✕ Xóa
              </button>
            </div>

            <!-- NÚT HỦY KHI ĐANG CHẠY / CHỜ -->
            <div v-else-if="job.status === 'PROCESSING' || job.status === 'PENDING'" class="flex items-center space-x-2">
              <button
                type="button"
                @click="cancelJob(job)"
                class="px-2 py-1 rounded-lg bg-slate-800 hover:bg-rose-500/20 text-slate-400 hover:text-rose-300 border border-slate-700 text-[10px] font-bold transition-all cursor-pointer"
                title="Hủy bỏ công việc này"
              >
                ✕ Hủy Job
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="p-8 text-center text-slate-500 text-xs border border-dashed border-slate-800 rounded-xl">
        Chưa có tác vụ nào trong hàng đợi. Hãy bấm "Đưa vào hàng đợi" để kích hoạt!
      </div>
    </div>

    <!-- MODAL XEM TRỰC TIẾP VIDEO (POPUP PHÓNG TO NÉT CĂNG) -->
    <div
      v-if="modalVideo"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md"
      @click.self="modalVideo = null"
    >
      <div class="bg-slate-950 border border-slate-800 rounded-2xl max-w-sm w-full overflow-hidden shadow-2xl relative flex flex-col">
        <div class="p-4 border-b border-slate-800 flex items-center justify-between">
          <div class="truncate mr-2">
            <h4 class="text-sm font-bold text-white truncate">{{ modalVideo.title }}</h4>
            <p class="text-[11px] text-emerald-400 font-medium">
              ⏱️ {{ modalVideo.duration ? modalVideo.duration.toFixed(1) + 's' : '40s' }} — {{ modalVideo.slices_count || 5 }} lát cắt mượt mà
            </p>
          </div>
          <button
            type="button"
            @click="modalVideo = null"
            class="w-8 h-8 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white flex items-center justify-center text-sm font-bold transition-all"
          >
            ✕
          </button>
        </div>

        <div class="aspect-[9/16] bg-black relative flex items-center justify-center">
          <video
            :src="formatVideoUrl(modalVideo.file_url || modalVideo.file)"
            controls
            preload="metadata"
            playsinline
            class="w-full h-full object-contain"
          ></video>
        </div>

        <div class="p-4 border-t border-slate-800 flex flex-wrap items-center justify-between gap-2">
          <button
            type="button"
            @click="openTrimmerFromFactory(modalVideo, 'rendered')"
            class="px-3.5 py-2.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 font-bold text-center text-xs rounded-xl border border-amber-500/40 transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>✂️</span>
            <span>Cắt Bỏ Đoạn Thừa</span>
          </button>
          <button
            type="button"
            @click="copyCaption(modalVideo.caption || getDefaultCaption(modalVideo.title))"
            class="flex-1 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold text-center text-xs rounded-xl border border-slate-700 transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>📋</span>
            <span>Copy Caption & Tags</span>
          </button>
          <a
            :href="formatVideoUrl(modalVideo.file_url || modalVideo.file)"
            download
            target="_blank"
            class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-center text-xs rounded-xl shadow-md transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>⬇️</span>
            <span>Tải Video</span>
          </a>
          <button
            type="button"
            @click="modalVideo = null"
            class="px-3 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs rounded-xl transition-all cursor-pointer"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL XEM TRƯỚC CLIP FOOTAGE TRONG KHO -->
    <div
      v-if="previewRawModal"
      class="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-sm flex items-center justify-center p-4"
      @click.self="previewRawModal = null"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-3xl max-w-xl w-full p-5 space-y-3 shadow-2xl">
        <div class="flex items-center justify-between pb-2 border-b border-slate-800">
          <div>
            <h4 class="font-bold text-white text-sm line-clamp-1">
              👁️ Xem Trước Clip: {{ previewRawModal.title || 'Clip thô' }}
            </h4>
            <p class="text-[11px] text-slate-400 mt-0.5">
              Thời lượng: <strong>{{ previewRawModal.duration ? previewRawModal.duration.toFixed(1) + 's' : 'Clip' }}</strong> | File: <span class="font-mono text-slate-300">{{ previewRawModal.file ? previewRawModal.file.split('/').pop() : '' }}</span>
            </p>
          </div>
          <button
            type="button"
            @click="previewRawModal = null"
            class="text-slate-400 hover:text-white text-sm font-bold p-1 rounded-lg bg-slate-800"
          >
            ✕
          </button>
        </div>

        <div class="aspect-video bg-black rounded-xl overflow-hidden flex items-center justify-center">
          <video
            :src="formatVideoUrl(previewRawModal.file_url || previewRawModal.file)"
            controls
            preload="metadata"
            playsinline
            class="w-full h-full object-contain"
          ></video>
        </div>

        <div class="flex items-center justify-between pt-2">
          <label class="flex items-center space-x-2 cursor-pointer">
            <input
              type="checkbox"
              :checked="selectedVideoIds.includes(previewRawModal.id)"
              @change="toggleVideoSelection(previewRawModal.id)"
              class="w-4 h-4 accent-emerald-500 rounded cursor-pointer"
            />
            <span class="text-xs font-bold text-slate-200">
              {{ selectedVideoIds.includes(previewRawModal.id) ? '✅ Đã chọn clip này để cắt ghép' : 'Tích chọn clip này' }}
            </span>
          </label>

          <div class="flex items-center space-x-2">
            <button
              type="button"
              @click="openTrimmerFromFactory(previewRawModal)"
              class="px-3.5 py-2 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 text-xs font-bold rounded-xl flex items-center space-x-1 cursor-pointer transition-all"
            >
              <span>✂️</span>
              <span>Cắt Bỏ Đoạn Thừa</span>
            </button>
            <button
              type="button"
              @click="previewRawModal = null"
              class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold rounded-xl cursor-pointer"
            >
              Đóng
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL XEM NHẬT KÝ FLOW ĐI NGỦ (TERMINAL LOGS) -->
    <div
      v-if="selectedFlowLog"
      class="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-sm flex items-center justify-center p-4"
      @click.self="selectedFlowLog = null"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-2xl max-w-2xl w-full overflow-hidden shadow-2xl flex flex-col max-h-[85vh]">
        <div class="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/60">
          <div class="flex items-center space-x-2">
            <span class="text-base">📜</span>
            <h4 class="font-bold text-white text-sm truncate">{{ selectedFlowLog.name }}</h4>
          </div>
          <button
            type="button"
            @click="selectedFlowLog = null"
            class="text-slate-400 hover:text-white text-sm font-bold p-1 rounded-lg bg-slate-800"
          >
            ✕
          </button>
        </div>

        <div class="p-4 overflow-y-auto font-mono text-xs text-emerald-400 bg-slate-950 whitespace-pre-wrap flex-1 leading-relaxed selection:bg-emerald-500/30">
          {{ selectedFlowLog.log || 'Hệ thống đang khởi tạo các tiến trình chạy ngầm...' }}
        </div>

        <div class="p-3 border-t border-slate-800 flex items-center justify-between bg-slate-900/90 text-[11px] text-slate-400">
          <span>Trạng thái: <strong class="text-white">{{ selectedFlowLog.status_display }}</strong> ({{ selectedFlowLog.created_videos_count }}/{{ selectedFlowLog.video_count }} video)</span>
          <button
            type="button"
            @click="selectedFlowLog = null"
            class="px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-lg cursor-pointer"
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
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { GENERAL_VIDEO_TOPICS, SEO_TITLES_BOSS, DEFAULT_HASHTAGS, DEFAULT_COMPETITOR_CHANNEL } from '~/constants'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase

const tabs = [
  { id: 'upload', icon: '📤', label: '1. Up Nhiều Video Vào Kho' },
  { id: 'tiktok', icon: '🔗', label: '2. Bóc Link TikTok Không Logo' },
  { id: 'crawl', icon: '🕷️', label: '3. Crawl Video Vào Kho' },
  { id: 'sleep', icon: '🌙', label: '4. Flow Tự Động Đi Ngủ' }
]

const activeTab = ref('upload')
const generalTopics = GENERAL_VIDEO_TOPICS
const seoTitlesBoss = SEO_TITLES_BOSS

// State
const customTopic = ref('')
const durationSec = ref(40)
const cookVoice = ref('vi-VN-NamMinhNeural')
const remixResult = ref(null)
const modalVideo = ref(null)
const previewRawModal = ref(null)
const previewRawVideo = (vid) => {
  previewRawModal.value = vid
}
const captionCopied = ref(false)

// Sinh Caption & Hashtag chuẩn SEO TikTok ngắn gọn
const getDefaultCaption = (topicTitle) => {
  const title = (topicTitle || 'Bể Bạt Nuôi Cá, Ốc, Ếch, Lươn PVC Cao Cấp').replace(/^\[.*?\]\s*/, '')
  return `🐟 ${title.toUpperCase()}\n✅ Bể bạt PVC 5 zem (0.5mm) siêu bền 3-5 năm - Tặng kèm van xả đáy tiện lợi\n📞 Đặt hàng (Sdt). 0353106446 và 0977348396\n🛒 Nhấp giỏ hàng góc dưới video để đặt mua trực tiếp tận xưởng!\n${DEFAULT_HASHTAGS}`
}

// Hàm sao chép Caption & Hashtags
const copyCaption = (text) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  captionCopied.value = true
  alert('✅ Đã sao chép toàn bộ Caption & Hashtags chuẩn SEO vào bộ nhớ tạm! Bạn chỉ việc mở TikTok / Reels và Dán (Paste) để đăng ngay.')
  setTimeout(() => {
    captionCopied.value = false
  }, 2500)
}

// Format video URL đảm bảo luôn trỏ đúng về backend Django media apiBase (cổng 8008)
const formatVideoUrl = (raw) => {
  if (!raw) return ''
  if (raw.startsWith('http://') || raw.startsWith('https://')) return raw
  const clean = raw.startsWith('/') ? raw : `/${raw}`
  return `${apiBase}${clean}`
}

// Bộ chọn video từ kho (Footage Selector)
const selectedVideoIds = ref([])

// Tab 1 state
const uploadStatus = ref('')

// Tab 2 state
const tiktokUrls = ref('')
const tiktokLoading = ref(false)
const tiktokMsg = ref('')

// Tab 3 state (2 Chế độ)
const crawlMode = ref('auto')
const crawlKeyword = ref('bể bạt nuôi lươn không bùn')
const competitorChannel = ref(DEFAULT_COMPETITOR_CHANNEL)
const crawlCount = ref(3)
const crawlLoading = ref(false)
const crawlMsg = ref('')

// Tab 4 state (Flow Đi Ngủ Chuyên Sâu)
const flowKeywordsList = ref(`bể bạt nuôi cá
bể bạt nuôi lươn không bùn
bể bạt nuôi ốc bươu đen
bể bạt pvc 5 zem chống thấm
bể bạt may sẵn có van xả`)

const flowCompetitorsList = ref(`https://www.tiktok.com/@tongkhobatluoiminhkhang
https://www.tiktok.com/@bebatthinhtheu`)

const flowVideoCount = ref(5)
const flowSourcesPerVideo = ref(3)
const flowDuration = ref(40)
const flowCrawlPerSource = ref(4)
const flowLoading = ref(false)
const selectedFlowLog = ref(null)

const parsedKeywordsCount = computed(() => {
  if (!flowKeywordsList.value) return 0
  return flowKeywordsList.value.split('\n').map(s => s.trim()).filter(Boolean).length
})

const parsedCompetitorsCount = computed(() => {
  if (!flowCompetitorsList.value) return 0
  return flowCompetitorsList.value.split('\n').map(s => s.trim()).filter(Boolean).length
})

const addKeywordToFlow = (kw) => {
  if (!flowKeywordsList.value.includes(kw)) {
    flowKeywordsList.value = (flowKeywordsList.value.trim() + '\n' + kw).trim()
  }
}

const addCompetitorToFlow = (comp) => {
  if (!flowCompetitorsList.value.includes(comp)) {
    flowCompetitorsList.value = (flowCompetitorsList.value.trim() + '\n' + comp).trim()
  }
}

const openFlowLog = (f) => {
  selectedFlowLog.value = f
}

// Computed tự động nối link search TikTok
const generatedSearchUrl = computed(() => {
  if (!crawlKeyword.value) return ''
  const kw = crawlKeyword.value.trim()
  if (kw.startsWith('http')) return kw
  return `https://www.tiktok.com/search?q=${encodeURIComponent(kw)}`
})

const generatedCompetitorUrl = computed(() => {
  if (!competitorChannel.value) return ''
  const ch = competitorChannel.value.trim()
  if (ch.startsWith('http')) return ch
  const user = ch.startsWith('@') ? ch.substring(1) : ch
  return `https://www.tiktok.com/@${user}`
})


// Jobs Queue state
const jobList = ref([])
let pollTimer = null

// Fetch footage từ kho
const { data: rawData, refresh: refreshRaw } = await useFetch(`${apiBase}/api/v1/videos/raw/`, { default: () => ({ results: [] }) })
const rawVideos = computed(() => rawData.value?.results || rawData.value || [])

// Fetch flow list
const { data: flowData, refresh: refreshFlows } = await useFetch(`${apiBase}/api/v1/flows/`, { default: () => ({ results: [] }) })
const flowList = computed(() => flowData.value?.results || flowData.value || [])

// Số job đang chạy (Active Jobs)
const activeJobCount = computed(() => {
  return jobList.value.filter(j => j.status === 'PENDING' || j.status === 'PROCESSING').length
})

// Toggle chọn clip
const toggleVideoSelection = (id) => {
  const index = selectedVideoIds.value.indexOf(id)
  if (index > -1) {
    selectedVideoIds.value.splice(index, 1)
  } else {
    selectedVideoIds.value.push(id)
  }
}

const selectAllFootage = () => {
  selectedVideoIds.value = rawVideos.value.map(v => v.id)
}

const deselectAllFootage = () => {
  selectedVideoIds.value = []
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

const openTrimmerFromFactory = (clip, type = 'raw') => {
  trimmerType.value = type
  trimmerClip.value = clip
  trimmerClipDuration.value = clip.duration || 30
  trimStart.value = 0
  trimEnd.value = Number(clip.duration ? clip.duration.toFixed(1) : 15)
  trimmerCurrentTime.value = 0
  if (previewRawModal.value) {
    previewRawModal.value = null
  }
  if (modalVideo.value) {
    modalVideo.value = null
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
      if (res.video) {
        remixResult.value = res.video
      }
      await refreshJobs()
    } else {
      await refreshRaw()
    }
  } catch (err) {
    alert('Lỗi khi cắt video: ' + (err.data?.error || err.message))
  } finally {
    trimLoading.value = false
  }
}

const formatTime = (ts) => {
  if (!ts) return ''
  try {
    const d = new Date(ts)
    return d.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch {
    return ''
  }
}

// 1. Upload nhiều video thẳng vào kho
const handleFileUpload = async (event) => {
  const files = event.target.files
  if (!files || files.length === 0) return

  uploadStatus.value = `Đang tải lên ${files.length} video clip vào kho...`
  const formData = new FormData()
  for (let i = 0; i < files.length; i++) {
    formData.append('videos', files[i])
  }

  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/batch-upload/`, {
      method: 'POST',
      body: formData
    })
    uploadStatus.value = `✅ Đã lưu thành công ${files.length} clip vào kho footage!`
    await refreshRaw()
  } catch (err) {
    uploadStatus.value = `❌ Lỗi: ${err.message}`
  }
}

// 2. Download TikTok no-watermark (Hỗ trợ auto_remix pipeline 1-click)
const downloadBatchTikTok = async (autoRemix = false) => {
  if (!tiktokUrls.value.trim()) {
    alert('Vui lòng dán ít nhất một liên kết video TikTok!')
    return
  }
  tiktokLoading.value = true
  tiktokMsg.value = autoRemix
    ? 'Đang gửi yêu cầu Tải & Tự Động Cắt Trộn Video vào hàng đợi chạy ngầm...'
    : 'Đang bóc tách video TikTok không logo, cắt outro và lưu vào kho...'

  try {
    const res = await $fetch(`${apiBase}/api/v1/videos/batch-download-tiktok/`, {
      method: 'POST',
      body: {
        urls: tiktokUrls.value,
        auto_remix: autoRemix,
        topic: customTopic.value,
        target_seconds: durationSec.value,
        voice: cookVoice.value
      }
    })
    tiktokMsg.value = `✅ ${res.message}`
    tiktokUrls.value = ''
    if (autoRemix) {
      await refreshJobs()
      startPolling()
    } else {
      await refreshRaw()
    }
  } catch (err) {
    tiktokMsg.value = `❌ Lỗi: ${err.data?.error || err.message}`
  } finally {
    tiktokLoading.value = false
  }
}

// 3. Crawl video (Chạy ngầm trong Queue)
const crawlVideos = async () => {
  crawlLoading.value = true
  crawlMsg.value = 'Đang đưa yêu cầu cào video vào hàng đợi chạy nền...'
  try {
    const payload = {
      mode: crawlMode.value,
      count: crawlCount.value,
      keyword: crawlKeyword.value,
      channel_url: competitorChannel.value
    }
    const res = await $fetch(`${apiBase}/api/v1/videos/crawl/`, {
      method: 'POST',
      body: payload
    })
    crawlMsg.value = `✅ ${res.message}`
    await refreshJobs()
    startPolling()
  } catch (err) {
    crawlMsg.value = `❌ ${err.data?.error || err.message}`
  } finally {
    crawlLoading.value = false
  }
}

// 4. Trigger Sleep Flow
const triggerSleepFlow = async () => {
  flowLoading.value = true
  try {
    await $fetch(`${apiBase}/api/v1/flows/`, {
      method: 'POST',
      body: {
        name: `Flow Đi Ngủ [${flowVideoCount.value} Video ${flowDuration.value}s] - ${new Date().toLocaleDateString('vi-VN')}`,
        crawl_count: flowCrawlPerSource.value,
        video_count: flowVideoCount.value,
        duration_per_video: flowDuration.value,
        sources_per_video: flowSourcesPerVideo.value,
        keywords_list: flowKeywordsList.value,
        competitors_list: flowCompetitorsList.value,
        voice: cookVoice.value,
        video_ids: selectedVideoIds.value
      }
    })
    alert(`🎉 ĐÃ KÍCH HOẠT FLOW ĐI NGỦ THÀNH CÔNG!\n\n` +
      `• Tổng số video cần cook: ${flowVideoCount.value} video (${flowDuration.value}s)\n` +
      `• 1 video trộn từ: ${flowSourcesPerVideo.value} clip nguồn\n` +
      `• List từ khóa cào: ${parsedKeywordsCount.value} từ khóa\n` +
      `• List đối thủ cào: ${parsedCompetitorsCount.value} kênh\n\n` +
      `Hệ thống đang chạy cày đêm tự động. Sáng dậy bạn vào "Kho Video" xem và copy caption đăng TikTok Shop nhé!`)
    await refreshFlows()
    startPolling()
  } catch (err) {
    alert('Lỗi kích hoạt Flow: ' + (err.data?.error || err.message))
  } finally {
    flowLoading.value = false
  }
}

// 5. Cook manual remix (Chạy ngầm trong Queue, không blocking)
const cookManualRemix = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/render/remix/`, {
      method: 'POST',
      body: {
        topic: customTopic.value,
        target_seconds: durationSec.value,
        voice: cookVoice.value,
        video_ids: selectedVideoIds.value
      }
    })
    await refreshJobs()
    startPolling()
  } catch (err) {
    alert('Lỗi khi gửi yêu cầu render: ' + (err.data?.error || err.message))
  }
}

// Xem trước video từ thẻ Job (cập nhật panel preview và mở popup nếu cần)
const previewJobVideo = (job, openModal = true) => {
  if (job.result_data && (job.result_data.file || job.result_data.file_url)) {
    const rawPath = job.result_data.file_url || job.result_data.file
    const formatted = formatVideoUrl(rawPath)
    const title = job.result_data.title || job.title
    const videoData = {
      title: title,
      duration: job.result_data.duration || 40,
      slices_count: job.result_data.slices_count || 0,
      file: formatted,
      file_url: formatted,
      caption: job.result_data.caption || getDefaultCaption(title),
      hashtags: job.result_data.hashtags || DEFAULT_HASHTAGS
    }
    remixResult.value = videoData
    if (openModal) {
      modalVideo.value = videoData
    }
  }
}

// Fetch danh sách Jobs Queue
const refreshJobs = async () => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/jobs/`)
    const items = res.results || res || []
    jobList.value = items

    const latestCompletedRemix = items.find(j => j.job_type === 'REMIX' && j.status === 'COMPLETED' && (j.result_data?.file || j.result_data?.file_url))
    if (latestCompletedRemix && !remixResult.value) {
      previewJobVideo(latestCompletedRemix, false)
    }

    const hasActiveJobs = items.some(j => j.status === 'PENDING' || j.status === 'PROCESSING')
    const hasActiveFlows = (flowList.value || []).some(f => f.status === 'PENDING' || f.status === 'CRAWLING' || f.status === 'RENDERING')
    if (!hasActiveJobs && !hasActiveFlows) {
      stopPolling()
      await refreshRaw()
    }
  } catch (err) {
    console.error('Lỗi tải jobs queue:', err)
  }
}

// Xóa sạch toàn bộ Jobs Queue
const clearAllJobs = async () => {
  if (!confirm('Bạn có chắc chắn muốn dọn sạch toàn bộ công việc trong Hàng Đợi không?')) return
  try {
    await $fetch(`${apiBase}/api/v1/jobs/clear-all/`, { method: 'POST' })
    await refreshJobs()
    alert('✅ Đã dọn sạch toàn bộ công việc trong Hàng Đợi!')
  } catch (err) {
    alert('Lỗi khi dọn hàng đợi: ' + (err.data?.error || err.message))
  }
}

// Thử lại 1 công việc bị lỗi / gián đoạn
const retryJob = async (job) => {
  try {
    const res = await $fetch(`${apiBase}/api/v1/jobs/${job.id}/retry/`, { method: 'POST' })
    alert(res.message || 'Đã khởi động lại công việc!')
    startPolling()
    await refreshJobs()
  } catch (err) {
    alert('Lỗi khi thử lại: ' + (err.data?.error || err.message))
  }
}

// Hủy 1 công việc đang chạy
const cancelJob = async (job) => {
  if (!confirm(`Bạn có chắc muốn hủy công việc "${job.title}" không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/jobs/${job.id}/cancel/`, { method: 'POST' })
    await refreshJobs()
  } catch (err) {
    alert('Lỗi khi hủy job: ' + (err.data?.error || err.message))
  }
}

// Xóa 1 công việc khỏi danh sách
const deleteJob = async (job) => {
  try {
    await $fetch(`${apiBase}/api/v1/jobs/${job.id}/`, { method: 'DELETE' })
    await refreshJobs()
  } catch (err) {
    alert('Lỗi khi xóa job: ' + (err.data?.error || err.message))
  }
}

const startPolling = () => {
  if (pollTimer) return
  pollTimer = setInterval(async () => {
    await refreshJobs()
    await refreshFlows()
  }, 2500)
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

const route = useRoute()
onMounted(async () => {
  if (route.query.topic) {
    customTopic.value = String(route.query.topic)
  }

  // Tiếp nhận danh sách clip được chọn từ Kho Footage (/footage)
  if (typeof window !== 'undefined') {
    const fromFootage = sessionStorage.getItem('selected_footage_ids')
    if (fromFootage) {
      try {
        const ids = JSON.parse(fromFootage)
        if (Array.isArray(ids) && ids.length > 0) {
          selectedVideoIds.value = ids
          sessionStorage.removeItem('selected_footage_ids')
          setTimeout(() => {
            alert(`✅ Đã chọn sẵn ${ids.length} clip từ kho Footage sang để bà con cắt ghép video!`)
          }, 300)
        }
      } catch (e) {}
    }
  }

  await refreshJobs()
  if (activeJobCount.value > 0) {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>
