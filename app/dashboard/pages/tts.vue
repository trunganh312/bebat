<template>
  <div class="max-w-6xl mx-auto space-y-8">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="flex items-center space-x-2">
          <span class="text-3xl">🎙️</span>
          <h2 class="text-2xl font-black text-white">
            Studio Giọng Đọc & Thu Âm AI — {{ activeProfile?.name || 'Đa Ngành Hàng' }}
          </h2>
        </div>
        <p class="text-slate-400 text-sm mt-1.5 leading-relaxed">
          Tự do đưa đoạn text bạn muốn đọc, hoặc nhờ AI sáng tạo kịch bản rồi đọc ngay.
          Sử dụng công nghệ <strong>Text-to-Speech đa giọng đọc tiếng Việt</strong> truyền cảm, tự động tăng tốc và dọn khoảng lặng chuẩn video ngắn TikTok/Reels!
        </p>
      </div>

      <div class="flex items-center space-x-2 shrink-0">
        <NuxtLink
          :to="scriptText.trim() ? { path: '/factory', query: { custom_script: scriptText.trim() } } : '/factory'"
          class="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-2"
        >
          <span>🎬</span>
          <span>{{ scriptText.trim() ? 'Đưa Text Này Vào Xưởng' : 'Vào Xưởng Video' }}</span>
        </NuxtLink>
      </div>
    </div>

    <!-- MAIN GRID: BÊN TRÁI SOẠN NỘI DUNG - BÊN PHẢI CẤU HÌNH & KẾT QUẢ -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      
      <!-- CỘT TRÁI: NHẬP VĂN BẢN & AI KỊCH BẢN (7 CỘT) -->
      <div class="lg:col-span-7 space-y-6">
        
        <!-- CARD SOẠN THẢO -->
        <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5">
          
          <!-- TAB CHỌN CHẾ ĐỘ: TỰ ĐƯA TEXT HOẶC NHỜ AI GEN -->
          <div class="flex items-center p-1 bg-slate-900 border border-slate-800 rounded-xl">
            <button
              type="button"
              @click="activeInputMode = 'manual'"
              class="flex-1 py-2 px-3 rounded-lg text-xs font-bold transition-all flex items-center justify-center space-x-2"
              :class="activeInputMode === 'manual' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-white'"
            >
              <span>✍️</span>
              <span>Tôi Tự Đưa Text Để Đọc</span>
            </button>
            <button
              type="button"
              @click="activeInputMode = 'ai'"
              class="flex-1 py-2 px-3 rounded-lg text-xs font-bold transition-all flex items-center justify-center space-x-2"
              :class="activeInputMode === 'ai' ? 'bg-gradient-to-r from-teal-500 to-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-white'"
            >
              <span>🤖</span>
              <span>Nhờ AI Viết Kịch Bản Xong Đọc</span>
            </button>
          </div>

          <!-- NẾU CHỌN CHẾ ĐỘ NHỜ AI GEN TEXT -->
          <div v-if="activeInputMode === 'ai'" class="bg-slate-900/80 border border-teal-500/30 rounded-xl p-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-teal-300 flex items-center space-x-1.5">
                <span>✨</span>
                <span>AI Sáng Tạo Kịch Bản Theo Yêu Cầu</span>
              </span>
              <span class="text-[10px] text-teal-400/80 bg-teal-500/10 px-2 py-0.5 rounded-full border border-teal-500/20">
                9Router & Gemini AI
              </span>
            </div>

            <!-- Ô NHẬP YÊU CẦU CHỦ ĐỀ CHO AI -->
            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Nhập chủ đề hoặc ý tưởng bạn muốn AI viết:
              </label>
              <input
                v-model="aiPrompt"
                type="text"
                placeholder="VD: Giới thiệu tính năng sản phẩm mới, giải đáp thắc mắc, phân tích kinh nghiệm thực tế..."
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-teal-500 transition-all"
                @keyup.enter="generateAIScript"
              />
            </div>

            <!-- CHỌN PHONG CÁCH VÀ THỜI LƯỢNG -->
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-[11px] font-semibold text-slate-400 mb-1">
                  Phong cách kịch bản:
                </label>
                <select
                  v-model="aiStyle"
                  class="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-xs text-slate-200 focus:outline-none focus:border-teal-500"
                >
                  <option value="ban_hang">🔥 Bán hàng & Chốt đơn thực chiến</option>
                  <option value="tam_su">🌾 Tâm sự nhà nông mộc mạc</option>
                  <option value="hai_huoc">😂 Hài hước, cuốn hút người xem</option>
                  <option value="ky_thuat">📐 Kỹ sư hướng dẫn lắp ráp bể</option>
                  <option value="khuyen_mai">🎁 Thông báo ưu đãi & freeship</option>
                </select>
              </div>

              <div>
                <label class="block text-[11px] font-semibold text-slate-400 mb-1">
                  Thời lượng mục tiêu:
                </label>
                <select
                  v-model="aiTargetSeconds"
                  class="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-xs text-slate-200 focus:outline-none focus:border-teal-500"
                >
                  <option :value="30">⏱️ Khoảng 30 giây (~80-90 từ)</option>
                  <option :value="45">⏱️ Khoảng 45 giây (~120-130 từ)</option>
                  <option :value="60">⏱️ Khoảng 60 giây (~160-180 từ)</option>
                </select>
              </div>
            </div>

            <!-- GỢI Ý CHỦ ĐỀ BẤM LÀ ĐIỀN NHANH -->
            <div class="pt-1">
              <span class="text-[11px] text-slate-400 mr-1.5 font-medium">Gợi ý nhanh:</span>
              <div class="inline-flex flex-wrap gap-1.5 mt-1">
                <button
                  v-for="(sample, idx) in sampleAIPrompts"
                  :key="idx"
                  type="button"
                  @click="aiPrompt = sample"
                  class="text-[10px] bg-slate-950 hover:bg-teal-500/10 text-slate-300 hover:text-teal-300 px-2 py-0.5 rounded-md border border-slate-800 transition-all"
                >
                  {{ sample }}
                </button>
              </div>
            </div>

            <!-- NÚT BẤM SINH KỊCH BẢN AI -->
            <div class="pt-1">
              <button
                type="button"
                @click="generateAIScript"
                :disabled="isGeneratingScript || !aiPrompt.trim()"
                class="w-full py-2.5 bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-black text-xs rounded-xl shadow-lg transition-all flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span v-if="isGeneratingScript" class="animate-spin">⏳</span>
                <span v-else>🪄</span>
                <span>{{ isGeneratingScript ? 'AI Đang Soạn Kịch Bản...' : 'AI Viết Kịch Bản Ngay Cho Tôi' }}</span>
              </button>
            </div>
          </div>

          <!-- KHUNG TEXT CHÍNH ĐỂ ĐỌC (CẢ 2 CHẾ ĐỘ ĐỀU DÙNG CHUNG KHUNG NÀY) -->
          <div class="space-y-2">
            <div class="flex items-center justify-between">
              <label class="text-xs font-bold text-slate-200 flex items-center space-x-1.5">
                <span>📝</span>
                <span>Nội dung văn bản cần đọc:</span>
              </label>

              <!-- NÚT VĂN BẢN MẪU ĂN SẴN -->
              <div class="flex items-center space-x-2">
                <button
                  type="button"
                  @click="clearText"
                  class="text-[11px] text-slate-400 hover:text-rose-400 transition-colors"
                >
                  Xóa trắng
                </button>
              </div>
            </div>

            <!-- TEXTAREA -->
            <div class="relative">
              <textarea
                v-model="scriptText"
                rows="7"
                placeholder="Nhập hoặc dán nội dung bạn muốn giọng đọc AI đọc tại đây... (Bạn hoàn toàn có thể chỉnh sửa lại câu từ theo ý mình)"
                class="w-full bg-slate-900 border border-slate-800 rounded-xl p-4 text-sm text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500/30 leading-relaxed font-sans transition-all resize-y"
              ></textarea>
            </div>

            <!-- THỐNG KÊ SỐ TỪ & THỜI LƯỢNG ƯỚC TÍNH -->
            <div class="flex flex-wrap items-center justify-between text-xs text-slate-400 pt-1">
              <div class="flex items-center space-x-3">
                <span class="flex items-center">
                  <strong class="text-emerald-400 font-mono mr-1">{{ currentWordCount }}</strong> từ
                </span>
                <span class="text-slate-600">•</span>
                <span class="flex items-center">
                  <strong class="text-teal-400 font-mono mr-1">{{ scriptText.length }}</strong> ký tự
                </span>
                <span class="text-slate-600">•</span>
                <span class="flex items-center">
                  Ước tính: <strong class="text-amber-400 font-mono mx-1">{{ estimatedDuration }}s</strong> âm thanh
                </span>
              </div>

              <!-- MẪU VĂN BẢN TEST NHANH -->
              <div class="flex items-center space-x-1.5 pt-1 sm:pt-0">
                <span class="text-[11px] text-slate-500">Mẫu sẵn:</span>
                <button
                  type="button"
                  @click="fillSampleText('bao_gia')"
                  class="text-[10px] bg-slate-900 hover:bg-slate-800 text-slate-300 px-2 py-0.5 rounded border border-slate-800 transition-all"
                >
                  Ưu đãi & Báo giá
                </button>
                <button
                  type="button"
                  @click="fillSampleText('nuoi_luon')"
                  class="text-[10px] bg-slate-900 hover:bg-slate-800 text-slate-300 px-2 py-0.5 rounded border border-slate-800 transition-all"
                >
                  Nhu cầu khách
                </button>
                <button
                  type="button"
                  @click="fillSampleText('ron_xa')"
                  class="text-[10px] bg-slate-900 hover:bg-slate-800 text-slate-300 px-2 py-0.5 rounded border border-slate-800 transition-all"
                >
                  Điểm khác biệt (USP)
                </button>
              </div>
            </div>
          </div>

          <!-- LƯU VÀO KHO KỊCH BẢN OPTION -->
          <div class="flex items-center justify-between pt-2 border-t border-slate-800/60 text-xs">
            <label class="flex items-center space-x-2 cursor-pointer text-slate-300">
              <input
                type="checkbox"
                v-model="saveToScriptsDb"
                class="rounded bg-slate-900 border-slate-700 text-emerald-500 focus:ring-emerald-500"
              />
              <span>Lưu kịch bản này vào kho quản lý kịch bản của xưởng</span>
            </label>
          </div>
        </div>

      </div>

      <!-- CỘT PHẢI: CẤU HÌNH GIỌNG ĐỌC & KẾT QUẢ PHÁT ÂM THANH (5 CỘT) -->
      <div class="lg:col-span-5 space-y-6">
        
        <!-- CARD CẤU HÌNH GIỌNG ĐỌC -->
        <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5">
          <div class="flex items-center justify-between pb-3 border-b border-slate-800">
            <h3 class="text-sm font-extrabold text-white flex items-center space-x-2">
              <span>🎚️</span>
              <span>Cài Đặt Giọng Đọc & Tốc Độ</span>
            </h3>
            <span class="text-[11px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">
              Tiếng Việt
            </span>
          </div>

          <!-- CHỌN GIỌNG ĐỌC VỚI BỘ LỌC 33 GIỌNG XAOVIDEO PRO & VIENEU V3 -->
          <div class="space-y-3">
            <div class="flex items-center justify-between">
              <label class="text-xs font-bold text-slate-300 flex items-center space-x-1.5">
                <span>🎙️</span>
                <span>Chọn giọng đọc thuyết minh:</span>
              </label>
              <span class="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/20">
                {{ filteredVoices.length }} / {{ voices.length }} giọng
              </span>
            </div>

            <!-- Ô TÌM KIẾM GIỌNG ĐỌC -->
            <div class="relative">
              <input
                v-model="voiceSearchQuery"
                type="text"
                placeholder="🔍 Tìm giọng: Adam, Trúc Ly, Thiện Minh, Bình, Nam Minh..."
                class="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 transition-all"
              />
              <button
                v-if="voiceSearchQuery"
                type="button"
                @click="voiceSearchQuery = ''"
                class="absolute right-2.5 top-2 text-xs text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            <!-- BỘ LỌC NHANH: PHONG CÁCH & GIỚI TÍNH -->
            <div class="flex flex-wrap gap-1 text-[11px]">
              <button
                type="button"
                @click="voiceCategoryFilter = 'all'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceCategoryFilter === 'all' ? 'bg-emerald-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                Tất cả
              </button>
              <button
                type="button"
                @click="voiceCategoryFilter = 'hot'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceCategoryFilter === 'hot' ? 'bg-rose-500 text-white font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                🔥 Hot Viral
              </button>
              <button
                type="button"
                @click="voiceCategoryFilter = 'clone'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceCategoryFilter === 'clone' ? 'bg-amber-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                ⚡ Voice Clone
              </button>
              <button
                type="button"
                @click="voiceCategoryFilter = 'doc_truyen'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceCategoryFilter === 'doc_truyen' ? 'bg-teal-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                🎙️ Kể chuyện
              </button>
              <button
                type="button"
                @click="voiceGenderFilter = voiceGenderFilter === 'male' ? 'all' : 'male'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceGenderFilter === 'male' ? 'bg-sky-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                👨 Nam
              </button>
              <button
                type="button"
                @click="voiceGenderFilter = voiceGenderFilter === 'female' ? 'all' : 'female'"
                class="px-2 py-1 rounded-lg font-medium transition-all"
                :class="voiceGenderFilter === 'female' ? 'bg-pink-500 text-slate-950 font-bold' : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'"
              >
                👩 Nữ
              </button>
            </div>

            <!-- DANH SÁCH GIỌNG ĐỌC CUỘN DỌC (33 GIỌNG) -->
            <div class="max-h-72 overflow-y-auto space-y-1.5 pr-1 custom-scrollbar">
              <div
                v-for="v in filteredVoices"
                :key="v.id"
                @click="selectedVoice = v.id"
                class="p-2.5 rounded-xl border cursor-pointer transition-all flex items-start space-x-2.5"
                :class="selectedVoice === v.id ? 'bg-emerald-500/10 border-emerald-500 text-white shadow-sm ring-1 ring-emerald-500/30' : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 text-slate-300'"
              >
                <div class="text-xl mt-0.5 shrink-0">
                  <span v-if="v.gender === 'male'">👨</span>
                  <span v-else-if="v.gender === 'female'">👩</span>
                  <span v-else>🎙️</span>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-center justify-between gap-1">
                    <span class="text-xs font-bold truncate" :class="selectedVoice === v.id ? 'text-emerald-300' : 'text-white'">
                      {{ v.name }}
                    </span>
                    <div class="flex items-center space-x-1 shrink-0">
                      <span v-if="v.badge" class="text-[9px] px-1.5 py-0.2 rounded font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/30">
                        {{ v.badge }}
                      </span>
                      <span class="text-[9px] text-slate-400 bg-slate-800 px-1 py-0.2 rounded">
                        {{ v.region }}
                      </span>
                    </div>
                  </div>
                  <div class="flex items-center justify-between text-[10px] text-slate-400 mt-0.5">
                    <span class="truncate">{{ v.style_display || v.description }}</span>
                    <span v-if="v.engine === 'vieneu'" class="text-[9px] text-emerald-400/80 font-mono shrink-0 ml-1">ONNX v3</span>
                    <span v-else-if="v.engine === 'clone'" class="text-[9px] text-amber-400/80 font-mono shrink-0 ml-1">Clone WAV</span>
                    <span v-else class="text-[9px] text-sky-400/80 font-mono shrink-0 ml-1">Neural</span>
                  </div>
                </div>
              </div>

              <div v-if="filteredVoices.length === 0" class="p-4 text-center text-xs text-slate-500 bg-slate-900/40 rounded-xl border border-slate-800">
                Không tìm thấy giọng đọc phù hợp với bộ lọc
              </div>
            </div>

            <!-- THẺ GIỌNG ĐANG CHỌN -->
            <div v-if="currentSelectedVoiceInfo" class="p-2.5 bg-emerald-950/30 border border-emerald-500/30 rounded-xl flex items-center justify-between text-xs">
              <div class="flex items-center space-x-2 min-w-0">
                <span class="text-base shrink-0">{{ currentSelectedVoiceInfo.gender === 'female' ? '👩' : '👨' }}</span>
                <div class="truncate">
                  <div class="font-bold text-emerald-300 truncate">{{ currentSelectedVoiceInfo.name }}</div>
                  <div class="text-[10px] text-slate-400 truncate">{{ currentSelectedVoiceInfo.style_display || currentSelectedVoiceInfo.description }}</div>
                </div>
              </div>
              <span class="text-[10px] font-bold text-emerald-400 bg-emerald-500/20 px-2 py-0.5 rounded shrink-0">
                Đang kích hoạt
              </span>
            </div>
          </div>

          <!-- TỐC ĐỘ ĐỌC (SPEED) -->
          <div class="space-y-2 pt-2">
            <div class="flex items-center justify-between text-xs font-bold">
              <span class="text-slate-300">Tốc độ đọc (Speed):</span>
              <span class="font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                {{ speechSpeed }}x
                <span v-if="speechSpeed === 1.25" class="text-[10px] text-emerald-300 font-normal">(Đề xuất TikTok)</span>
              </span>
            </div>
            
            <input
              type="range"
              v-model.number="speechSpeed"
              min="0.85"
              max="1.75"
              step="0.05"
              class="w-full accent-emerald-500 cursor-pointer"
            />

            <!-- CÁC MỐC NHANH -->
            <div class="flex items-center justify-between text-[10px] text-slate-500 pt-1">
              <button type="button" @click="speechSpeed = 1.0" class="hover:text-slate-300" :class="speechSpeed === 1.0 ? 'text-emerald-400 font-bold' : ''">
                1.0x (Tự nhiên)
              </button>
              <button type="button" @click="speechSpeed = 1.2" class="hover:text-slate-300" :class="speechSpeed === 1.2 ? 'text-emerald-400 font-bold' : ''">
                1.2x (Lưu loát)
              </button>
              <button type="button" @click="speechSpeed = 1.25" class="hover:text-slate-300" :class="speechSpeed === 1.25 ? 'text-emerald-400 font-bold' : ''">
                1.25x (TikTok Chuẩn)
              </button>
              <button type="button" @click="speechSpeed = 1.35" class="hover:text-slate-300" :class="speechSpeed === 1.35 ? 'text-emerald-400 font-bold' : ''">
                1.35x (Nhanh)
              </button>
            </div>
          </div>

          <!-- NÚT BẤM SINH GIỌNG ĐỌC CHÍNH -->
          <div class="pt-2">
            <button
              type="button"
              @click="generateTTS"
              :disabled="isGeneratingAudio || !scriptText.trim()"
              class="w-full py-3.5 bg-gradient-to-r from-emerald-500 via-teal-500 to-emerald-600 hover:from-emerald-400 hover:to-teal-400 text-slate-950 font-black text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center justify-center space-x-2.5 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
            >
              <span v-if="isGeneratingAudio" class="animate-spin text-lg">⏳</span>
              <span v-else class="text-lg">🔊</span>
              <span>
                {{ isGeneratingAudio ? 'Đang Chuyển Thành Giọng Đọc...' : 'BẮT ĐẦU ĐỌC & TẠO FILE ÂM THANH' }}
              </span>
            </button>
          </div>

        </div>

        <!-- CARD TRÌNH PHÁT ÂM THANH KHI ĐÃ CÓ KẾT QUẢ -->
        <div
          v-if="currentAudio"
          class="bg-gradient-to-br from-slate-950 via-slate-900 to-emerald-950/40 border-2 border-emerald-500/50 rounded-2xl p-6 shadow-2xl space-y-4 animate-fade-in"
        >
          <div class="flex items-center justify-between pb-3 border-b border-slate-800">
            <div class="flex items-center space-x-2">
              <span class="w-3 h-3 rounded-full bg-emerald-500 animate-pulse"></span>
              <h3 class="text-sm font-extrabold text-white">
                File Âm Thanh Đã Sẵn Sàng!
              </h3>
            </div>
            <span class="text-xs font-mono text-emerald-400 font-bold">
              {{ currentAudio.duration }} giây
            </span>
          </div>

          <!-- HTML5 AUDIO PLAYER NATIVE -->
          <div class="bg-slate-950/80 p-3 rounded-xl border border-slate-800">
            <audio
              ref="audioPlayerRef"
              :src="currentAudio.audio_url"
              controls
              autoplay
              class="w-full"
            ></audio>
          </div>

          <!-- THÔNG TIN CHI TIẾT -->
          <div class="grid grid-cols-3 gap-2 text-center text-xs">
            <div class="bg-slate-950/60 p-2 rounded-lg border border-slate-800/80">
              <span class="block text-[10px] text-slate-400">Thời lượng</span>
              <strong class="text-emerald-400 font-mono">{{ currentAudio.duration }}s</strong>
            </div>
            <div class="bg-slate-950/60 p-2 rounded-lg border border-slate-800/80">
              <span class="block text-[10px] text-slate-400">Dung lượng</span>
              <strong class="text-teal-400 font-mono">{{ formatFileSize(currentAudio.file_size) }}</strong>
            </div>
            <div class="bg-slate-950/60 p-2 rounded-lg border border-slate-800/80">
              <span class="block text-[10px] text-slate-400">Số từ</span>
              <strong class="text-amber-400 font-mono">{{ currentAudio.word_count }} từ</strong>
            </div>
          </div>

          <!-- HÀNH ĐỘNG: TẢI VỀ HOẶC DÙNG LÀM VIDEO -->
          <div class="flex flex-col sm:flex-row items-center gap-2 pt-2">
            <a
              :href="currentAudio.audio_url"
              download
              class="w-full sm:flex-1 py-2.5 bg-slate-800 hover:bg-slate-700 text-white font-bold text-xs rounded-xl transition-all flex items-center justify-center space-x-1.5"
            >
              <span>⬇️</span>
              <span>Tải File MP3</span>
            </a>

            <button
              type="button"
              @click="copyAudioLink"
              class="w-full sm:flex-1 py-2.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 font-bold text-xs rounded-xl transition-all flex items-center justify-center space-x-1.5"
            >
              <span>{{ isCopied ? '✅ Đã Copy' : '📋 Copy Link MP3' }}</span>
            </button>

            <button
              type="button"
              @click="cookVideoDirectly"
              class="w-full sm:flex-1 py-2.5 bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-black text-xs rounded-xl transition-all flex items-center justify-center space-x-1.5 shadow-md"
            >
              <span>🎬</span>
              <span>Ghép Vào Video Luôn</span>
            </button>
          </div>
        </div>

        <!-- CARD: COOK THÀNH VIDEO THÀNH PHẨM (TRỘN FOOTAGE + GIỌNG ĐỌC) -->
        <div id="cook-video-card" class="bg-gradient-to-br from-slate-950 via-slate-900 to-teal-950/40 border border-teal-500/40 rounded-2xl p-6 shadow-xl space-y-4 scroll-mt-6">
          <div class="flex items-center justify-between pb-3 border-b border-slate-800">
            <div class="flex items-center space-x-2">
              <span class="text-xl">🎬</span>
              <h3 class="text-sm font-extrabold text-white">
                {{ currentAudio ? 'Ghép Kho Clip Với File Giọng Đọc Vừa Thu Âm Này' : 'Cook Video Thành Phẩm 9:16 (Ghép Kho Clip + Giọng Đọc AI)' }}
              </h3>
            </div>
            <span class="text-[10px] text-teal-300 bg-teal-500/20 px-2 py-0.5 rounded-full font-bold">
              {{ currentAudio ? '🎙️ Dùng File Giọng Thu' : '1-Click Pipeline' }}
            </span>
          </div>

          <p class="text-xs text-slate-300 leading-relaxed">
            <span v-if="currentAudio">
              Hệ thống sử dụng <strong>chính xác file giọng đọc bạn vừa tạo</strong> (thời lượng: {{ currentAudio.duration }}s) ➔ Gom clip sạch trong kho ➔ Cắt lát xáo trộn lách bản quyền ➔ Đè thương hiệu {{ activeProfile?.name || 'Shop' }} ➔ <strong>Xuất video TikTok hoàn chỉnh!</strong>
            </span>
            <span v-else>
              Hệ thống tự động <strong>lấy text bạn nhập sinh giọng đọc AI</strong> ➔ Gom clip thực tế trong kho ➔ Cắt lát 4-7s xáo trộn lách bản quyền ➔ Đè thương hiệu {{ activeProfile?.name || 'Shop' }} ➔ <strong>Xuất video TikTok hoàn chỉnh!</strong>
            </span>
          </p>

          <!-- BOX THÔNG TIN FILE GIỌNG ĐỌC ĐANG CHỌN ĐỂ GHÉP (NẾU CÓ) -->
          <div v-if="currentAudio" class="p-3 bg-teal-950/50 border border-teal-500/40 rounded-xl space-y-2">
            <div class="flex items-center justify-between text-xs">
              <span class="font-bold text-teal-300 flex items-center space-x-1.5">
                <span>🎙️</span>
                <span>File giọng đọc nguồn:</span>
                <span class="font-mono text-white truncate max-w-[200px]">{{ currentAudio.filename || 'Voice Audio' }}</span>
              </span>
              <span class="text-[10px] bg-teal-500/20 text-teal-300 px-2 py-0.5 rounded-full font-bold">
                {{ currentAudio.duration ? currentAudio.duration + 's' : 'Đã sẵn sàng' }}
              </span>
            </div>
            <audio :src="currentAudio.audio_url" controls class="w-full h-8"></audio>
            <div class="flex items-center justify-between text-[10px] text-teal-200/80">
              <span>✓ Giữ nguyên vẹn 100% âm thanh đã thu âm</span>
              <button
                type="button"
                @click="currentAudio = null"
                class="text-slate-400 hover:text-rose-400 underline cursor-pointer"
              >
                Hủy chọn file này
              </button>
            </div>
          </div>

          <!-- CHỌN CHẾ ĐỘ GHÉP VIDEO -->
          <div class="grid grid-cols-2 gap-2 text-xs">
            <button
              type="button"
              @click="cookRemixMode = 'ai'"
              class="p-2.5 rounded-xl border text-left transition-all cursor-pointer"
              :class="cookRemixMode === 'ai' ? 'bg-teal-500/20 border-teal-500 text-teal-200' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
            >
              <div class="font-bold flex items-center space-x-1">
                <span>🌟</span>
                <span>AI Ghép Thông Minh</span>
              </div>
              <p class="text-[10px] text-slate-400 mt-1">Khớp từng câu kịch bản & Hook 3s</p>
            </button>

            <button
              type="button"
              @click="cookRemixMode = 'shuffle'"
              class="p-2.5 rounded-xl border text-left transition-all cursor-pointer"
              :class="cookRemixMode === 'shuffle' ? 'bg-amber-500/20 border-amber-500 text-amber-200' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
            >
              <div class="font-bold flex items-center space-x-1">
                <span>🎲</span>
                <span>Trộn Ngẫu Nhiên</span>
              </div>
              <p class="text-[10px] text-slate-400 mt-1">Băm lát đổi hash lách kiểm duyệt</p>
            </button>
          </div>

          <!-- TÍNH NĂNG MỚI: AI SCAN TRÁNH VIDEO CÓ CHỮ & WATERMARK -->
          <div class="p-3 bg-slate-900/90 rounded-xl border border-teal-500/30 flex items-center justify-between">
            <div class="space-y-0.5 pr-3">
              <div class="flex items-center space-x-1.5">
                <span class="text-sm">🛡️</span>
                <span class="text-xs font-bold text-white">AI Scan: Tránh Video Có Chữ & Watermark</span>
                <span class="text-[9px] bg-emerald-500/20 text-emerald-300 px-1.5 py-0.5 rounded font-bold">Khuyên dùng</span>
              </div>
              <p class="text-[10px] text-slate-400 leading-relaxed">
                AI tự động quét khung hình kho clip, loại bỏ video dính chữ, số điện thoại, phụ đề hoặc logo người khác để thành phẩm chuẩn thương hiệu {{ activeProfile?.name || 'Shop' }}.
              </p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer shrink-0">
              <input type="checkbox" v-model="avoidTextVideos" class="sr-only peer" />
              <div class="w-11 h-6 bg-slate-800 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-teal-500"></div>
            </label>
          </div>

          <!-- ĐIỀU KHIỂN TỐC ĐỘ & NHỊP CẮT CẢNH VIDEO -->
          <div class="p-3 bg-slate-900/80 rounded-xl border border-slate-800 space-y-2.5 text-xs">
            <!-- 1. TỐC ĐỘ GIỌNG ĐỌC AI -->
            <div class="flex items-center justify-between">
              <span class="text-slate-300 font-bold flex items-center space-x-1.5">
                <span>⚡</span>
                <span>Tốc độ giọng đọc AI:</span>
              </span>
              <div class="flex items-center space-x-1">
                <button
                  type="button"
                  v-for="spd in [1.0, 1.15, 1.25, 1.35]"
                  :key="spd"
                  @click="speechSpeed = spd"
                  class="px-2 py-0.5 rounded text-[10px] font-bold transition-all cursor-pointer"
                  :class="speechSpeed === spd ? 'bg-teal-500 text-slate-950 font-black' : 'bg-slate-800 text-slate-400 hover:text-white'"
                >
                  {{ spd }}x
                </button>
              </div>
            </div>

            <!-- 2. NHỊP ĐỘ CẮT CHUYỂN CẢNH VIDEO -->
            <div class="flex items-center justify-between pt-1 border-t border-slate-800/80">
              <span class="text-slate-300 font-bold flex items-center space-x-1.5">
                <span>✂️</span>
                <span>Nhịp cắt chuyển cảnh:</span>
              </span>
              <div class="flex items-center space-x-1">
                <button
                  type="button"
                  @click="slicePacing = 'fast'"
                  class="px-2 py-0.5 rounded text-[10px] font-bold transition-all cursor-pointer"
                  :class="slicePacing === 'fast' ? 'bg-amber-500 text-slate-950' : 'bg-slate-800 text-slate-400 hover:text-white'"
                  title="3 - 5s mỗi cảnh: Nhanh, dồn dập, giữ chân người xem"
                >
                  ⚡ Nhanh (3-5s)
                </button>
                <button
                  type="button"
                  @click="slicePacing = 'balanced'"
                  class="px-2 py-0.5 rounded text-[10px] font-bold transition-all cursor-pointer"
                  :class="slicePacing === 'balanced' ? 'bg-teal-500 text-slate-950' : 'bg-slate-800 text-slate-400 hover:text-white'"
                  title="4 - 7s mỗi cảnh: Chuẩn quảng cáo sản phẩm TikTok"
                >
                  🎯 Vừa (4-7s)
                </button>
                <button
                  type="button"
                  @click="slicePacing = 'slow'"
                  class="px-2 py-0.5 rounded text-[10px] font-bold transition-all cursor-pointer"
                  :class="slicePacing === 'slow' ? 'bg-blue-500 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'"
                  title="6 - 9s mỗi cảnh: Chậm rãi, chi tiết quy trình"
                >
                  🍃 Chậm (6-9s)
                </button>
              </div>
            </div>
          </div>

          <!-- ẢNH BÌA TỪ KHUNG HÌNH THẬT ĐẸP NHẤT (đồng bộ lưới trang cá nhân TikTok) -->
          <div class="p-3 bg-slate-900/90 rounded-xl border border-pink-500/30 space-y-1 text-xs">
            <div class="flex items-center justify-between">
              <div class="space-y-0.5 pr-2">
                <div class="flex items-center space-x-1.5">
                  <span class="text-sm">🖼️</span>
                  <span class="font-bold text-white">Tạo Ảnh Bìa (khung hình thật đẹp nhất)</span>
                </div>
                <p class="text-[10px] text-slate-400">
                  Tự chọn khung hình đẹp nhất của video rồi dựng theo mẫu thương hiệu của shop, dùng làm ảnh bìa TikTok/Shopee để trang cá nhân đồng bộ.
                  <NuxtLink to="/profiles" class="text-pink-300 hover:text-pink-200 underline">⚙️ Chỉnh kiểu ảnh bìa ở Cấu Hình Shop →</NuxtLink>
                </p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer shrink-0">
                <input type="checkbox" v-model="enableCoverImage" class="sr-only peer" />
                <div class="w-11 h-6 bg-slate-800 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-pink-500"></div>
              </label>
            </div>
          </div>

          <!-- TÍNH NĂNG MỚI: PHỤ ĐỀ TỰ ĐỘNG THEO LỜI ĐỌC (STYLE CAPCUT) -->
          <div class="p-3 bg-slate-900/90 rounded-xl border border-sky-500/30 space-y-2.5 text-xs">
            <div class="flex items-center justify-between">
              <div class="space-y-0.5 pr-2">
                <div class="flex items-center space-x-1.5">
                  <span class="text-sm">📝</span>
                  <span class="font-bold text-white">Phụ Đề Tự Động Theo Lời Đọc (Style CapCut)</span>
                  <span class="text-[9px] bg-sky-500/20 text-sky-300 px-1.5 py-0.5 rounded font-bold">Nói đến đâu sub đến đó</span>
                </div>
                <p class="text-[10px] text-slate-400">
                  Tự động chia kịch bản thành từng câu ngắn 3-5 từ, nhảy phụ đề khớp chính xác với giọng đọc AI.
                </p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer shrink-0">
                <input type="checkbox" v-model="enableAutoSub" class="sr-only peer" />
                <div class="w-11 h-6 bg-slate-800 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-sky-500"></div>
              </label>
            </div>

            <div v-if="enableAutoSub" class="pt-2 border-t border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <span class="text-slate-400 text-[11px] font-semibold">Kiểu hiển thị phụ đề:</span>
              <div class="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  @click="subStyle = 'karaoke_yellow'"
                  class="px-2.5 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer"
                  :class="subStyle === 'karaoke_yellow' ? 'bg-gradient-to-r from-amber-400 to-yellow-300 text-slate-950 font-black shadow-md' : 'bg-slate-800 text-slate-400 hover:text-white'"
                >
                  🔥 Chữ Trắng Nảy Chữ Vàng
                </button>
                <button
                  type="button"
                  @click="subStyle = 'box_yellow'"
                  class="px-2 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer"
                  :class="subStyle === 'box_yellow' ? 'bg-amber-400 text-slate-950' : 'bg-slate-800 text-slate-400 hover:text-white'"
                >
                  💛 Hộp Vàng Mờ
                </button>
                <button
                  type="button"
                  @click="subStyle = 'box_white'"
                  class="px-2 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer"
                  :class="subStyle === 'box_white' ? 'bg-slate-200 text-slate-950' : 'bg-slate-800 text-slate-400 hover:text-white'"
                >
                  🤍 Hộp Trắng Mờ
                </button>
              </div>
            </div>
          </div>
          <button
            type="button"
            @click="cookVideoDirectly"
            :disabled="isCookingVideo || (!scriptText.trim() && !currentAudio)"
            class="w-full py-3.5 bg-gradient-to-r from-teal-500 via-emerald-500 to-teal-400 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-black text-sm rounded-xl shadow-lg shadow-teal-500/20 transition-all flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
          >
            <span v-if="isCookingVideo" class="animate-spin text-lg">⏳</span>
            <span v-else class="text-lg">🚀</span>
            <span>
              {{ isCookingVideo
                  ? 'Đang Cắt Ghép & Render Video...'
                  : (currentAudio
                      ? 'GHÉP KHO CLIP VỚI FILE GIỌNG ĐỌC NÀY THÀNH VIDEO (9:16)'
                      : 'TỰ ĐỘNG THU ÂM & COOK THÀNH VIDEO THÀNH PHẨM (9:16)') }}
            </span>
          </button>

          <!-- TIẾN ĐỘ COOK VIDEO THỜI GIAN THỰC -->
          <div v-if="videoJob" class="p-3.5 bg-slate-950/80 rounded-xl border border-slate-800 space-y-2">
            <div class="flex items-center justify-between text-xs font-bold">
              <span class="text-slate-300 flex items-center space-x-1.5">
                <span class="animate-spin" v-if="videoJob.status === 'PROCESSING' || videoJob.status === 'PENDING'">⏳</span>
                <span v-else-if="videoJob.status === 'COMPLETED'">✅</span>
                <span v-else>❌</span>
                <span>{{ videoJob.progress_message || 'Đang xử lý...' }}</span>
              </span>
              <span class="font-mono text-emerald-400">{{ videoJob.progress || 0 }}%</span>
            </div>

            <!-- THANH TIẾN ĐỘ -->
            <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
              <div
                class="bg-gradient-to-r from-teal-500 to-emerald-400 h-full transition-all duration-300"
                :style="{ width: `${videoJob.progress || 0}%` }"
              ></div>
            </div>
          </div>

          <!-- KẾT QUẢ VIDEO THÀNH PHẨM KHI HOÀN TẤT -->
          <div v-if="cookedVideoResult" class="p-4 bg-emerald-950/30 border border-emerald-500/40 rounded-xl space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-emerald-300 flex items-center space-x-1">
                <span>🎉</span>
                <span>Video Thành Phẩm Đã Sẵn Sàng!</span>
              </span>
              <span class="text-[11px] font-mono text-emerald-400 font-bold">
                {{ cookedVideoResult.duration }}s • 9:16 Full HD
              </span>
            </div>

            <!-- VIDEO PLAYER PREVIEW -->
            <div class="rounded-xl overflow-hidden bg-black aspect-[9/16] max-h-80 mx-auto flex items-center justify-center">
              <video
                :src="cookedVideoResult.file_url || cookedVideoResult.file"
                controls
                autoplay
                class="h-full w-auto object-contain"
              ></video>
            </div>

            <!-- 4 TAB CAPTION ĐỘC NHẤT CHO TỪNG KÊNH -->
            <div v-if="cookedVideoResult.caption || cookedVideoResult.caption_tiktok" class="bg-slate-950/80 p-2.5 rounded-lg border border-slate-800 text-xs space-y-2">
              <div class="flex items-center justify-between pb-1.5 border-b border-slate-800/80">
                <span class="text-[10px] font-bold text-amber-400 flex items-center space-x-1">
                  <span>✨</span>
                  <span>4 Caption Chuẩn SEO Từng Kênh:</span>
                </span>
                <button
                  type="button"
                  @click="copyCurrentCaption"
                  class="text-[10px] px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-all flex items-center space-x-1"
                >
                  <span>{{ copiedCapTab === activeCookedCapTab ? '✅ Đã chép!' : '📋 Sao chép' }}</span>
                </button>
              </div>

              <!-- NÚT CHUYỂN TAB 4 NỀN TẢNG -->
              <div class="grid grid-cols-4 gap-1 p-0.5 bg-slate-900 rounded-lg">
                <button
                  type="button"
                  @click="activeCookedCapTab = 'tiktok'"
                  :class="activeCookedCapTab === 'tiktok' ? 'bg-cyan-500/20 text-cyan-300 font-bold border border-cyan-500/40' : 'text-slate-400 hover:text-slate-200'"
                  class="py-1 text-[10px] rounded-md transition-all text-center flex items-center justify-center space-x-0.5"
                >
                  <span>🎵</span>
                  <span>TikTok</span>
                </button>
                <button
                  type="button"
                  @click="activeCookedCapTab = 'shopee'"
                  :class="activeCookedCapTab === 'shopee' ? 'bg-orange-500/20 text-orange-300 font-bold border border-orange-500/40' : 'text-slate-400 hover:text-slate-200'"
                  class="py-1 text-[10px] rounded-md transition-all text-center flex items-center justify-center space-x-0.5"
                >
                  <span>🛍️</span>
                  <span>Shopee</span>
                </button>
                <button
                  type="button"
                  @click="activeCookedCapTab = 'facebook'"
                  :class="activeCookedCapTab === 'facebook' ? 'bg-blue-500/20 text-blue-300 font-bold border border-blue-500/40' : 'text-slate-400 hover:text-slate-200'"
                  class="py-1 text-[10px] rounded-md transition-all text-center flex items-center justify-center space-x-0.5"
                >
                  <span>📘</span>
                  <span>Reels</span>
                </button>
                <button
                  type="button"
                  @click="activeCookedCapTab = 'youtube'"
                  :class="activeCookedCapTab === 'youtube' ? 'bg-red-500/20 text-red-300 font-bold border border-red-500/40' : 'text-slate-400 hover:text-slate-200'"
                  class="py-1 text-[10px] rounded-md transition-all text-center flex items-center justify-center space-x-0.5"
                >
                  <span>🔴</span>
                  <span>Shorts</span>
                </button>
              </div>

              <!-- NỘI DUNG CAPTION THEO TAB -->
              <p class="text-[11px] text-slate-300 leading-relaxed font-sans line-clamp-4 select-all whitespace-pre-line bg-slate-900/60 p-2 rounded-lg border border-slate-800/50">
                {{ currentActiveCaption }}
              </p>
            </div>

            <!-- HÀNH ĐỘNG TẢI VỀ HOẶC XEM THÊM -->
            <div class="flex items-center gap-2 pt-1">
              <a
                :href="cookedVideoResult.file_url || cookedVideoResult.file"
                download
                class="flex-1 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-xl transition-all flex items-center justify-center space-x-1.5"
              >
                <span>⬇️</span>
                <span>Tải Video MP4 Về Máy</span>
              </a>
              <NuxtLink
                to="/factory"
                class="px-3.5 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 font-bold text-xs rounded-xl transition-all flex items-center space-x-1"
              >
                <span>🎬 Vào Xưởng</span>
              </NuxtLink>
            </div>
          </div>

        </div>

      </div>

    </div>

    <!-- KHU VỰC LỊCH SỬ CÁC FILE ĐÃ TẠO GẦN ĐÂY -->
    <div class="bg-slate-950 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
      <div class="flex items-center justify-between pb-3 border-b border-slate-800">
        <div class="flex items-center space-x-2">
          <span class="text-lg">📁</span>
          <h3 class="text-sm font-extrabold text-white">
            Kho Âm Thanh TTS Đã Tạo Gần Đây
          </h3>
        </div>
        <button
          type="button"
          @click="fetchHistory"
          class="text-xs text-emerald-400 hover:text-emerald-300 flex items-center space-x-1"
        >
          <span>🔄</span>
          <span>Làm mới</span>
        </button>
      </div>

      <div v-if="isLoadingHistory" class="text-center py-8 text-slate-500 text-xs">
        Đang tải danh sách âm thanh...
      </div>

      <div v-else-if="historyList.length === 0" class="text-center py-8 text-slate-500 text-xs">
        Chưa có file âm thanh nào được tạo. Hãy nhập text ở trên và bấm đọc nhé!
      </div>

      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        <div
          v-for="(item, idx) in historyList"
          :key="idx"
          class="bg-slate-900/70 border border-slate-800 hover:border-slate-700 p-3.5 rounded-xl flex items-center justify-between space-x-3 transition-all"
        >
          <div class="min-w-0 flex-1">
            <span class="text-xs font-mono font-bold text-slate-200 truncate block">
              {{ item.filename }}
            </span>
            <span class="text-[10px] text-slate-500 block mt-0.5">
              {{ formatFileSize(item.size) }} • {{ formatDate(item.created_at) }}
            </span>
          </div>

          <div class="flex items-center space-x-1.5 shrink-0">
            <button
              type="button"
              @click="selectAudioForRemix(item)"
              class="px-2 py-1.5 rounded-lg bg-teal-500/15 hover:bg-teal-500 text-teal-300 hover:text-slate-950 text-[10px] font-bold flex items-center space-x-1 transition-all cursor-pointer"
              title="Dùng file giọng đọc này để cook video"
            >
              <span>🎬</span>
              <span>Ghép Video</span>
            </button>
            <button
              type="button"
              @click="playHistoryAudio(item)"
              class="w-7 h-7 rounded-lg bg-emerald-500/10 hover:bg-emerald-500 text-emerald-400 hover:text-slate-950 text-xs flex items-center justify-center transition-all cursor-pointer"
              title="Nghe thử"
            >
              ▶
            </button>
            <a
              :href="item.audio_url"
              download
              class="w-7 h-7 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs flex items-center justify-center transition-all"
              title="Tải về"
            >
              ⬇
            </a>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useBrandProfile } from '~/composables/useBrandProfile'
