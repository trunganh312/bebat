<template>
  <div class="space-y-8">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-white flex items-center space-x-2">
          <span>🏪</span>
          <span>Hồ Sơ Thương Hiệu & Ngành Hàng Đa Năng</span>
        </h1>
        <p class="text-xs text-slate-400 mt-1">
          Tùy biến 100% để làm video cho <strong>bất kỳ ngành hàng nào</strong>: Thời trang, Mỹ phẩm, Đồ gia dụng, Ăn vặt, Bể bạt, Cơ khí... AI sẽ tự động viết kịch bản, chọn giọng đọc và gắn giỏ hàng theo đúng Shop đang chọn.
        </p>
      </div>

      <div class="flex items-center space-x-3">
        <button
          type="button"
          @click="openCreateModal"
          class="px-4 py-2.5 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 text-xs font-black rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-1.5 cursor-pointer"
        >
          <span>➕</span>
          <span>Thêm Shop / Ngành Hàng Mới</span>
        </button>
        <button
          type="button"
          @click="refreshData"
          class="p-2.5 bg-slate-900 hover:bg-slate-800 text-slate-300 rounded-xl border border-slate-700 transition-all cursor-pointer"
          title="Tải lại"
        >
          <span>🔄</span>
        </button>
      </div>
    </div>

    <!-- KHỐI 1: SHOP ĐANG KÍCH HOẠT HIỆN TẠI (ACTIVE SHOP) -->
    <div v-if="activeProfile" class="relative overflow-hidden bg-gradient-to-br from-slate-900 via-slate-950 to-emerald-950/40 border-2 border-emerald-500/60 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-6">
      <div class="absolute -top-12 -right-12 w-48 h-48 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none"></div>

      <!-- BANNER TRÊN CÙNG CỦA ACTIVE SHOP -->
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div class="flex items-center space-x-4">
          <div class="w-14 h-14 rounded-2xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-3xl shadow-lg shadow-emerald-500/25 shrink-0">
            🏪
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-emerald-500 text-slate-950 shadow-sm animate-pulse">
                ✓ SHOP ĐANG HOẠT ĐỘNG
              </span>
              <span class="text-xs text-emerald-400 font-mono font-bold">
                {{ activeProfile.niche }}
              </span>
            </div>
            <h2 class="text-2xl font-black text-white mt-1">
              {{ activeProfile.name }}
            </h2>
            <p v-if="activeProfile.slogan" class="text-xs text-slate-400 italic mt-0.5">
              "{{ activeProfile.slogan }}"
            </p>
          </div>
        </div>

        <div class="flex items-center space-x-2">
          <button
            type="button"
            @click="openEditModal(activeProfile)"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-xl text-xs font-bold border border-slate-700 transition-all flex items-center space-x-1.5 cursor-pointer"
          >
            <span>✏️</span>
            <span>Chỉnh Sửa Cấu Hình</span>
          </button>
        </div>
      </div>

      <!-- THÔNG SỐ CHI TIẾT CỦA ACTIVE SHOP -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5 text-xs">
        <!-- CỘT 1: SẢN PHẨM & USP -->
        <div class="p-4 bg-slate-950/70 rounded-2xl border border-slate-800/80 space-y-3">
          <h3 class="font-bold text-emerald-400 uppercase tracking-wider text-[11px] flex items-center space-x-1.5">
            <span>📦</span>
            <span>Sản Phẩm & Điểm Mạnh (USP)</span>
          </h3>
          <div>
            <span class="text-slate-500 block text-[10px]">Sản phẩm chủ lực:</span>
            <p class="text-slate-200 font-medium leading-relaxed mt-0.5">
              {{ activeProfile.main_products }}
            </p>
          </div>
          <div>
            <span class="text-slate-500 block text-[10px]">Lợi thế cạnh tranh (USP):</span>
            <p class="text-amber-300/90 font-medium leading-relaxed mt-0.5">
              {{ activeProfile.usp_highlights }}
            </p>
          </div>
          <div v-if="activeProfile.target_audience">
            <span class="text-slate-500 block text-[10px]">Khách hàng mục tiêu:</span>
            <p class="text-slate-300 mt-0.5">
              {{ activeProfile.target_audience }}
            </p>
          </div>
        </div>

        <!-- CỘT 2: PHONG CÁCH AI & GIỌNG ĐỌC -->
        <div class="p-4 bg-slate-950/70 rounded-2xl border border-slate-800/80 space-y-3">
          <h3 class="font-bold text-teal-400 uppercase tracking-wider text-[11px] flex items-center space-x-1.5">
            <span>🎙️</span>
            <span>Phong Cách AI & Giọng Đọc</span>
          </h3>
          <div>
            <span class="text-slate-500 block text-[10px]">Tone giọng kịch bản:</span>
            <span class="inline-block px-2.5 py-1 bg-teal-500/10 text-teal-300 border border-teal-500/20 rounded-lg font-bold text-[11px] mt-1">
              {{ activeProfile.tone_of_voice_display || activeProfile.tone_of_voice }}
            </span>
          </div>
          <div>
            <span class="text-slate-500 block text-[10px]">Giọng thuyết minh mặc định:</span>
            <p class="text-white font-mono font-semibold mt-0.5 flex items-center space-x-2">
              <span>{{ getVoiceLabel(activeProfile.default_voice) }}</span>
              <span class="text-slate-400 font-sans text-[10px]">({{ activeProfile.voice_speed }}x)</span>
            </p>
          </div>
          <div>
            <span class="text-slate-500 block text-[10px]">Kiểu chữ Hook CapCut (0-4s):</span>
            <p class="text-amber-400 font-semibold mt-0.5">
              {{ activeProfile.hook_style_display || activeProfile.hook_style }}
            </p>
          </div>
          <div>
            <div class="flex items-center justify-between">
              <span class="text-slate-500 block text-[10px]">System Prompt AI:</span>
              <button
                type="button"
                @click="openViewSystemPromptModal(activeProfile)"
                class="text-[10px] text-cyan-400 hover:text-cyan-300 font-bold underline cursor-pointer"
              >
                Xem chi tiết →
              </button>
            </div>
            <p class="text-cyan-300 font-semibold text-[11px] mt-0.5 flex items-center space-x-1.5">
              <span>🧠</span>
              <span>{{ activeProfile.system_prompt ? 'Tùy biến riêng (' + activeProfile.system_prompt.length + ' ký tự)' : 'Tự động tổng hợp chuẩn' }}</span>
            </p>
          </div>
          <div v-if="activeProfile.custom_prompt_instructions">
            <span class="text-slate-500 block text-[10px]">Lời dặn riêng cho AI:</span>
            <p class="text-slate-300 italic text-[11px] mt-0.5 line-clamp-2">
              "{{ activeProfile.custom_prompt_instructions }}"
            </p>
          </div>
        </div>

        <!-- CỘT 3: GIỎ HÀNG E2E & LIÊN HỆ -->
        <div class="p-4 bg-slate-950/70 rounded-2xl border border-slate-800/80 space-y-3">
          <h3 class="font-bold text-pink-400 uppercase tracking-wider text-[11px] flex items-center space-x-1.5">
            <span>🛒</span>
            <span>Giỏ Hàng E2E & Link Đa Kênh</span>
          </h3>
          <div class="space-y-1.5">
            <div class="p-2 bg-slate-900 rounded-xl border border-emerald-500/20">
              <span class="text-emerald-400 font-bold block text-[10px]">🎵 Giỏ Hàng TikTok Shop (E2E):</span>
              <p class="text-white font-semibold text-[11px] mt-0.5 truncate">
                {{ activeProfile.default_product_title || 'Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung' }}
              </p>
              <span class="text-[10px] font-mono text-slate-400">Product ID: <strong class="text-emerald-300">{{ activeProfile.default_product_id || 'Chưa cấu hình' }}</strong></span>
            </div>
            <div class="p-2 bg-slate-900 rounded-xl border border-amber-500/20">
              <span class="text-amber-400 font-bold block text-[10px]">🧡 Giỏ Hàng Shopee Video (E2E):</span>
              <p class="text-white font-semibold text-[11px] mt-0.5 truncate">
                {{ activeProfile.default_shopee_product_title || activeProfile.default_product_title || 'Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung' }}
              </p>
              <span class="text-[10px] font-mono text-slate-400">Item ID: <strong class="text-amber-300">{{ activeProfile.default_shopee_product_id || activeProfile.default_product_id || 'Chưa cấu hình' }}</strong></span>
            </div>
          </div>
          <div>
            <span class="text-slate-500 block text-[10px]">Hashtags chung (Mọi kênh):</span>
            <p class="text-cyan-400 font-mono text-[10px] mt-0.5 line-clamp-2">
              {{ activeProfile.default_hashtags }}
            </p>
          </div>
          <div class="flex items-center justify-between pt-2 border-t border-slate-800 text-[11px]">
            <span class="text-slate-400">Hotline tư vấn:</span>
            <span class="font-mono text-amber-300 font-bold">{{ activeProfile.hotline || 'Chưa cập nhật' }}</span>
          </div>
          <div class="pt-2 border-t border-slate-800 text-[11px] space-y-1">
            <div class="flex items-center justify-between">
              <span class="text-slate-400">Link TikTok (Gắn FB/YT):</span>
              <span v-if="activeProfile.tiktok_shop_url" class="text-emerald-400 font-mono text-[10px] truncate max-w-[160px]">{{ activeProfile.tiktok_shop_url }}</span>
              <span v-else class="text-slate-600 text-[10px] italic">Chưa điền</span>
            </div>
            <div class="flex items-center justify-between">
              <span class="text-slate-400">Link Shopee (Gắn FB/YT):</span>
              <span v-if="activeProfile.shopee_shop_url" class="text-orange-400 font-mono text-[10px] truncate max-w-[160px]">{{ activeProfile.shopee_shop_url }}</span>
              <span v-else class="text-slate-600 text-[10px] italic">Chưa điền</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- KHỐI 2: TẤT CẢ CÁC SHOP / HỒ SƠ ĐÃ TẠO -->
    <div class="space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center space-x-2">
            <span>📚</span>
            <span>Danh Sách Các Shop Của Bạn ({{ profilesList.length }})</span>
          </h2>
          <p class="text-xs text-slate-400">
            Chỉ cần bấm 1 click vào nút "Kích Hoạt" để chuyển đổi sang bất kỳ Shop nào bạn muốn làm video!
          </p>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <div
          v-for="p in profilesList"
          :key="p.id"
          class="p-5 rounded-2xl border transition-all space-y-4 flex flex-col justify-between"
          :class="p.is_active ? 'bg-slate-900/90 border-emerald-500/60 shadow-lg shadow-emerald-500/10' : 'bg-slate-950/70 border-slate-800 hover:border-slate-700'"
        >
          <div class="space-y-3">
            <div class="flex items-start justify-between gap-2">
              <div>
                <span class="text-[10px] font-bold px-2 py-0.5 rounded-md" :class="p.is_active ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-slate-800 text-slate-400'">
                  {{ p.niche }}
                </span>
                <h3 class="text-base font-bold text-white mt-1.5 flex items-center space-x-1.5">
                  <span>{{ p.name }}</span>
                  <span v-if="p.is_active" class="text-emerald-400 text-xs font-black">★</span>
                </h3>
                <p v-if="p.slogan" class="text-[11px] text-slate-400 italic line-clamp-1">
                  "{{ p.slogan }}"
                </p>
              </div>

              <div class="flex items-center space-x-1">
                <button
                  type="button"
                  @click="openEditModal(p)"
                  class="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-all cursor-pointer"
                  title="Chỉnh sửa"
                >
                  ✏️
                </button>
                <button
                  v-if="!p.is_active"
                  type="button"
                  @click="deleteProfile(p)"
                  class="p-1.5 text-slate-500 hover:text-rose-400 rounded-lg hover:bg-rose-500/10 transition-all cursor-pointer"
                  title="Xóa shop này"
                >
                  🗑️
                </button>
              </div>
            </div>

            <div class="space-y-1.5 text-xs text-slate-300 pt-2 border-t border-slate-800/80">
              <p class="text-[11px] line-clamp-2">
                <strong class="text-slate-400">Sản phẩm:</strong> {{ p.main_products }}
              </p>
              <div class="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                <span>Giọng đọc:</span>
                <span class="text-slate-200 font-mono">{{ getVoiceLabel(p.default_voice) }}</span>
              </div>
              <div class="flex items-center justify-between text-[11px] text-slate-400">
                <span>Hotline:</span>
                <span class="text-amber-300 font-mono">{{ p.hotline || 'Chưa có' }}</span>
              </div>
            </div>
          </div>

          <div class="pt-3 border-t border-slate-800">
            <button
              v-if="!p.is_active"
              type="button"
              @click="handleActivate(p.id)"
              :disabled="isLoadingProfile"
              class="w-full py-2 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 font-black text-xs rounded-xl shadow-md transition-all flex items-center justify-center space-x-1 cursor-pointer"
            >
              <span>🚀</span>
              <span>KÍCH HOẠT SHOP NÀY</span>
            </button>
            <div
              v-else
              class="w-full py-2 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-bold text-center text-xs rounded-xl"
            >
              ✓ Đang Sử Dụng
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- KHỐI 3: GỢI Ý TEMPLATE MẪU 1-CLICK (QUẦN ÁO, MỸ PHẨM, GIA DỤNG, BỂ BẠT...) -->
    <div class="bg-slate-950/80 border border-slate-800 rounded-3xl p-6 space-y-4">
      <div>
        <h3 class="text-base font-bold text-white flex items-center space-x-2">
          <span>⚡</span>
          <span>Kho Template Ngành Hàng Mẫu (Tạo Nhanh 1-Click)</span>
        </h3>
        <p class="text-xs text-slate-400 mt-0.5">
          Bạn mới cài app? Chọn một ngành hàng có sẵn bên dưới, hệ thống sẽ tự động điền kịch bản, giọng đọc, USP và hashtag chuẩn chỉnh!
        </p>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div
          v-for="(tpl, idx) in templatesList"
          :key="idx"
          class="p-4 bg-slate-900/70 border border-slate-800/80 hover:border-teal-500/50 rounded-2xl transition-all space-y-3 flex flex-col justify-between"
        >
          <div class="space-y-2">
            <span class="text-2xl block">
              {{ tpl.niche.includes('Thời trang') ? '👗' : (tpl.niche.includes('Gia dụng') ? '🍳' : (tpl.niche.includes('Mỹ phẩm') ? '💄' : '🐟')) }}
            </span>
            <h4 class="text-xs font-bold text-white">
              {{ tpl.name }}
            </h4>
            <span class="text-[10px] text-teal-400 font-semibold block">
              {{ tpl.niche }}
            </span>
            <p class="text-[11px] text-slate-400 line-clamp-2">
              {{ tpl.main_products }}
            </p>
          </div>

          <button
            type="button"
            @click="useTemplate(tpl)"
            class="w-full py-2 bg-slate-800 hover:bg-slate-700 text-teal-300 font-bold text-[11px] rounded-xl border border-teal-500/30 transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>📋</span>
            <span>Dùng Mẫu Này</span>
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL THÊM / CHỈNH SỬA PROFILE -->
    <div
      v-if="showModal"
      class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto"
      @click.self="showModal = false"
    >
      <div class="bg-slate-900 border border-slate-800 rounded-3xl w-full max-w-3xl overflow-hidden shadow-2xl my-8">
        <div class="p-6 border-b border-slate-800 flex items-center justify-between">
          <div>
            <h3 class="text-lg font-bold text-white flex items-center space-x-2">
              <span>{{ isEditing ? '✏️' : '➕' }}</span>
              <span>{{ isEditing ? 'Chỉnh Sửa Hồ Sơ Shop' : 'Thêm Shop / Ngành Hàng Mới' }}</span>
            </h3>
            <p class="text-xs text-slate-400 mt-0.5">
              Tùy biến toàn bộ thông số để AI làm video chuẩn chỉnh theo ý bạn.
            </p>
          </div>
          <button
            type="button"
            @click="showModal = false"
            class="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 cursor-pointer"
          >
            ✕
          </button>
        </div>

        <form @submit.prevent="saveProfile" class="p-6 space-y-6 max-h-[75vh] overflow-y-auto">
          <!-- PHẦN 1: THÔNG TIN CƠ BẢN -->
          <div class="space-y-4">
            <h4 class="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>1.</span>
              <span>Thông Tin Thương Hiệu & Ngành Hàng</span>
            </h4>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Tên Shop / Thương Hiệu <span class="text-rose-400">*</span>
                </label>
                <input
                  v-model="form.name"
                  required
                  type="text"
                  placeholder="VD: Thời Trang Bella, Tổng Kho Gia Dụng Minh Anh..."
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-500"
                />
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Ngành Hàng <span class="text-rose-400">*</span>
                </label>
                <input
                  v-model="form.niche"
                  required
                  type="text"
                  placeholder="VD: Thời trang nữ, Đồ gia dụng thông minh, Nông nghiệp..."
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-500"
                />
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Slogan / Khẩu Hiệu
                </label>
                <input
                  v-model="form.slogan"
                  type="text"
                  placeholder="VD: Đẹp từng đường kim mũi chỉ..."
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-500"
                />
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Hotline / Zalo Tư Vấn
                </label>
                <input
                  v-model="form.hotline"
                  type="text"
                  placeholder="VD: 0988.123.456"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-500 font-mono"
                />
              </div>
            </div>
          </div>

          <!-- PHẦN 2: THÔNG TIN SẢN PHẨM & USP CHO AI -->
          <div class="space-y-4 pt-4 border-t border-slate-800">
            <h4 class="text-xs font-bold text-teal-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>2.</span>
              <span>Sản Phẩm Chủ Lực & Lợi Thế Cạnh Tranh (USP)</span>
            </h4>

            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Sản phẩm kinh doanh chủ lực (Để AI hiểu sâu về mặt hàng) <span class="text-rose-400">*</span>
              </label>
              <textarea
                v-model="form.main_products"
                rows="2"
                required
                placeholder="VD: Váy hoa nhí dáng xòe, áo thun cotton 100% co giãn 4 chiều, quần ống suông tôn dáng..."
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-teal-500 leading-relaxed"
              ></textarea>
            </div>

            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Lợi thế cạnh tranh & Cam kết chất lượng (USP) <span class="text-rose-400">*</span>
              </label>
              <textarea
                v-model="form.usp_highlights"
                rows="2"
                required
                placeholder="VD: Chất vải mềm mịn không xù lông, bảo hành đổi trả 7 ngày miễn phí, kiểm tra hàng trước khi thanh toán..."
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-teal-500 leading-relaxed"
              ></textarea>
            </div>

            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Khách hàng mục tiêu
              </label>
              <input
                v-model="form.target_audience"
                type="text"
                placeholder="VD: Chị em công sở 20-35 tuổi, sinh viên, mẹ bỉm sữa..."
                class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-teal-500"
              />
            </div>
          </div>

          <!-- PHẦN 3: PHONG CÁCH AI & GIỌNG ĐỌC -->
          <div class="space-y-4 pt-4 border-t border-slate-800">
            <h4 class="text-xs font-bold text-amber-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>3.</span>
              <span>Phong Cách Kịch Bản AI & Giọng Đọc</span>
            </h4>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Phong cách kịch bản AI
                </label>
                <select
                  v-model="form.tone_of_voice"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                >
                  <option value="TIKTOK_TREND">🔥 Trẻ trung, năng động, bắt trend TikTok</option>
                  <option value="MOC_MAC">🌾 Mộc mạc đời thường, chân chất</option>
                  <option value="CHUYEN_GIA">🎓 Chuyên gia phân tích, uy tín kỹ thuật</option>
                  <option value="CHOT_DON">⚡ Bán hàng khuyến mãi, chốt đơn gấp gáp</option>
                  <option value="TAM_SU">☕ Tâm sự nhẹ nhàng, chia sẻ kinh nghiệm</option>
                  <option value="CUSTOM">✏️ Tùy chỉnh riêng</option>
                </select>
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Giọng thuyết minh AI mặc định
                </label>
                <select
                  v-model="form.default_voice"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                >
                  <option v-for="v in voices" :key="v.id" :value="v.id">
                    {{ v.gender === 'female' ? '👩' : (v.gender === 'male' ? '👨' : '🎙️') }} {{ v.name }} [{{ v.badge || v.region }}]
                  </option>
                </select>
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Tốc độ đọc giọng nói: <strong class="text-amber-400 font-mono">{{ form.voice_speed }}x</strong>
                </label>
                <input
                  v-model.number="form.voice_speed"
                  type="range"
                  min="0.8"
                  max="1.4"
                  step="0.05"
                  class="w-full accent-amber-500 cursor-pointer"
                />
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1">
                  Kiểu chữ Hook CapCut (0-4s đầu)
                </label>
                <select
                  v-model="form.hook_style"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                >
                  <option value="BLACK_YELLOW">Nền đen chữ vàng viền đen (CapCut Hot)</option>
                  <option value="RED_WHITE">Nền đỏ chữ trắng (Cảnh báo khuyến mãi)</option>
                  <option value="NEON_CYAN">Neon Cyan công nghệ hiện đại</option>
                  <option value="EMERALD">Xanh lục bảo uy tín</option>
                </select>
              </div>
            </div>

            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Lời dặn dò riêng cho AI (Custom Prompt - Tùy chọn)
              </label>
              <textarea
                v-model="form.custom_prompt_instructions"
                rows="2"
                placeholder="VD: Luôn xưng hô 'em - các chị đẹp', tuyệt đối cấm dùng từ 'rẻ', nhấn mạnh chất vải sờ mát tay..."
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-white focus:outline-none focus:border-amber-500 leading-relaxed"
              ></textarea>
            </div>

            <div>
              <label class="block text-xs font-semibold text-slate-300 mb-1">
                Lời kêu gọi hành động (CTA) cuối video
              </label>
              <input
                v-model="form.default_cta"
                type="text"
                placeholder="VD: Bấm ngay vào giỏ hàng góc trái bên dưới để săn deal hời hôm nay nhé!"
                class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
              />
            </div>
          </div>

          <!-- PHẦN 3B: CẤU HÌNH SYSTEM PROMPT CHUYÊN SÂU CHO AI -->
          <div class="space-y-4 pt-4 border-t border-slate-800">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h4 class="text-xs font-bold text-cyan-400 uppercase tracking-wider flex items-center space-x-1.5">
                  <span>🧠</span>
                  <span>Cấu Hình System Prompt Cho AI (AI Đọc Hết 100%)</span>
                </h4>
                <p class="text-[11px] text-slate-400 mt-0.5">
                  Chỉ thị cấp cao nhất (System Role) nạp thẳng vào AI (Claude / Gemini 3.8 Flash). AI sẽ đọc hết toàn bộ hướng dẫn, persona và cấm kỵ trước khi viết kịch bản.
                </p>
              </div>
              <div class="flex items-center space-x-2 shrink-0">
                <button
                  type="button"
                  @click="generateAiSystemPrompt"
                  class="px-3 py-1.5 bg-cyan-500/15 hover:bg-cyan-500/25 text-cyan-300 border border-cyan-500/40 rounded-xl text-xs font-bold transition-all flex items-center space-x-1 cursor-pointer"
                  title="Tự động tổng hợp thông tin shop thành System Prompt chuẩn"
                >
                  <span>⚡</span>
                  <span>Tự Động Sinh System Prompt</span>
                </button>
                <button
                  v-if="form.system_prompt"
                  type="button"
                  @click="form.system_prompt = ''"
                  class="px-2.5 py-1.5 bg-slate-800 hover:bg-rose-950/40 text-slate-400 hover:text-rose-300 rounded-xl text-xs transition-all cursor-pointer"
                  title="Xóa trắng để hệ thống tự động sinh ngầm theo hồ sơ shop"
                >
                  ✕ Khôi phục mặc định
                </button>
              </div>
            </div>

            <div>
              <div class="flex items-center justify-between mb-1.5 text-[11px]">
                <span class="text-slate-400">
                  Trạng thái: <strong :class="form.system_prompt ? 'text-cyan-400' : 'text-slate-500'">{{ form.system_prompt ? 'Đang tùy biến riêng' : 'Tự động tối ưu theo hồ sơ shop' }}</strong>
                </span>
                <span class="text-slate-500 font-mono">
                  {{ form.system_prompt ? form.system_prompt.length + ' ký tự (~' + (form.system_prompt.trim().split(/\s+/).length || 0) + ' từ)' : 'Tự động ngầm' }}
                </span>
              </div>
              <textarea
                v-model="form.system_prompt"
                rows="7"
                placeholder="Để trống nếu muốn hệ thống tự động tổng hợp ngầm từ hồ sơ shop. Hoặc nhấn nút '⚡ Tự Động Sinh System Prompt' ở trên để xem và tự do chỉnh sửa toàn bộ Persona, quy tắc, luật cấm kỵ cho AI..."
                class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3.5 text-xs text-cyan-100 font-mono leading-relaxed focus:outline-none focus:border-cyan-500"
              ></textarea>
            </div>
          </div>

          <!-- PHẦN 3.5: KHUNG GIỜ ĐĂNG BÀI -->
          <div class="space-y-3 pt-4 border-t border-slate-800">
            <h4 class="text-xs font-bold text-amber-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>🎯</span>
              <span>Khung Giờ Đăng Bài Của Shop</span>
            </h4>
            <p class="text-[11px] text-slate-400">
              Thêm các khung giờ đăng mỗi ngày (ví dụ 01:00, 02:00, 19:00, 20:00). Khi bấm <strong>"Đăng Theo Khung Giờ"</strong>, hệ thống tự đăng vào khung trống gần nhất: hôm nay khung nào chưa có bài thì đăng vào đó, hết thì sang khung kế tiếp rồi sang ngày mai. Mỗi khung nhận 1 video/ngày. Phút làm tròn theo bước 5.
            </p>
            <div class="flex flex-wrap items-center gap-2">
              <span
                v-for="(slot, idx) in (form.posting_slots || [])"
                :key="slot"
                class="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-amber-500/10 border border-amber-500/40 text-amber-200 font-mono text-xs"
              >
                <span>{{ slot }}</span>
                <button type="button" @click="removePostingSlot(idx)" class="text-amber-400 hover:text-rose-400 cursor-pointer" title="Xóa khung giờ">✕</button>
              </span>
              <span v-if="!(form.posting_slots || []).length" class="text-[11px] text-slate-500">Chưa có khung giờ nào.</span>
            </div>
            <div class="flex items-center gap-2">
              <input
                v-model="newPostingSlot"
                type="time"
                step="300"
                class="bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-white text-xs font-mono focus:outline-none focus:border-amber-500"
              />
              <button
                type="button"
                @click="addPostingSlot"
                class="px-3 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/50 text-amber-200 text-xs font-bold cursor-pointer"
              >
                + Thêm khung giờ
              </button>
            </div>
          </div>

          <!-- PHẦN 3.7: KIỂU ẢNH BÌA (xem trước trực tiếp) -->
          <div class="space-y-3 pt-4 border-t border-slate-800">
            <h4 class="text-xs font-bold text-pink-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>🖼️</span>
              <span>Kiểu Ảnh Bìa Video (đồng bộ trang cá nhân TikTok)</span>
            </h4>
            <p class="text-[11px] text-slate-400">
              Ảnh bìa lấy <strong>khung hình thật đẹp nhất</strong> của video rồi dựng theo kiểu bên dưới. Chỉnh bên trái, xem ngay bên phải. Mọi video của shop dùng chung một kiểu để lưới video đồng bộ.
            </p>

            <div class="grid grid-cols-1 md:grid-cols-[1fr_270px] gap-4">
              <div class="space-y-3 text-xs">
                <!-- Mẫu có sẵn -->
                <div>
                  <label class="block text-[11px] font-semibold text-slate-300 mb-1">Mẫu có sẵn</label>
                  <div class="flex flex-wrap gap-1.5">
                    <button
                      v-for="pr in coverMeta.presets"
                      :key="pr.id"
                      type="button"
                      @click="applyCoverPreset(pr.id)"
                      class="px-2.5 py-1 rounded-lg border text-[11px] cursor-pointer transition-all"
                      :class="cv('preset') === pr.id ? 'bg-pink-500/20 border-pink-400 text-pink-200 font-bold' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-white'"
                    >{{ pr.label }}</button>
                  </div>
                </div>

                <!-- Màu -->
                <div class="grid grid-cols-3 gap-2">
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Màu viền / dải</span>
                    <input type="color" :value="cv('brand_color')" @input="setCv('brand_color', ($event.target as HTMLInputElement).value)" class="w-full h-8 bg-slate-950 border border-slate-800 rounded cursor-pointer" />
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Màu chữ hook</span>
                    <input type="color" :value="cv('hook_color')" @input="setCv('hook_color', ($event.target as HTMLInputElement).value)" class="w-full h-8 bg-slate-950 border border-slate-800 rounded cursor-pointer" />
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Màu chữ ở dải</span>
                    <input type="color" :value="cv('band_text_color')" @input="setCv('band_text_color', ($event.target as HTMLInputElement).value)" class="w-full h-8 bg-slate-950 border border-slate-800 rounded cursor-pointer" />
                  </label>
                </div>

                <!-- Font -->
                <div class="grid grid-cols-2 gap-2">
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Font chữ hook</span>
                    <select :value="cv('hook_font')" @change="setCv('hook_font', ($event.target as HTMLSelectElement).value)" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-slate-200 text-[11px]">
                      <option value="">Mặc định</option>
                      <option v-for="f in coverMeta.fonts" :key="f.id" :value="f.id">{{ f.label }}</option>
                    </select>
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Font chữ ở dải</span>
                    <select :value="cv('band_font')" @change="setCv('band_font', ($event.target as HTMLSelectElement).value)" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-slate-200 text-[11px]">
                      <option value="">Giống font hook</option>
                      <option v-for="f in coverMeta.fonts" :key="f.id" :value="f.id">{{ f.label }}</option>
                    </select>
                  </label>
                </div>
                <div class="flex items-center gap-2">
                  <label class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-[11px] cursor-pointer">
                    ➕ Tải font riêng (.ttf / .otf)
                    <input type="file" accept=".ttf,.otf" class="hidden" @change="uploadCoverFont" />
                  </label>
                  <span class="text-[10px] text-slate-500">Chỉ nhận font hiển thị được tiếng Việt có dấu.</span>
                </div>
                <p v-if="coverFontMsg" class="text-[11px]" :class="coverFontOk ? 'text-emerald-300' : 'text-rose-300'">{{ coverFontMsg }}</p>

                <!-- Cỡ chữ / viền / độ tối -->
                <div class="grid grid-cols-2 gap-x-3 gap-y-2">
                  <label class="block">
                    <span class="flex justify-between text-[10px] text-slate-400"><span>Cỡ chữ hook</span><span class="font-mono text-slate-300">{{ cv('hook_size_px') }}px</span></span>
                    <input type="range" min="40" max="240" step="2" :value="cv('hook_size_px')" @input="setCv('hook_size_px', Number(($event.target as HTMLInputElement).value))" class="w-full accent-pink-500" />
                  </label>
                  <label class="block">
                    <span class="flex justify-between text-[10px] text-slate-400"><span>Độ dày viền chữ hook</span><span class="font-mono text-slate-300">{{ cv('hook_stroke_px') }}px</span></span>
                    <input type="range" min="0" max="24" step="1" :value="cv('hook_stroke_px')" @input="setCv('hook_stroke_px', Number(($event.target as HTMLInputElement).value))" class="w-full accent-pink-500" />
                  </label>
                  <label class="block">
                    <span class="flex justify-between text-[10px] text-slate-400"><span>Cỡ chữ tên shop</span><span class="font-mono text-slate-300">{{ cv('band_title_size') }}px</span></span>
                    <input type="range" min="28" max="140" step="2" :value="cv('band_title_size')" @input="setCv('band_title_size', Number(($event.target as HTMLInputElement).value))" class="w-full accent-pink-500" />
                  </label>
                  <label class="block">
                    <span class="flex justify-between text-[10px] text-slate-400"><span>Cỡ chữ câu kêu gọi</span><span class="font-mono text-slate-300">{{ cv('band_sub_size') }}px</span></span>
                    <input type="range" min="20" max="110" step="2" :value="cv('band_sub_size')" @input="setCv('band_sub_size', Number(($event.target as HTMLInputElement).value))" class="w-full accent-pink-500" />
                  </label>
                  <label class="block">
                    <span class="flex justify-between text-[10px] text-slate-400"><span>Độ tối nền sau chữ hook</span><span class="font-mono text-slate-300">{{ cv('shade') }}%</span></span>
                    <input type="range" min="0" max="100" step="5" :value="cv('shade')" @input="setCv('shade', Number(($event.target as HTMLInputElement).value))" class="w-full accent-pink-500" />
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Số dòng hook tối đa</span>
                    <select :value="cv('hook_line_max')" @change="setCv('hook_line_max', Number(($event.target as HTMLSelectElement).value))" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-slate-200 text-[11px]">
                      <option v-for="n in [1,2,3,4,5]" :key="n" :value="n">{{ n }} dòng</option>
                    </select>
                  </label>
                </div>

                <!-- Vị trí -->
                <div class="grid grid-cols-2 gap-2">
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Vị trí hook</span>
                    <select :value="cv('hook_position')" @change="setCv('hook_position', ($event.target as HTMLSelectElement).value)" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-slate-200 text-[11px]">
                      <option value="upper">Phía trên</option>
                      <option value="center">Giữa</option>
                      <option value="lower">Phía dưới</option>
                    </select>
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Vị trí dải tên shop</span>
                    <select :value="cv('band_position')" @change="setCv('band_position', ($event.target as HTMLSelectElement).value)" class="w-full bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-slate-200 text-[11px]">
                      <option value="bottom">Phía dưới (che phụ đề)</option>
                      <option value="top">Phía trên</option>
                    </select>
                  </label>
                </div>

                <!-- Bật / tắt -->
                <div class="flex flex-wrap gap-x-4 gap-y-1.5">
                  <label class="flex items-center space-x-1.5 text-slate-300 cursor-pointer"><input type="checkbox" :checked="cv('show_border')" @change="setCv('show_border', ($event.target as HTMLInputElement).checked)" /><span>Viền khung</span></label>
                  <label class="flex items-center space-x-1.5 text-slate-300 cursor-pointer"><input type="checkbox" :checked="cv('show_band')" @change="setCv('show_band', ($event.target as HTMLInputElement).checked)" /><span>Dải tên shop</span></label>
                  <label class="flex items-center space-x-1.5 text-slate-300 cursor-pointer"><input type="checkbox" :checked="cv('show_shop_name')" @change="setCv('show_shop_name', ($event.target as HTMLInputElement).checked)" /><span>Hiện tên shop</span></label>
                  <label class="flex items-center space-x-1.5 text-slate-300 cursor-pointer"><input type="checkbox" :checked="cv('hook_uppercase')" @change="setCv('hook_uppercase', ($event.target as HTMLInputElement).checked)" /><span>Hook VIẾT HOA</span></label>
                </div>

                <!-- Chữ -->
                <div class="grid grid-cols-2 gap-2">
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Chữ ở dòng trên của dải (trống = tên shop)</span>
                    <input type="text" :value="cv('shop_name_text')" @input="setCv('shop_name_text', ($event.target as HTMLInputElement).value)" :placeholder="form.name || 'Tên shop'" class="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 text-[11px]" />
                  </label>
                  <label class="block">
                    <span class="block text-[10px] text-slate-400 mb-1">Câu kêu gọi dòng dưới</span>
                    <input type="text" :value="cv('cta_text')" @input="setCv('cta_text', ($event.target as HTMLInputElement).value)" class="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 text-[11px]" />
                  </label>
                </div>
                <label class="block">
                  <span class="block text-[10px] text-slate-400 mb-1">Câu hook mẫu để xem thử (không lưu)</span>
                  <input type="text" v-model="coverSampleHook" @input="scheduleCoverPreview" class="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 text-[11px]" />
                </label>
              </div>

              <!-- Xem trước -->
              <div class="space-y-1.5">
                <div class="relative w-[270px] h-[480px] bg-slate-950 border border-slate-800 rounded-xl overflow-hidden mx-auto">
                  <img v-if="coverPreviewImg" :src="coverPreviewImg" alt="Xem trước ảnh bìa" class="w-full h-full object-cover" />
                  <div v-if="coverPreviewLoading" class="absolute inset-0 bg-slate-950/50 flex items-center justify-center text-slate-300 text-xs">⏳ Đang dựng...</div>
                </div>
                <p class="text-[10px] text-slate-500 text-center">Xem trước dựng từ khung hình thật gần nhất của shop (chưa có video thì dùng nền mẫu).</p>
              </div>
            </div>
          </div>

          <!-- PHẦN 4: GIỎ HÀNG E2E & HASHTAGS -->
          <div class="space-y-4 pt-4 border-t border-slate-800">
            <h4 class="text-xs font-bold text-pink-400 uppercase tracking-wider flex items-center space-x-1.5">
              <span>4.</span>
              <span>Cấu Hình Giỏ Hàng E2E (TikTok Shop & Shopee Video) & Bộ Hashtags</span>
            </h4>
            <p class="text-[11px] text-slate-400">
              Cấu hình sẵn ID Sản Phẩm & Tên hiển thị giỏ hàng một lần tại đây — khi mở BrowserSkill đăng video E2E, hệ thống sẽ tự động lấy đúng ID & điền tên hiển thị này cho mọi video của dự án!
            </p>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <!-- CỘT TIKTOK SHOP E2E -->
              <div class="p-3.5 bg-slate-950 border border-emerald-500/30 rounded-2xl space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-xs font-black text-emerald-400">🎵 Giỏ Hàng TikTok Shop (BrowserSkill E2E)</span>
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-300 mb-1">
                    ID Sản Phẩm TikTok Shop (Product ID E2E):
                  </label>
                  <input
                    v-model="form.default_product_id"
                    type="text"
                    placeholder="VD: 172938475619283..."
                    class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-400 font-mono"
                  />
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-300 mb-1">
                    Tên SP hiển thị trên giỏ hàng TikTok:
                  </label>
                  <input
                    v-model="form.default_product_title"
                    type="text"
                    placeholder="VD: Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung"
                    class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-emerald-400"
                  />
                </div>
              </div>

              <!-- CỘT SHOPEE VIDEO E2E -->
              <div class="p-3.5 bg-slate-950 border border-amber-500/30 rounded-2xl space-y-3">
                <div class="flex items-center justify-between">
                  <span class="text-xs font-black text-amber-400">🧡 Giỏ Hàng Shopee Video (BrowserSkill E2E)</span>
                  <button
                    type="button"
                    @click="form.default_shopee_product_id = form.default_product_id; form.default_shopee_product_title = form.default_product_title"
                    class="text-[10px] px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30 font-bold cursor-pointer"
                  >
                    🔄 Giống TikTok
                  </button>
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-300 mb-1">
                    ID Sản Phẩm Shopee (Item ID E2E):
                  </label>
                  <input
                    v-model="form.default_shopee_product_id"
                    type="text"
                    placeholder="VD: 24819203948..."
                    class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-400 font-mono"
                  />
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-300 mb-1">
                    Tên SP hiển thị trên Shopee Video:
                  </label>
                  <input
                    v-model="form.default_shopee_product_title"
                    type="text"
                    placeholder="VD: Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung"
                    class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-amber-400"
                  />
                </div>
              </div>
            </div>

            <!-- CẤU HÌNH HASHTAGS: CHUNG & RIÊNG TỪNG NỀN TẢNG -->
            <div class="p-3.5 bg-slate-950/80 border border-slate-800 rounded-xl space-y-3">
              <div class="flex items-center justify-between pb-1.5 border-b border-slate-800">
                <span class="text-xs font-bold text-slate-200 flex items-center space-x-1.5">
                  <span>#️⃣</span>
                  <span>Cấu Hình Hashtags: Hashtags Chung & Hashtags Riêng Từng Kênh</span>
                </span>
                <span class="text-[10px] text-emerald-400 font-medium">✨ Tự động tách chuẩn thuật toán</span>
              </div>

              <!-- 1. HASHTAGS CHUNG -->
              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1 flex items-center justify-between">
                  <span>🌐 1. Hashtags Chung (Thương hiệu & Ngành hàng)</span>
                  <span class="text-[10px] text-cyan-400">Tự động gắn vào cả 4 kênh</span>
                </label>
                <input
                  v-model="form.default_hashtags"
                  type="text"
                  placeholder="VD: #thuonghieu #sanpham #xuhuong"
                  class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                />
                <p class="text-[10px] text-slate-400 mt-1">
                  💡 Bộ hashtag chung này sẽ xuất hiện trên cả 4 nền tảng (TikTok Shop, Shopee Video, Facebook Reels, YouTube Shorts).
                </p>
              </div>

              <!-- 2. HASHTAGS RIÊNG CHO TỪNG NỀN TẢNG -->
              <div class="space-y-2 pt-2 border-t border-slate-800/80">
                <span class="block text-xs font-semibold text-slate-300">
                  🎯 2. Hashtags Riêng Từng Nền Tảng (Độc quyền từng kênh, tuyệt đối không bị lẫn nhau)
                </span>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <!-- TikTok Shop -->
                  <div>
                    <label class="block text-[11px] font-semibold text-pink-400 mb-1 flex items-center space-x-1">
                      <span>🎵</span>
                      <span>TikTok Shop</span>
                    </label>
                    <input
                      v-model="form.hashtags_tiktok"
                      type="text"
                      placeholder="VD: #tiktokshop #xuhuong"
                      class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs text-white focus:outline-none focus:border-pink-500 font-mono"
                    />
                  </div>
                  <!-- Shopee Video -->
                  <div>
                    <label class="block text-[11px] font-semibold text-amber-400 mb-1 flex items-center space-x-1">
                      <span>🟠</span>
                      <span>Shopee Video</span>
                    </label>
                    <input
                      v-model="form.hashtags_shopee"
                      type="text"
                      placeholder="VD: #shopeevideo #shopeecheck"
                      class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-500 font-mono"
                    />
                  </div>
                  <!-- Facebook Reels -->
                  <div>
                    <label class="block text-[11px] font-semibold text-blue-400 mb-1 flex items-center space-x-1">
                      <span>💙</span>
                      <span>Facebook Reels</span>
                    </label>
                    <input
                      v-model="form.hashtags_facebook"
                      type="text"
                      placeholder="VD: #facebookreels #reelsvn"
                      class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs text-white focus:outline-none focus:border-blue-500 font-mono"
                    />
                  </div>
                  <!-- YouTube Shorts -->
                  <div>
                    <label class="block text-[11px] font-semibold text-red-400 mb-1 flex items-center space-x-1">
                      <span>🔴</span>
                      <span>YouTube Shorts</span>
                    </label>
                    <input
                      v-model="form.hashtags_youtube"
                      type="text"
                      placeholder="VD: #shorts #youtubeshorts"
                      class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-xs text-white focus:outline-none focus:border-red-500 font-mono"
                    />
                  </div>
                </div>
              </div>
            </div>

            <!-- 2 LINK SÀN TMĐT GẮN TỰ ĐỘNG VÀO CAPTION YOUTUBE & FACEBOOK -->
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2 border-t border-slate-800/80">
              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1 flex items-center justify-between">
                  <span class="flex items-center space-x-1">
                    <span>🎵</span>
                    <span>Link TikTok Shop (Gắn vào Caption FB & YouTube)</span>
                  </span>
                </label>
                <input
                  v-model="form.tiktok_shop_url"
                  type="text"
                  placeholder="VD: https://vt.tiktok.com/... hoặc https://www.tiktok.com/@shop"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-pink-500 font-mono"
                />
                <p class="text-[10px] text-slate-400 mt-1">
                  💡 Tự động đính kèm link TikTok Shop này vào cuối Caption Facebook Reels & YouTube Shorts.
                </p>
              </div>

              <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1 flex items-center justify-between">
                  <span class="flex items-center space-x-1">
                    <span>🛒</span>
                    <span>Link Shopee Shop (Gắn vào Caption FB & YouTube)</span>
                  </span>
                </label>
                <input
                  v-model="form.shopee_shop_url"
                  type="text"
                  placeholder="VD: https://shopee.vn/bebattrongtrung"
                  class="w-full bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2 text-xs text-white focus:outline-none focus:border-orange-500 font-mono"
                />
                <p class="text-[10px] text-slate-400 mt-1">
                  💡 Tự động đính kèm link Shopee này vào cuối Caption Facebook Reels & YouTube Shorts.
                </p>
              </div>
            </div>
          </div>

          <!-- BUTTON ACTIONS -->
          <div class="pt-4 border-t border-slate-800 flex items-center justify-end space-x-3">
            <button
              type="button"
              @click="showModal = false"
              class="px-5 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-bold cursor-pointer"
            >
              Hủy
            </button>
            <button
              type="submit"
              :disabled="isSubmitting"
              class="px-6 py-2.5 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 rounded-xl text-xs font-black shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
            >
              <span v-if="isSubmitting">⏳</span>
              <span v-else>💾</span>
              <span>LƯU HỒ SƠ SHOP</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- MODAL XEM SYSTEM PROMPT HIỆN HÀNH CỦA SHOP -->
    <div
      v-if="showSysPromptModal"
      class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto"
      @click.self="showSysPromptModal = false"
    >
      <div class="bg-slate-900 border border-slate-800 rounded-3xl w-full max-w-2xl overflow-hidden shadow-2xl my-8">
        <div class="p-5 border-b border-slate-800 flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-xl">🧠</span>
            <div>
              <h3 class="text-sm font-bold text-white">
                System Prompt AI Đang Sử Dụng — {{ viewingProfile?.name || 'Shop' }}
              </h3>
              <p class="text-[11px] text-slate-400 mt-0.5">
                Toàn bộ chỉ thị hệ thống mà AI (Gemini / Claude) bắt buộc đọc hết 100% trước khi viết kịch bản.
              </p>
            </div>
          </div>
          <button
            type="button"
            @click="showSysPromptModal = false"
            class="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 cursor-pointer text-xs"
          >
            ✕
          </button>
        </div>
        <div class="p-5 space-y-3">
          <div class="flex items-center justify-between text-xs">
            <span class="text-slate-400">
              Cơ chế: <strong class="text-cyan-400">{{ viewingProfile?.system_prompt ? 'Tùy biến thủ công' : 'Tự động tổng hợp thông minh theo Shop' }}</strong>
            </span>
            <button
              type="button"
              @click="copySystemPromptToClipboard"
              class="px-2.5 py-1 bg-slate-800 hover:bg-cyan-600 text-slate-300 hover:text-white rounded-lg text-xs font-semibold transition-all flex items-center space-x-1 cursor-pointer"
            >
              <span>📋</span>
              <span>Sao Chép System Prompt</span>
            </button>
          </div>
          <div class="p-4 bg-slate-950 border border-slate-800/80 rounded-2xl max-h-[50vh] overflow-y-auto text-xs font-mono text-cyan-200 whitespace-pre-wrap leading-relaxed select-all">
{{ viewingProfile?.effective_system_prompt || viewingProfile?.system_prompt || 'Chưa có cấu hình prompt.' }}
          </div>
        </div>
        <div class="p-4 bg-slate-950/60 border-t border-slate-800 flex justify-end">
          <button
            type="button"
            @click="showSysPromptModal = false"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl text-xs font-bold cursor-pointer"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useBrandProfile, type BrandProfile } from '~/composables/useBrandProfile'
