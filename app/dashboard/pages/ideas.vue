<template>
  <div class="max-w-6xl mx-auto space-y-8">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="flex items-center space-x-2">
          <span class="text-3xl">💡</span>
          <h2 class="text-2xl font-black text-white">
            Cỗ Máy Đẻ Content Vô Hạn — Bể Bạt Trọng Trung
          </h2>
        </div>
        <p class="text-slate-400 text-sm mt-1.5 leading-relaxed">
          Không bao giờ lo cạn ý tưởng làm video! Khai thác <strong>10 Trụ cột nội dung thực chiến</strong> chuẩn thuật toán TikTok/Reels.
          Bấm 1 click để AI Gemini đẻ hàng loạt góc nhìn độc lạ, sinh kịch bản voiceover chuẩn <strong>bạt 5 zem</strong> và bắn thẳng sang Xưởng video!
        </p>
      </div>
      <div class="flex items-center space-x-2 shrink-0">
        <NuxtLink
          to="/factory"
          class="px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-2"
        >
          <span>🎬</span>
          <span>Vào Xưởng Cắt Trộn Video</span>
        </NuxtLink>
      </div>
    </div>

    <!-- BANNER HƯỚNG DẪN 4 BƯỚC CỰC KỲ DỄ HIỂU -->
    <div class="bg-gradient-to-br from-slate-900 via-slate-900 to-emerald-950/30 border border-emerald-500/30 rounded-2xl p-5 shadow-xl">
      <div class="flex items-center justify-between pb-3 mb-4 border-b border-slate-800">
        <div class="flex items-center space-x-2">
          <span class="text-xl">📖</span>
          <h3 class="text-sm font-black text-white uppercase tracking-wide">
            Hướng Dẫn Nhanh: 4 Bước Dùng Máy Đẻ Content (Dễ Hiểu Trong 30 Giây)
          </h3>
        </div>
        <span class="text-[11px] text-emerald-400 bg-emerald-500/10 px-2.5 py-1 rounded-full font-bold border border-emerald-500/20">
          ⚡ Tự động 100% bằng Gemini AI
        </span>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        <!-- BƯỚC 1 -->
        <div class="bg-slate-950/70 border border-slate-800 p-3.5 rounded-xl space-y-1.5 relative">
          <div class="flex items-center justify-between">
            <span class="w-6 h-6 rounded-full bg-emerald-500 text-slate-950 font-black text-xs flex items-center justify-center">1</span>
            <span class="text-lg">🎯</span>
          </div>
          <h4 class="text-xs font-bold text-white">Chọn Góc Hoặc Gõ Từ Khóa</h4>
          <p class="text-[11px] text-slate-400 leading-relaxed">
            Chọn 1 trụ cột (VD: Nỗi đau, Khẳng định độ bền) hoặc gõ từ khóa: <em>"nuôi lươn không bùn", "bể nuôi ốc nhồi"</em>.
          </p>
        </div>

        <!-- BƯỚC 2 -->
        <div class="bg-slate-950/70 border border-slate-800 p-3.5 rounded-xl space-y-1.5 relative">
          <div class="flex items-center justify-between">
            <span class="w-6 h-6 rounded-full bg-emerald-500 text-slate-950 font-black text-xs flex items-center justify-center">2</span>
            <span class="text-lg">💡</span>
          </div>
          <h4 class="text-xs font-bold text-white">Bấm "Sinh Ý Tưởng Mới"</h4>
          <p class="text-[11px] text-slate-400 leading-relaxed">
            AI Gemini sẽ tự động "đẻ" ra 10 tiêu đề giật tít, đánh trúng tâm lý nhà nông và tối ưu thuật toán TikTok.
          </p>
        </div>

        <!-- BƯỚC 3 -->
        <div class="bg-slate-950/70 border border-slate-800 p-3.5 rounded-xl space-y-1.5 relative">
          <div class="flex items-center justify-between">
            <span class="w-6 h-6 rounded-full bg-emerald-500 text-slate-950 font-black text-xs flex items-center justify-center">3</span>
            <span class="text-lg">📝</span>
          </div>
          <h4 class="text-xs font-bold text-white">Soạn Kịch Bản & Caption</h4>
          <p class="text-[11px] text-slate-400 leading-relaxed">
            Thích ý tưởng nào, bấm <strong>"Soạn Kịch Bản"</strong> ➔ AI viết kịch bản 40s chuẩn bạt 5 zem + Caption có sẵn van xả đáy và 5 hashtags.
          </p>
        </div>

        <!-- BƯỚC 4 -->
        <div class="bg-slate-950/70 border border-slate-800 p-3.5 rounded-xl space-y-1.5 relative">
          <div class="flex items-center justify-between">
            <span class="w-6 h-6 rounded-full bg-emerald-500 text-slate-950 font-black text-xs flex items-center justify-center">4</span>
            <span class="text-lg">🚀</span>
          </div>
          <h4 class="text-xs font-bold text-white">Bắn Sang Xưởng Làm Video</h4>
          <p class="text-[11px] text-slate-400 leading-relaxed">
            Bấm <strong>"Chuyển Sang Xưởng Cắt Video Luôn"</strong> ➔ Máy tự chuyển sang màn hình Xưởng để render video 9:16 không cần gõ lại!
          </p>
        </div>
      </div>

      <!-- MẸO ĂN SẴN -->
      <div class="mt-3.5 pt-3 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-2 text-xs">
        <span class="text-amber-400 font-medium">
          💡 <strong>Không muốn nghĩ?</strong> Bấm sang <strong>Tab 2. Kho 11 Trụ Cột Thực Chiến</strong> để dùng luôn <strong>73 kịch bản có sẵn</strong> (kèm 9 tiêu đề sếp giao)!
        </span>
        <button
          type="button"
          @click="activePageTab = 'pillars'"
          class="text-emerald-400 hover:text-emerald-300 font-bold underline cursor-pointer"
        >
          Xem 73 Kịch Bản Mẫu Sẵn Có →
        </button>
      </div>
    </div>

    <!-- TABS -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6">
      <div class="flex border-b border-slate-800 space-x-2 pb-4 overflow-x-auto text-xs font-bold">
        <button
          v-for="t in pageTabs"
          :key="t.id"
          @click="activePageTab = t.id"
          class="px-4 py-2.5 rounded-xl transition-all flex items-center space-x-2 whitespace-nowrap"
          :class="activePageTab === t.id ? 'bg-emerald-500 text-slate-950 shadow-md shadow-emerald-500/20' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
        >
          <span>{{ t.icon }}</span>
          <span>{{ t.label }}</span>
        </button>
      </div>

      <!-- =================================================================== -->
      <!-- TAB 1: CỖ MÁY BRAINSTORM Ý TƯỞNG BẰNG AI (GEMINI)                   -->
      <!-- =================================================================== -->
      <div v-if="activePageTab === 'generator'" class="pt-6 space-y-6">
        <div class="bg-gradient-to-r from-emerald-950/40 via-slate-900 to-slate-900 border border-emerald-500/20 p-6 rounded-2xl space-y-5">
          <div class="flex items-center space-x-2 text-emerald-400 font-bold text-sm">
            <span>✨</span>
            <span>BỘ SINH Ý TƯỞNG VIDEO NGẮN TRIỆU VIEW (GEMINI AI)</span>
          </div>
          <p class="text-xs text-slate-300 leading-relaxed">
            Chọn một trụ cột nội dung mà bạn muốn khai thác hoặc để AI sáng tạo hỗn hợp tất cả các góc nhìn.
            Mỗi ý tưởng sinh ra đều được tối ưu câu Hook giữ chân người xem trong 3 giây đầu tiên!
          </p>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div class="md:col-span-2">
              <label class="block text-xs font-semibold text-slate-400 mb-1.5">Trụ cột nội dung cần đào sâu:</label>
              <select
                v-model="selectedPillarKey"
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
              >
                <option value="">✨ Khai thác hỗn hợp tất cả các góc nhìn (Khuyên dùng)</option>
                <option v-for="p in pillarsList" :key="p.key" :value="p.key">
                  {{ p.title }}
                </option>
              </select>
            </div>

            <div>
              <label class="block text-xs font-semibold text-slate-400 mb-1.5">Số lượng ý tưởng muốn đẻ:</label>
              <select
                v-model.number="genCount"
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
              >
                <option :value="5">5 Ý tưởng</option>
                <option :value="10">10 Ý tưởng (Chuẩn)</option>
                <option :value="15">15 Ý tưởng</option>
                <option :value="20">20 Ý tưởng bùng nổ</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 mb-1.5">
              Từ khóa hoặc sản phẩm muốn gắn thêm (Tùy chọn):
            </label>
            <input
              type="text"
              v-model="customKeyword"
              placeholder="Ví dụ: Bể tròn 3m nuôi lươn Cà Mau, nuôi ốc nhồi mùa mưa, bạt 5 zem Trọng Trung..."
              class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <button
            @click="generateIdeasAction"
            :disabled="generatingIdeas"
            class="w-full py-3.5 bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-slate-950 font-black rounded-xl text-sm shadow-lg shadow-emerald-500/25 transition-all flex items-center justify-center space-x-2 cursor-pointer"
          >
            <span v-if="generatingIdeas" class="animate-spin">⏳</span>
            <span v-else class="text-lg">✨</span>
            <span>{{ generatingIdeas ? 'GEMINI ĐANG ĐÓNG VAI CHUYÊN GIA SÁNG TẠO CONTENT...' : 'BẤM ĐỂ AI ĐẺ THÊM Ý TƯỞNG MỚI NGAY LẬP TỨC' }}</span>
          </button>
        </div>

        <!-- BẢNG DANH SÁCH Ý TƯỞNG ĐÃ SINH -->
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="text-sm font-bold text-white flex items-center space-x-2">
              <span>🎯</span>
              <span>Danh Sách Ý Tưởng Sẵn Sàng ({{ activeIdeas.length }} ý tưởng)</span>
            </h3>
            <button
              v-if="activeIdeas.length > 0"
              @click="activeIdeas = []"
              class="text-[11px] text-slate-400 hover:text-rose-400 transition-colors"
            >
              ✕ Xóa danh sách này
            </button>
          </div>

          <div v-if="activeIdeas.length === 0" class="p-12 text-center text-slate-500 text-xs border border-dashed border-slate-800 rounded-xl space-y-2">
            <span class="text-3xl block">💡</span>
            <p class="font-medium text-slate-400">Chưa có ý tưởng nào trong phiên làm việc này.</p>
            <p class="text-[11px] text-slate-500">Hãy bấm nút "Bấm để AI đẻ thêm ý tưởng mới" ở trên để máy bắt đầu sản xuất!</p>
          </div>

          <div v-else class="space-y-3">
            <div
              v-for="(idea, idx) in activeIdeas"
              :key="idx"
              class="p-4 rounded-xl bg-slate-900 border border-slate-800 hover:border-slate-700 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
            >
              <div class="flex items-start space-x-3">
                <span class="w-6 h-6 rounded-lg bg-emerald-500/10 text-emerald-400 font-bold flex items-center justify-center shrink-0 text-[11px] border border-emerald-500/20">
                  {{ idx + 1 }}
                </span>
                <div>
                  <p class="font-bold text-white text-sm leading-relaxed">{{ idea }}</p>
                  <p class="text-[11px] text-slate-400 mt-1">
                    🏷️ Chuẩn TikTok Shop • Độ dài lý tưởng 40s • Nhắc thương hiệu Bể Bạt Trọng Trung 5 Zem
                  </p>
                </div>
              </div>

              <!-- NÚT TÁC VỤ CHO Ý TƯỞNG -->
              <div class="flex items-center space-x-2 shrink-0 self-end sm:self-auto">
                <button
                  @click="generateScriptModal(idea)"
                  class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-teal-300 font-semibold rounded-lg border border-slate-700 transition-all flex items-center space-x-1"
                  title="Biên soạn kịch bản chi tiết"
                >
                  <span>✍️</span>
                  <span>Soạn Kịch Bản</span>
                </button>
                <NuxtLink
                  :to="`/factory?topic=${encodeURIComponent(idea)}`"
                  class="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded-lg shadow-sm transition-all flex items-center space-x-1"
                  title="Đưa thẳng vào xưởng cắt ghép video"
                >
                  <span>🎬</span>
                  <span>Nấu Video</span>
                </NuxtLink>
                <button
                  @click="copyText(idea)"
                  class="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg border border-slate-700 transition-all"
                  title="Sao chép tiêu đề"
                >
                  📋
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- =================================================================== -->
      <!-- TAB 2: KHO 10 TRỤ CỘT THỰC CHIẾN (64+ KỊCH BẢN KINH ĐIỂN)           -->
      <!-- =================================================================== -->
      <div v-if="activePageTab === 'pillars'" class="pt-6 space-y-6">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
          <div>
            <h3 class="text-sm font-bold text-white flex items-center space-x-2">
              <span>📚</span>
              <span>10 Trụ Cột Nội Dung Bán Bể Bạt & Thủy Sản Kinh Điển ({{ totalPresetTopics }} Kịch Bản Sẵn)</span>
            </h3>
            <p class="text-xs text-slate-400 mt-0.5">
              Được phân tích từ hàng trăm video triệu view về nuôi lươn, nuôi ốc, bạt PVC 5 zem chống nắng mưa.
            </p>
          </div>
          <!-- TÌM KIẾM THEO TỪ KHÓA -->
          <div class="w-full sm:w-64">
            <input
              type="text"
              v-model="searchPillarQuery"
              placeholder="🔍 Lọc từ khóa: lươn, ốc, rốn xả, độ bền..."
              class="w-full bg-slate-900 border border-slate-800 rounded-xl p-2 text-xs text-slate-200 focus:border-emerald-500 focus:outline-none"
            />
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div
            v-for="p in filteredPillars"
            :key="p.key"
            class="bg-slate-900/80 border border-slate-800 hover:border-slate-700 rounded-xl p-5 space-y-3 transition-all"
          >
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <span class="text-xl">{{ p.icon }}</span>
                <h4 class="font-bold text-white text-sm">{{ p.title }}</h4>
              </div>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                {{ p.topics.length }} clip
              </span>
            </div>
            <p class="text-[11px] text-slate-400 leading-relaxed">{{ p.desc }}</p>

            <div class="pt-2 border-t border-slate-800/80 space-y-2">
              <div
                v-for="(t, tIdx) in p.topics"
                :key="tIdx"
                class="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800/60 text-xs flex items-center justify-between gap-2 hover:border-emerald-500/30 transition-all"
              >
                <span class="text-slate-200 flex-1 leading-snug">{{ t }}</span>
                <div class="flex items-center space-x-1 shrink-0">
                  <button
                    @click="generateScriptModal(t)"
                    class="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-teal-300 text-[11px] font-semibold"
                    title="Soạn kịch bản chi tiết"
                  >
                    ✍️
                  </button>
                  <NuxtLink
                    :to="`/factory?topic=${encodeURIComponent(t)}`"
                    class="px-2 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-bold flex items-center space-x-1"
                    title="Nấu video ngay"
                  >
                    <span>🎬 Nấu</span>
                  </NuxtLink>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- =================================================================== -->
      <!-- TAB 3: KHO KỊCH BẢN ĐÃ LƯU TRONG DATABASE (VIDEO SCRIPTS)           -->
      <!-- =================================================================== -->
      <div v-if="activePageTab === 'saved_scripts'" class="pt-6 space-y-4">
        <div class="flex items-center justify-between border-b border-slate-800 pb-3">
          <div>
            <h3 class="text-sm font-bold text-white flex items-center space-x-2">
              <span>📝</span>
              <span>Kho Kịch Bản Voiceover Đã Lưu ({{ savedScripts.length }} kịch bản)</span>
            </h3>
            <p class="text-xs text-slate-400 mt-0.5">
              Các kịch bản hoàn chỉnh được AI biên soạn chuẩn số từ, có thể chỉnh sửa nội dung hoặc đưa vào Xưởng sản xuất.
            </p>
          </div>
          <button
            @click="refreshScripts"
            class="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white rounded-xl text-xs font-semibold border border-slate-700 transition-all"
          >
            🔄 Làm mới
          </button>
        </div>

        <div v-if="savedScripts.length === 0" class="p-12 text-center text-slate-500 text-xs border border-dashed border-slate-800 rounded-xl">
          Chưa có kịch bản nào được lưu. Hãy bấm "Soạn kịch bản" từ Tab 1 hoặc Tab 2 để lưu nhé!
        </div>

        <div v-else class="space-y-4">
          <div
            v-for="sc in savedScripts"
            :key="sc.id"
            class="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3"
          >
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h4 class="font-bold text-white text-sm">{{ sc.topic }}</h4>
                <p class="text-[11px] text-slate-400 mt-0.5">
                  ⏱️ Thời lượng: <strong class="text-emerald-400">{{ sc.target_duration }}s</strong> • Số từ: <strong>{{ sc.target_words }} từ</strong> • Model: <code>{{ sc.model_used }}</code>
                </p>
              </div>
              <div class="flex items-center space-x-2">
                <NuxtLink
                  :to="`/factory?topic=${encodeURIComponent(sc.topic)}`"
                  class="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-lg shadow-sm transition-all flex items-center space-x-1"
                >
                  <span>🎬 Nấu Video Này</span>
                </NuxtLink>
                <button
                  @click="deleteScript(sc.id)"
                  class="px-2.5 py-1.5 bg-slate-800 hover:bg-rose-900/40 text-slate-400 hover:text-rose-300 rounded-lg text-xs transition-all"
                  title="Xóa kịch bản"
                >
                  ✕
                </button>
              </div>
            </div>

            <div class="p-3.5 bg-slate-950/80 rounded-xl border border-slate-800 text-xs text-slate-300 leading-relaxed font-sans">
              {{ sc.content }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- =================================================================== -->
    <!-- MODAL SOẠN KỊCH BẢN VOICEOVER CHI TIẾT + HOOK TITLE                 -->
    <!-- =================================================================== -->
    <div
      v-if="modalScript"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md"
      @click.self="modalScript = null"
    >
      <div class="bg-slate-950 border border-slate-800 rounded-2xl max-w-2xl w-full overflow-hidden shadow-2xl relative flex flex-col max-h-[90vh]">
        <div class="p-4 border-b border-slate-800 flex items-center justify-between">
          <div>
            <h4 class="text-sm font-bold text-white flex items-center space-x-2">
              <span>✍️</span>
              <span>Biên Soạn Kịch Bản Voiceover TikTok Shop</span>
            </h4>
            <p class="text-[11px] text-slate-400 mt-0.5">
              AI tối ưu khớp tốc độ đọc tự nhiên 2.6 từ/s, CTA nhấp giỏ hàng góc trái màn hình.
            </p>
          </div>
          <button
            type="button"
            @click="modalScript = null"
            class="w-8 h-8 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white flex items-center justify-center text-sm font-bold transition-all"
          >
            ✕
          </button>
        </div>

        <div class="p-5 overflow-y-auto space-y-4">
          <div>
            <label class="block text-xs font-semibold text-slate-400 mb-1">Chủ đề video:</label>
            <input
              type="text"
              v-model="modalScript.topic"
              class="w-full bg-slate-900 border border-slate-800 rounded-xl p-2.5 text-xs text-white font-bold"
            />
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-semibold text-slate-400 mb-1">Thời lượng mục tiêu:</label>
              <select
                v-model.number="modalScript.target_seconds"
                class="w-full bg-slate-900 border border-slate-800 rounded-xl p-2 text-xs text-slate-200"
              >
                <option :value="20">20 giây (~52 từ)</option>
                <option :value="30">30 giây (~78 từ)</option>
                <option :value="40">40 giây (~104 từ - Chuẩn)</option>
                <option :value="60">60 giây (~156 từ)</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-400 mb-1">Tiêu Đề Hook Viết Hoa (Banner 3s):</label>
              <input
                type="text"
                v-model="modalScript.hook_title"
                placeholder="BỂ BẠT TRỌNG TRUNG 5 ZEM"
                class="w-full bg-slate-900 border border-slate-800 rounded-xl p-2 text-xs text-emerald-400 font-bold uppercase"
              />
            </div>
          </div>

          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-xs font-semibold text-slate-400">Nội dung đọc Voiceover:</label>
              <span class="text-[11px] text-emerald-400 font-mono font-bold">
                {{ modalScript.script ? modalScript.script.trim().split(/\s+/).length : 0 }} từ
              </span>
            </div>
            <textarea
              v-model="modalScript.script"
              rows="6"
              class="w-full bg-slate-900 border border-slate-800 rounded-xl p-3 text-xs text-slate-200 leading-relaxed focus:border-emerald-500 focus:outline-none"
            ></textarea>
          </div>

          <!-- KHỐI CAPTION & HASHTAGS CHUẨN SEO CỦA SẾP -->
          <div class="p-3 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-[11px] font-bold text-amber-400">📝 Caption & Hashtags Đăng TikTok:</span>
              <button
                type="button"
                @click="copyCaption(generateCaptionFromModal())"
                class="px-2.5 py-1 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 rounded-lg text-[11px] font-bold border border-amber-500/40 transition-all flex items-center space-x-1 cursor-pointer"
              >
                <span>📋 Sao Chép Caption</span>
              </button>
            </div>
            <textarea
              readonly
              rows="4"
              :value="generateCaptionFromModal()"
              class="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-[11px] text-slate-300 leading-relaxed font-sans resize-none focus:outline-none select-all"
            ></textarea>
          </div>

          <button
            @click="reGenerateScriptAction"
            :disabled="generatingScriptModal"
            class="w-full py-2.5 bg-slate-900 hover:bg-slate-800 text-teal-300 border border-teal-500/30 font-semibold rounded-xl text-xs transition-all flex items-center justify-center space-x-2"
          >
            <span v-if="generatingScriptModal" class="animate-spin">⏳</span>
            <span v-else>🔄</span>
            <span>Yêu Cầu AI Viết Lại Kịch Bản Khác</span>
          </button>
        </div>

        <div class="p-4 border-t border-slate-800 flex items-center justify-between gap-3">
          <button
            type="button"
            @click="modalScript = null"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs rounded-xl transition-all"
          >
            Đóng
          </button>
          <NuxtLink
            :to="`/factory?topic=${encodeURIComponent(modalScript.topic)}`"
            class="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center space-x-1.5"
          >
            <span>🎬</span>
            <span>Đưa Vào Xưởng Cắt Trộn Ngay</span>
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { DEFAULT_HASHTAGS, SEO_TITLES_BOSS } from '~/constants'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase

const pageTabs = [
  { id: 'generator', icon: '💡', label: '1. Cỗ Máy Brainstorm Ý Tưởng (AI Gemini)' },
  { id: 'pillars', icon: '📚', label: '2. Kho 11 Trụ Cột Thực Chiến (Kèm Tiêu Đề Chuẩn SEO Sếp Giao)' },
  { id: 'saved_scripts', icon: '📝', label: '3. Kho Kịch Bản Voiceover Đã Lưu' }
]

const activePageTab = ref('generator')

// State Tab 1
const selectedPillarKey = ref('')
const genCount = ref(10)
const customKeyword = ref('')
const generatingIdeas = ref(false)
const activeIdeas = ref([])

// State Tab 2
const searchPillarQuery = ref('')

// State Modal Script
const modalScript = ref(null)
const generatingScriptModal = ref(false)

// Fetch Pillars
const { data: pillarsData } = await useFetch(`${apiBase}/api/v1/content/pillars/`, { default: () => ({ pillars: [], total_preset_topics: 0 }) })
const pillarsList = computed(() => pillarsData.value?.pillars || [])
const totalPresetTopics = computed(() => pillarsData.value?.total_preset_topics || 0)

// Fetch Saved Scripts
const { data: scriptsData, refresh: refreshScripts } = await useFetch(`${apiBase}/api/v1/videos/scripts/`, { default: () => ({ results: [] }) })
const savedScripts = computed(() => scriptsData.value?.results || scriptsData.value || [])

// Filter Pillars by query
const filteredPillars = computed(() => {
  if (!searchPillarQuery.value.trim()) return pillarsList.value
  const q = searchPillarQuery.value.trim().toLowerCase()
  return pillarsList.value.map(p => {
    const matchedTopics = p.topics.filter(t => t.toLowerCase().includes(q))
    return {
      ...p,
      topics: matchedTopics
    }
  }).filter(p => p.topics.length > 0 || p.title.toLowerCase().includes(q))
})

// 1. Kích hoạt AI đẻ ý tưởng
const generateIdeasAction = async () => {
  generatingIdeas.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/content/generate-ideas/`, {
      method: 'POST',
      body: {
        pillar: selectedPillarKey.value,
        count: genCount.value,
        keyword: customKeyword.value
      }
    })
    if (res.ideas && res.ideas.length > 0) {
      activeIdeas.value = res.ideas
    }
  } catch (err) {
    alert('Lỗi sinh ý tưởng: ' + (err.data?.error || err.message))
  } finally {
    generatingIdeas.value = false
  }
}

// 2. Mở modal soạn kịch bản
const generateScriptModal = async (topic) => {
  modalScript.value = {
    topic: topic,
    target_seconds: 40,
    hook_title: 'BỂ BẠT TRỌNG TRUNG 5 ZEM',
    script: 'Đang soạn kịch bản...'
  }
  generatingScriptModal.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/content/generate-script/`, {
      method: 'POST',
      body: {
        topic: topic,
        target_seconds: 40,
        save_to_db: true
      }
    })
    modalScript.value.hook_title = res.hook_title
    modalScript.value.script = res.script
    await refreshScripts()
  } catch (err) {
    modalScript.value.script = 'Lỗi soạn kịch bản: ' + err.message
  } finally {
    generatingScriptModal.value = false
  }
}