import { useVoices } from '~/composables/useVoices'

const route = useRoute()
const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8008'

const { activeProfile } = useBrandProfile()
const { voices, fetchVoices, getVoiceById } = useVoices()

// State giao diện
const activeInputMode = ref<'manual' | 'ai'>('manual')
const scriptText = ref('')
const selectedVoice = ref('Adam bựa')
const speechSpeed = ref(1.15)
const saveToScriptsDb = ref(false)

// State tìm kiếm & bộ lọc giọng đọc
const voiceSearchQuery = ref('')
const voiceGenderFilter = ref<'all' | 'male' | 'female'>('all')
const voiceCategoryFilter = ref<'all' | 'hot' | 'clone' | 'doc_truyen'>('all')

// Giọng đang được chọn chi tiết
const currentSelectedVoiceInfo = computed(() => {
  return getVoiceById(selectedVoice.value) || voices.value.find(v => v.id === selectedVoice.value)
})

// Danh sách giọng đọc sau lọc
const filteredVoices = computed(() => {
  let list = voices.value || []

  // Tìm kiếm theo từ khóa
  if (voiceSearchQuery.value.trim()) {
    const q = voiceSearchQuery.value.toLowerCase().trim()
    list = list.filter(v =>
      v.name.toLowerCase().includes(q) ||
      v.id.toLowerCase().includes(q) ||
      (v.style_display && v.style_display.toLowerCase().includes(q)) ||
      (v.badge && v.badge.toLowerCase().includes(q)) ||
      (v.region && v.region.toLowerCase().includes(q)) ||
      (v.aliases && v.aliases.some(a => a.toLowerCase().includes(q)))
    )
  }

  // Lọc theo giới tính
  if (voiceGenderFilter.value !== 'all') {
    list = list.filter(v => v.gender === voiceGenderFilter.value)
  }

  // Lọc theo danh mục phong cách
  if (voiceCategoryFilter.value === 'hot') {
    list = list.filter(v => v.badge?.includes('Hot') || v.style?.includes('viral') || v.style?.includes('bua'))
  } else if (voiceCategoryFilter.value === 'clone') {
    list = list.filter(v => v.engine === 'clone')
  } else if (voiceCategoryFilter.value === 'doc_truyen') {
    list = list.filter(v => v.style?.includes('doc_truyen') || v.badge?.includes('kể chuyện') || v.badge?.includes('Kể chuyện'))
  }

  return list
})