import { useVoices } from '~/composables/useVoices'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8008'

const {
  activeProfile,
  profilesList,
  templatesList,
  isLoadingProfile,
  fetchActiveProfile,
  fetchProfiles,
  fetchTemplates,
  activateProfile
} = useBrandProfile()

const { voices, fetchVoices, getVoiceLabel } = useVoices()

const showModal = ref(false)
const isEditing = ref(false)
const isSubmitting = ref(false)
const showSysPromptModal = ref(false)
const viewingProfile = ref<BrandProfile | null>(null)

const form = ref<any>({
  id: '',
  name: '',
  niche: '',
  slogan: '',
  hotline: '',
  address: '',
  website_or_shop_url: '',
  tiktok_shop_url: '',
  shopee_shop_url: '',
  main_products: '',
  usp_highlights: '',
  target_audience: '',
  tone_of_voice: 'TIKTOK_TREND',
  custom_prompt_instructions: '',
  system_prompt: '',
  default_cta: 'Bấm ngay vào giỏ hàng góc dưới video để săn ưu đãi nhé!',
  hook_style: 'BLACK_YELLOW',
  default_voice: 'vi-VN-NamMinhNeural',
  voice_speed: 1.05,
  voice_pitch: '+0Hz',
  default_hashtags: '#xuhuong #shop #sanphamchinhhang',
  hashtags_tiktok: '#tiktokshop #xuhuong',
  hashtags_shopee: '#shopeevideo #shopeecheck',
  hashtags_facebook: '#facebookreels #reelsvn',
  hashtags_youtube: '#shorts #youtubeshorts',
  posting_slots: [] as string[],
  cover_style: {} as Record<string, any>,
  default_product_id: '',
  default_product_title: '',
  default_shopee_product_id: '',
  default_shopee_product_title: '',
  default_product_url: ''
})