// Viết lại kịch bản trong modal
const reGenerateScriptAction = async () => {
  if (!modalScript.value) return
  generatingScriptModal.value = true
  try {
    const res = await $fetch(`${apiBase}/api/v1/content/generate-script/`, {
      method: 'POST',
      body: {
        topic: modalScript.value.topic,
        target_seconds: modalScript.value.target_seconds,
        save_to_db: true
      }
    })
    modalScript.value.hook_title = res.hook_title
    modalScript.value.script = res.script
    await refreshScripts()
  } catch (err) {
    alert('Lỗi: ' + err.message)
  } finally {
    generatingScriptModal.value = false
  }
}

// Xóa kịch bản
const deleteScript = async (id) => {
  if (!confirm('Bạn có chắc muốn xóa kịch bản này không?')) return
  try {
    await $fetch(`${apiBase}/api/v1/videos/scripts/${id}/`, { method: 'DELETE' })
    await refreshScripts()
  } catch (err) {
    alert('Lỗi xóa: ' + err.message)
  }
}

// Copy clipboard
const copyText = (text) => {
  navigator.clipboard.writeText(text)
  alert('✅ Đã sao chép ý tưởng vào bộ nhớ tạm!')
}

// Sinh caption đăng bài TikTok từ Modal
const generateCaptionFromModal = () => {
  if (!modalScript.value) return ''
  const title = (modalScript.value.hook_title || modalScript.value.topic || '').toUpperCase()
  return `🐟 ${title}\n\n👉 Bể bạt PVC xanh bộ đội 2 lớp độ dày chuẩn 5 zem (0.5mm) của xưởng Bể Bạt Trọng Trung: Siêu dẻo dai, chống thấm nước tuyệt đối, chống rêu mốc, chịu nắng mưa tốt suốt 3 đến 5 năm bền bỉ ngoài trời!\n🎁 ĐẶC BIỆT: Tặng kèm van rốn xả đáy tiện lợi, tự gom phân cặn xả nước chỉ trong 1 phút.\n📦 Đủ kích cỡ may sẵn đóng khoen chắc chắn, lắp đặt 30 phút là thả con giống cá, ốc, ếch, lươn được ngay!\n\n🛒 Bà con nhấp ngay tay vào giỏ hàng màu vàng ở góc dưới video để chọn kích thước và đặt mua trực tiếp tận xưởng nhé!\n\n${DEFAULT_HASHTAGS}`
}

// Copy caption & hashtags
const copyCaption = (text) => {
  if (!text) return
  navigator.clipboard.writeText(text)
  alert('✅ Đã sao chép toàn bộ Caption & Hashtags chuẩn SEO!')
}

onMounted(() => {
  // Nạp sẵn vài ý tưởng từ danh sách mẫu
  if (pillarsList.value.length > 0 && activeIdeas.value.length === 0) {
    const sample = []
    pillarsList.value.forEach(p => {
      if (p.topics.length > 0) sample.push(p.topics[0])
    })
    activeIdeas.value = sample.slice(0, 5)
  }
})
</script>