// State AI viết kịch bản
const aiPrompt = ref('')
const aiStyle = ref('ban_hang')
const aiTargetSeconds = ref(45)
const isGeneratingScript = ref(false)

// State tạo TTS Audio
const isGeneratingAudio = ref(false)
const currentAudio = ref<any>(null)
const audioPlayerRef = ref<HTMLAudioElement | null>(null)
const isCopied = ref(false)

// State Cook Video Thành Phẩm 9:16 (Ghép Kho Clip + Lời Đọc Text)
const cookRemixMode = ref<'ai' | 'shuffle'>('ai')
const avoidTextVideos = ref(true) // AI scan qua tránh video có chữ
const slicePacing = ref<'fast' | 'balanced' | 'slow'>('balanced') // Nhịp cắt video: nhanh (3-5s), vừa (4-7s), chậm (6-9s)
const enableHookText = ref(false) // Hook đè lên video: mặc định TẮT (đã có ảnh bìa)
const enableCoverImage = ref(true) // Tạo ảnh bìa từ khung hình thật đẹp nhất
const customHookText = ref('') // Câu Hook tự gõ (để trống AI tự bốc)
const hookStyle = ref<'cover_only' | 'intro_3s' | 'top_banner'>('cover_only') // Kiểu hiển thị Hook: Chỉ làm bìa, hiện 2s đầu, hoặc cố định
const hookColor = ref<'yellow' | 'white'>('yellow') // Màu sắc Hook
const enableAutoSub = ref(true) // Bật phụ đề tự động nhảy theo giọng đọc CapCut
const subStyle = ref<'karaoke_yellow' | 'box_yellow' | 'box_white'>('karaoke_yellow') // Kiểu phụ đề: nảy chữ vàng hoặc hộp mờ
const isCookingVideo = ref(false)
const videoJob = ref<any>(null)
const cookedVideoResult = ref<any>(null)
const activeCookedCapTab = ref<'tiktok' | 'shopee' | 'facebook' | 'youtube'>('tiktok')
const copiedCapTab = ref<string | null>(null)
let cookPollTimer: any = null