const generateAiSystemPrompt = () => {
  const name = form.value.name || 'Shop'
  const niche = form.value.niche || 'Bán hàng đa kênh'
  const slogan = form.value.slogan || 'Uy tín tạo nên thương hiệu'
  const prods = form.value.main_products || 'Sản phẩm chất lượng cao'
  const usp = form.value.usp_highlights || 'Cam kết chính hãng, bảo hành uy tín'
  const audience = form.value.target_audience || 'Khách hàng thông thái'
  const custom = form.value.custom_prompt_instructions ? `\n- Lời dặn dò bắt buộc từ chủ shop: ${form.value.custom_prompt_instructions}` : ''
  const cta = form.value.default_cta || 'Nhấp ngay giỏ hàng góc trái video săn ưu đãi nhé!'

  form.value.system_prompt = `Bạn là Giám đốc Sáng tạo & Chuyên gia sản xuất video ngắn TikTok Shop / Shopee Video / Reels triệu view cho thương hiệu: "${name}".

THÔNG TIN THƯƠNG HIỆU & HỒ SƠ SHOP:
- Tên shop: ${name}
- Ngành hàng: ${niche}
- Slogan: ${slogan}
- Sản phẩm chủ lực: ${prods}
- Điểm mạnh khác biệt (USP) & Cam kết: ${usp}
- Khách hàng mục tiêu: ${audience}
- Lời kêu gọi hành động (CTA) kết video: ${cta}${custom}

QUY TẮC BẮT BUỘC KHI SÁNG TÁC KỊCH BẢN (AI PHẢI TUÂN THỦ 100%):
1. LUÔN BÁM SÁT HỒ SƠ: Tuyệt đối không bịa đặt các tính năng hoặc cam kết vượt ngoài USP và sản phẩm của shop.
2. NGUYÊN TẮC 3 GIÂY ĐẦU: Cấm mở đầu bằng câu sáo rỗng ("Có phải bạn đang...", "Bạn có biết...", "Hôm nay mình sẽ..."). Luôn mở đầu bằng câu chuyện đời thường, cảm xúc thật hoặc đánh trúng nhu cầu khách hàng.
3. KHÔNG NHẮC LIÊN HỆ NGOÀI: Tuyệt đối không nhắc số điện thoại, Zalo hay link ngoài trong lời đọc thoại để tránh bị quét vi phạm chính sách TikTok Shop.
4. NGÔN TỪ TỰ NHIÊN: Văn phong nói trôi chảy, nhịp nhàng, chia câu rõ ràng, không dùng các ký tự lạ hoặc ngoặc vuông chú thích cảnh quay.`.trim()
}