const currentActiveCaption = computed(() => {
  if (!cookedVideoResult.value) return ''
  const res = cookedVideoResult.value
  if (activeCookedCapTab.value === 'tiktok') {
    return res.caption_tiktok || res.caption_ecommerce || res.caption || ''
  }
  if (activeCookedCapTab.value === 'shopee') {
    return res.caption_shopee || res.caption_ecommerce || res.caption || ''
  }
  if (activeCookedCapTab.value === 'facebook') {
    return res.caption_facebook || res.caption_social || res.caption || ''
  }
  if (activeCookedCapTab.value === 'youtube') {
    return res.caption_youtube || res.caption_social || res.caption || ''
  }
  return res.caption || ''
})

function copyCurrentCaption() {
  const text = currentActiveCaption.value
  if (!text) return
  if (navigator?.clipboard?.writeText) {
    navigator.clipboard.writeText(text)
    copiedCapTab.value = activeCookedCapTab.value
    setTimeout(() => {
      copiedCapTab.value = null
    }, 2000)
  }
}

// State Lịch sử
const historyList = ref<any[]>([])
const isLoadingHistory = ref(false)

// Gợi ý chủ đề nhanh cho AI theo Shop
const sampleAIPrompts = computed(() => {
  const brand = activeProfile.value?.name || 'Shop'
  const niche = (activeProfile.value?.niche || '').toLowerCase()
  const product = activeProfile.value?.main_products || 'Sản phẩm'
  const usp = activeProfile.value?.usp_highlights || 'Chất lượng cao, bảo hành dài hạn'

  if (niche.includes('bạt') || niche.includes('thủy sản')) {
    return [
      `Mẫu ${product} nuôi lươn không bùn hiệu quả`,
      `Độ bền chất liệu tại ${brand}`,
      `Bể nuôi thủy sản tiết kiệm 70% chi phí`,
      `Ưu đãi đặt hàng ${brand} hôm nay`
    ]
  }

  return [
    `Bí quyết chọn ${product} chính hãng tại ${brand}`,
    `Ưu đãi đặc biệt từ ${brand} trong tuần này`,
    `${product} - ${usp}`,
    `Hướng dẫn sử dụng ${product} hiệu quả nhất`
  ]
})