const openViewSystemPromptModal = (p: BrandProfile) => {
  viewingProfile.value = p
  showSysPromptModal.value = true
}

const copySystemPromptToClipboard = () => {
  const text = viewingProfile.value?.effective_system_prompt || viewingProfile.value?.system_prompt || ''
  if (!text) return
  navigator.clipboard.writeText(text)
  alert('✅ Đã sao chép toàn bộ System Prompt vào bộ nhớ tạm!')
}

const openCreateModal = () => {
  isEditing.value = false
  form.value = {
    id: '',
    name: '',
    niche: '',
    slogan: '',
    hotline: '',
    address: '',
    website_or_shop_url: '',
    tiktok_shop_url: '',
    shopee_shop_url: '',
    main_products: '',
    usp_highlights: '',
    target_audience: '',
    tone_of_voice: 'TIKTOK_TREND',
    custom_prompt_instructions: '',
    system_prompt: '',
    default_cta: 'Bấm ngay vào giỏ hàng góc dưới video để săn ưu đãi nhé!',
    hook_style: 'BLACK_YELLOW',
    default_voice: 'vi-VN-NamMinhNeural',
    voice_speed: 1.05,
    voice_pitch: '+0Hz',
    default_hashtags: '#xuhuong #shop #sanphamchinhhang',
    hashtags_tiktok: '#tiktokshop #xuhuong',
    hashtags_shopee: '#shopeevideo #shopeecheck',
    hashtags_facebook: '#facebookreels #reelsvn',
    hashtags_youtube: '#shorts #youtubeshorts',
    posting_slots: [] as string[],
    cover_style: {} as Record<string, any>,
    default_product_id: '',
    default_product_title: '',
    default_product_url: ''
  }
  showModal.value = true
}