// Tính toán số từ và thời lượng ước tính
const currentWordCount = computed(() => {
  const trimmed = scriptText.value.trim()
  return trimmed ? trimmed.split(/\s+/).length : 0
})

const estimatedDuration = computed(() => {
  if (currentWordCount.value === 0) return 0
  // Ở tốc độ bình thường: ~2.8 từ / giây. Ở tốc độ speechSpeed:
  const wordsPerSec = 2.8 * (speechSpeed.value / 1.0)
  return Math.round((currentWordCount.value / wordsPerSec) * 10) / 10
})

// Xóa trắng văn bản
function clearText() {
  scriptText.value = ''
  currentAudio.value = null
}

// Điền nhanh mẫu văn bản
function fillSampleText(type: string) {
  const brand = activeProfile.value?.name || 'Shop'
  const product = activeProfile.value?.main_products || 'Sản phẩm mới'
  const usp = activeProfile.value?.usp_highlights || 'Bảo hành uy tín, chất lượng hàng đầu'
  const cta = activeProfile.value?.default_cta || 'Nhấp ngay giỏ hàng góc trái video săn ưu đãi nhé!'

  if (type === 'bao_gia') {
    scriptText.value = `Báo giá mới nhất từ ${brand}: ${product}. Cam kết ${usp}, nhận hàng kiểm tra trước khi thanh toán. ${cta}`
  } else if (type === 'nuoi_luon') {
    scriptText.value = `Kinh nghiệm lựa chọn ${product} chuẩn nhất: Đừng ham rẻ mua hàng trôi nổi. Chọn ${brand} để yên tâm về ${usp}. ${cta}`
  } else if (type === 'ron_xa') {
    scriptText.value = `Điểm khác biệt lớn nhất tại ${brand} chính là ${usp}. Mọi người ${cta}`
  }
}