const openEditModal = (p: BrandProfile) => {
  isEditing.value = true
  form.value = { ...p, posting_slots: [...((p as any).posting_slots || [])], cover_style: { ...(((p as any).cover_style) || {}) } }
  showModal.value = true
}

const useTemplate = (tpl: any) => {
  isEditing.value = false
  form.value = {
    ...tpl,
    id: ''
  }
  showModal.value = true
}

const coverMeta = ref<{ presets: any[]; fonts: any[]; defaults: Record<string, any>; style: Record<string, any> }>({ presets: [], fonts: [], defaults: {}, style: {} })
const coverPreviewImg = ref('')
const coverPreviewLoading = ref(false)
const coverSampleHook = ref('BẠT PVC 5 ZEM TRÁNG NHỰA')
const coverFontMsg = ref('')
const coverFontOk = ref(true)
let coverPreviewTimer: any = null

const coverParams = () => (form.value.id ? { profile_id: form.value.id } : {})

const loadCoverMeta = async () => {
  try {
    coverMeta.value = await $fetch<any>(`${apiBase}/api/v1/videos/cover-style/`, { params: coverParams() })
  } catch {
    /* bỏ qua: backend cũ chưa có API */
  }
}

// giá trị đang hiệu lực = kiểu đã chỉnh của shop, nếu chưa chỉnh thì lấy mặc định
const cv = (key: string) => {
  const saved = (form.value as any).cover_style || {}
  return saved[key] !== undefined ? saved[key] : (coverMeta.value.defaults?.[key])
}