// Gọi API sinh kịch bản AI
async function generateAIScript() {
  if (!aiPrompt.value.trim()) return
  isGeneratingScript.value = true

  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/tts/ai-script/`, {
      method: 'POST',
      body: {
        prompt: aiPrompt.value.trim(),
        style: aiStyle.value,
        target_seconds: aiTargetSeconds.value,
        profile_id: activeProfile.value?.id
      }
    })

    if (res && res.script) {
      scriptText.value = res.script
      // Tự động chuyển tab sang xem và sửa kịch bản
      activeInputMode.value = 'manual'
    } else {
      alert('Không nhận được kịch bản từ AI, vui lòng thử lại!')
    }
  } catch (err: any) {
    console.error('Lỗi sinh kịch bản:', err)
    alert(err?.data?.error || 'Có lỗi khi kết nối tới AI kịch bản!')
  } finally {
    isGeneratingScript.value = false
  }
}

// Gọi API sinh TTS Audio
async function generateTTS() {
  if (!scriptText.value.trim()) {
    alert('Vui lòng nhập nội dung cần đọc!')
    return
  }

  isGeneratingAudio.value = true
  currentAudio.value = null

  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/tts/generate/`, {
      method: 'POST',
      body: {
        text: scriptText.value.trim(),
        voice: selectedVoice.value,
        speed: speechSpeed.value,
        save_to_script: saveToScriptsDb.value
      }
    })

    if (res && res.success) {
      currentAudio.value = res
      // Tải lại lịch sử
      fetchHistory()
    } else {
      alert('Không thể tạo file âm thanh!')
    }
  } catch (err: any) {
    console.error('Lỗi tạo TTS:', err)
    alert(err?.data?.error || 'Có lỗi khi tạo giọng đọc AI!')
  } finally {
    isGeneratingAudio.value = false
  }
}