const setCv = (key: string, value: any) => {
  const cur = { ...(((form.value as any).cover_style) || {}) }
  cur[key] = value
  ;(form.value as any).cover_style = cur
  scheduleCoverPreview()
}

const applyCoverPreset = (id: string) => {
  const pr = coverMeta.value.presets.find((x: any) => x.id === id)
  if (!pr) return
  const { label, ...vals } = pr
  const keep: Record<string, any> = {}
  for (const k of ['hook_font', 'band_font', 'hook_size_px', 'hook_stroke_px', 'band_title_size', 'band_sub_size', 'hook_line_max', 'shop_name_text', 'cta_text', 'show_shop_name', 'hook_uppercase']) {
    const v = ((form.value as any).cover_style || {})[k]
    if (v !== undefined) keep[k] = v
  }
  ;(form.value as any).cover_style = { ...vals, ...keep, preset: id }
  scheduleCoverPreview()
}

const refreshCoverPreview = async () => {
  coverPreviewLoading.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/cover-preview/`, {
      method: 'POST',
      params: coverParams(),
      body: { style: (form.value as any).cover_style || {}, hook_text: coverSampleHook.value }
    })
    coverPreviewImg.value = res?.image || ''
  } catch {
    /* giữ ảnh cũ */
  } finally {
    coverPreviewLoading.value = false
  }
}

const scheduleCoverPreview = () => {
  clearTimeout(coverPreviewTimer)
  coverPreviewTimer = setTimeout(refreshCoverPreview, 350)
}

const uploadCoverFont = async (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const fd = new FormData()
  fd.append('font', file)
  coverFontMsg.value = ''
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/cover-font/`, { method: 'POST', body: fd })
    coverMeta.value.fonts = res?.fonts || coverMeta.value.fonts
    coverFontOk.value = true
    coverFontMsg.value = res?.message || 'Đã thêm font.'
  } catch (err: any) {
    coverFontOk.value = false
    coverFontMsg.value = err?.data?.error || 'Không thêm được font.'
  } finally {
    input.value = ''
  }
}