// Lấy lịch sử file TTS
async function fetchHistory() {
  isLoadingHistory.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/tts/history/`)
    if (res && res.history) {
      historyList.value = res.history
    }
  } catch (err) {
    console.error('Lỗi lấy lịch sử:', err)
  } finally {
    isLoadingHistory.value = false
  }
}

// Phát audio từ lịch sử
function playHistoryAudio(item: any) {
  currentAudio.value = {
    audio_url: item.audio_url,
    relative_url: item.relative_url || item.audio_url,
    duration: '—',
    file_size: item.size,
    word_count: '—',
    filename: item.filename
  }
}

// Chọn audio từ lịch sử làm nguồn chính để Cook Video
function selectAudioForRemix(item: any) {
  currentAudio.value = {
    audio_url: item.audio_url,
    relative_url: item.relative_url || item.audio_url,
    duration: item.duration || '—',
    file_size: item.size,
    word_count: '—',
    filename: item.filename,
    voice: selectedVoice.value
  }
  const el = document.getElementById('cook-video-card')
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
}

// Copy link audio
function copyAudioLink() {
  if (!currentAudio.value?.audio_url) return
  navigator.clipboard.writeText(currentAudio.value.audio_url)
  isCopied.value = true
  setTimeout(() => {
    isCopied.value = false
  }, 2000)
}

// Định dạng dung lượng
function formatFileSize(bytes: number) {
  if (!bytes) return '0 B'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return Math.round(bytes / 1024) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

// Định dạng ngày giờ
function formatDate(timestamp: number) {
  if (!timestamp) return ''
  const date = new Date(timestamp * 1000)
  return date.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) + ' ' + date.toLocaleDateString('vi-VN')
}

// Cook Video Thành Phẩm 9:16 (Ghép Kho Clip Với File Giọng Đọc Vừa Thu Âm Này)
async function cookVideoDirectly() {
  if (!scriptText.value.trim() && !currentAudio.value) {
    alert('Vui lòng nhập văn bản hoặc chọn một file giọng đọc trước khi cook video!')
    return
  }

  // Nếu người dùng chưa bấm tạo giọng đọc trước đó, tự động sinh file giọng đọc từ text trước
  if (!currentAudio.value && scriptText.value.trim()) {
    isCookingVideo.value = true
    videoJob.value = {
      status: 'PROCESSING',
      progress: 5,
      progress_message: 'Đang tự động thu âm giọng đọc AI từ kịch bản...'
    }
    try {
      await generateTTS()
      if (!currentAudio.value) {
        isCookingVideo.value = false
        videoJob.value = null
        return
      }
    } catch (e: any) {
      isCookingVideo.value = false
      videoJob.value = null
      alert('Không thể tạo file giọng đọc: ' + (e?.message || 'Vui lòng thử lại!'))
      return
    }
  }

  if (cookPollTimer) {
    clearInterval(cookPollTimer)
    cookPollTimer = null
  }

  isCookingVideo.value = true
  cookedVideoResult.value = null
  videoJob.value = {
    status: 'PENDING',
    progress: 10,
    progress_message: 'Đang gửi yêu cầu vào hàng đợi Xưởng video...'
  }

  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/render/remix/`, {
      method: 'POST',
      body: {
        custom_script: scriptText.value.trim(),
        custom_audio: currentAudio.value?.relative_url || currentAudio.value?.audio_url || '',
        voice: selectedVoice.value,
        speed: speechSpeed.value,
        remix_mode: cookRemixMode.value,
        avoid_text: avoidTextVideos.value,
        slice_pacing: slicePacing.value,
        enable_hook: false,
        enable_cover: enableCoverImage.value,
        hook_text: customHookText.value.trim(),
        hook_style: hookStyle.value,
        hook_color: hookColor.value,
        enable_sub: enableAutoSub.value,
        sub_style: subStyle.value
      }
    })

    const jobId = res?.job?.id || res?.job_id
    if (!jobId) {
      throw new Error(res?.message || 'Không nhận được mã tiến trình render!')
    }

    videoJob.value = res.job || {
      id: jobId,
      status: 'PROCESSING',
      progress: 10,
      progress_message: 'Đang chuẩn bị nguyên liệu video và giọng đọc...'
    }

    // Bắt đầu polling trạng thái job
    cookPollTimer = setInterval(async () => {
      try {
        const jobRes = await $fetch<any>(`${apiBase}/api/v1/jobs/${jobId}/`)
        if (jobRes) {
          videoJob.value = jobRes
          if (jobRes.status === 'COMPLETED') {
            clearInterval(cookPollTimer)
            cookPollTimer = null
            isCookingVideo.value = false
            cookedVideoResult.value = jobRes.result_data || {
              duration: estimatedDuration.value,
              file_url: jobRes.result_data?.file_url || jobRes.result_data?.file
            }
          } else if (jobRes.status === 'FAILED') {
            clearInterval(cookPollTimer)
            cookPollTimer = null
            isCookingVideo.value = false
            alert('Tiến trình render video thất bại: ' + (jobRes.error_message || jobRes.progress_message || 'Lỗi không xác định'))
          }
        }
      } catch (pollErr) {
        console.error('Lỗi kiểm tra tiến độ video job:', pollErr)
      }
    }, 1500)

  } catch (err: any) {
    console.error('Lỗi khi kích hoạt render:', err)
    isCookingVideo.value = false
    videoJob.value = null
    alert(err?.data?.error || err?.message || 'Có lỗi xảy ra khi bắt đầu cook video!')
  }
}

onMounted(async () => {
  if (route.query.text) {
    scriptText.value = String(route.query.text)
  }
  await fetchVoices()
  if (activeProfile.value?.default_voice) {
    selectedVoice.value = activeProfile.value.default_voice
  } else if (voices.value.some(v => v.id === 'Adam bựa')) {
    selectedVoice.value = 'Adam bựa'
  }
  fetchHistory()
})

onUnmounted(() => {
  if (cookPollTimer) {
    clearInterval(cookPollTimer)
    cookPollTimer = null
  }
})
</script>