watch(showModal, async (open) => {
  if (open) {
    await loadCoverMeta()
    refreshCoverPreview()
  }
})

const newPostingSlot = ref('19:00')

const addPostingSlot = () => {
  const m = /^(\d{1,2}):(\d{2})$/.exec(newPostingSlot.value || '')
  if (!m) return
  const total = Math.min(Number(m[1]) * 60 + Math.round(Number(m[2]) / 5) * 5, 23 * 60 + 55)
  const hhmm = `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`
  const list: string[] = [...((form.value as any).posting_slots || [])]
  if (!list.includes(hhmm)) list.push(hhmm)
  list.sort();
  (form.value as any).posting_slots = list
}

const removePostingSlot = (idx: number) => {
  const list: string[] = [...((form.value as any).posting_slots || [])]
  list.splice(idx, 1);
  (form.value as any).posting_slots = list
}

const saveProfile = async () => {
  isSubmitting.value = true
  try {
    if (isEditing.value && form.value.id) {
      await $fetch(`${apiBase}/api/v1/profiles/${form.value.id}/`, {
        method: 'PUT',
        body: form.value
      })
      alert(`✅ Đã cập nhật thành công hồ sơ '${form.value.name}'!`)
    } else {
      const res = await $fetch<any>(`${apiBase}/api/v1/profiles/`, {
        method: 'POST',
        body: form.value
      })
      alert(`🎉 Đã tạo thành công Shop mới '${form.value.name}'!`)
      if (res?.id && profilesList.value.length === 0) {
        await activateProfile(res.id)
      }
    }
    showModal.value = false
    await fetchActiveProfile()
    await fetchProfiles()
  } catch (err: any) {
    alert('Lỗi lưu hồ sơ: ' + (err.data?.error || err.message))
  } finally {
    isSubmitting.value = false
  }
}

const handleActivate = async (id: string) => {
  try {
    await activateProfile(id)
    alert('🚀 Đã kích hoạt Shop thành công! Toàn bộ kịch bản AI, giọng đọc và giỏ hàng giờ sẽ chạy theo Shop này.')
  } catch (err: any) {
    alert('Lỗi kích hoạt: ' + err.message)
  }
}

const deleteProfile = async (p: BrandProfile) => {
  if (confirm(`Bạn có chắc muốn xóa Shop '${p.name}' (${p.niche}) không?`)) {
    try {
      await $fetch(`${apiBase}/api/v1/profiles/${p.id}/`, {
        method: 'DELETE'
      })
      await fetchProfiles()
      await fetchActiveProfile()
    } catch (err: any) {
      alert('Lỗi xóa shop: ' + err.message)
    }
  }
}

const refreshData = async () => {
  await fetchActiveProfile()
  await fetchProfiles()
  await fetchTemplates()
}

onMounted(async () => {
  fetchVoices()
  await refreshData()
})
</script>
