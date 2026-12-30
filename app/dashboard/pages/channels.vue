<template>
  <div class="space-y-6">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-white flex items-center space-x-2">
          <span>📡</span>
          <span>Trung Tâm Đăng Video Đa Kênh & Giỏ Hàng</span>
        </h1>
        <p class="text-xs text-slate-400 mt-1">
          Tự động phân phối video thành phẩm lên <strong>TikTok Shop, Shopee Video, Facebook Reels và YouTube Shorts</strong> kèm giỏ hàng sản phẩm theo từng Shop ({{ activeProfile?.name || 'Shop Hiện Tại' }}).
        </p>
      </div>

      <div class="flex items-center space-x-2">
        <button
          type="button"
          @click="syncShopProductsToBothChannels"
          :disabled="isSyncingProductsToChannels"
          class="px-3.5 py-2 bg-slate-900 hover:bg-slate-800 border border-amber-500/40 text-amber-300 text-xs font-bold rounded-xl shadow-md transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
          title="Đồng bộ sản phẩm mặc định của Shop vào cả TikTok Shop và Shopee Video"
        >
          <span v-if="isSyncingProductsToChannels" class="animate-spin">⏳</span>
          <span v-else>🔄</span>
          <span>Đồng Bộ SP TikTok & Shopee</span>
        </button>
        <button
          type="button"
          @click="openQuickPublishModal"
          class="px-4 py-2 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 text-xs font-black rounded-xl shadow-lg shadow-emerald-500/20 transition-all flex items-center space-x-1.5 cursor-pointer"
        >
          <span>🚀</span>
          <span>Đăng Video Nhanh Lên Đa Kênh</span>
        </button>
        <button
          type="button"
          @click="refreshData"
          class="p-2 bg-slate-900 hover:bg-slate-800 text-slate-300 rounded-xl border border-slate-700 transition-all cursor-pointer"
          title="Làm mới"
        >
          <span>🔄</span>
        </button>
      </div>
    </div>

    <!-- 4 CARDS NỀN TẢNG MẠNG XÃ HỘI & SHOP -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
      <!-- 1. TIKTOK VIDEO (đăng video qua Content Posting API) -->
      <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-pink-500/50 transition-all space-y-3 relative overflow-hidden group">
        <div class="absolute top-0 right-0 w-24 h-24 bg-pink-500/10 rounded-full blur-2xl group-hover:bg-pink-500/20 transition-all"></div>
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-2xl">🎵</span>
            <div>
              <h3 class="text-xs font-black text-white uppercase tracking-wider">TikTok Video</h3>
              <p class="text-[10px] text-pink-400 font-mono">Content Posting API</p>
            </div>
          </div>
          <span
            class="px-2 py-0.5 rounded-full text-[9px] font-bold border"
            :class="getAccountInfo('TIKTOK')?.has_token ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-slate-800 text-slate-400 border-slate-700'"
          >
            {{ getAccountInfo('TIKTOK')?.has_token ? '🟢 Live API' : '🟡 Sandbox' }}
          </span>
        </div>

        <div class="space-y-1.5 text-[11px] pt-1 border-t border-slate-800">
          <div class="flex items-center justify-between text-slate-400">
            <span>Kênh:</span>
            <span class="text-white font-semibold truncate max-w-[130px]">{{ getAccountInfo('TIKTOK')?.account_id || (activeProfile?.name ? '@' + activeProfile.name.toLowerCase().replace(/\s+/g, '') : '@kenh_shop') }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Giỏ hàng:</span>
            <span class="text-amber-300 font-bold flex items-center space-x-1">
              <span>🛒</span>
              <span>Product Anchor</span>
            </span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Mã SP mặc định:</span>
            <span class="font-mono text-teal-300 font-bold truncate max-w-[120px]">{{ getAccountInfo('TIKTOK')?.default_product_id || activeProfile?.default_product_id || 'Chưa gắn mã' }}</span>
          </div>
        </div>

        <div class="pt-2 flex items-center justify-between text-[10px] border-t border-slate-800/80">
          <span class="text-slate-500">Gắn giỏ TikTok Shop</span>
          <button
            type="button"
            @click="editAccount('TIKTOK')"
            class="px-2 py-1 bg-pink-500/10 hover:bg-pink-500/20 text-pink-400 border border-pink-500/30 rounded-lg font-bold cursor-pointer transition-all"
          >
            ⚙️ Cấu hình
          </button>
        </div>
      </div>

      <!-- 1b. TIKTOK SHOP (Seller Center: đơn hàng, doanh thu, lãi lỗ) -->
      <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-fuchsia-500/50 transition-all space-y-3 relative overflow-hidden group">
        <div class="absolute top-0 right-0 w-24 h-24 bg-fuchsia-500/10 rounded-full blur-2xl group-hover:bg-fuchsia-500/20 transition-all"></div>
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-2xl">🛍️</span>
            <div>
              <h3 class="text-xs font-black text-white uppercase tracking-wider">TikTok Shop</h3>
              <p class="text-[10px] text-fuchsia-400 font-mono">Seller Center</p>
            </div>
          </div>
          <span
            class="px-2 py-0.5 rounded-full text-[9px] font-bold border"
            :class="getAccountInfo('TIKTOK_SHOP')?.has_token || getAccountInfo('TIKTOK_SHOP')?.account_id ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-slate-800 text-slate-400 border-slate-700'"
          >
            {{ getAccountInfo('TIKTOK_SHOP')?.has_token || getAccountInfo('TIKTOK_SHOP')?.account_id ? '🟢 Đã gắn shop' : '🟡 Chưa gắn shop' }}
          </span>
        </div>

        <div class="space-y-1.5 text-[11px] pt-1 border-t border-slate-800">
          <div class="flex items-center justify-between text-slate-400">
            <span>Shop:</span>
            <span class="text-white font-semibold truncate max-w-[130px]">{{ getAccountInfo('TIKTOK_SHOP')?.account_name || 'Chưa đặt tên' }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Shop ID:</span>
            <span class="font-mono text-teal-300 font-bold truncate max-w-[120px]">{{ getAccountInfo('TIKTOK_SHOP')?.account_id || 'Chưa gắn' }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Dùng cho:</span>
            <span class="text-fuchsia-300 font-semibold">Đơn hàng & lãi lỗ</span>
          </div>
        </div>

        <div class="pt-2 flex items-center justify-between text-[10px] border-t border-slate-800/80">
          <NuxtLink to="/orders" class="text-slate-400 hover:text-fuchsia-300">🧾 Xem đơn hàng</NuxtLink>
          <button
            type="button"
            @click="editAccount('TIKTOK_SHOP')"
            class="px-2 py-1 bg-fuchsia-500/10 hover:bg-fuchsia-500/20 text-fuchsia-400 border border-fuchsia-500/30 rounded-lg font-bold cursor-pointer transition-all"
          >
            ⚙️ Cấu hình
          </button>
        </div>
      </div>

      <!-- 2. SHOPEE VIDEO -->
      <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-amber-500/50 transition-all space-y-3 relative overflow-hidden group">
        <div class="absolute top-0 right-0 w-24 h-24 bg-amber-500/10 rounded-full blur-2xl group-hover:bg-amber-500/20 transition-all"></div>
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-2xl">🧡</span>
            <div>
              <h3 class="text-xs font-black text-white uppercase tracking-wider">Shopee Video</h3>
              <p class="text-[10px] text-amber-400 font-mono">Shopee Open Universal</p>
            </div>
          </div>
          <span
            class="px-2 py-0.5 rounded-full text-[9px] font-bold border"
            :class="getAccountInfo('SHOPEE')?.has_token ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-slate-800 text-slate-400 border-slate-700'"
          >
            {{ getAccountInfo('SHOPEE')?.has_token ? '🟢 Live API' : '🟡 Sandbox' }}
          </span>
        </div>

        <div class="space-y-1.5 text-[11px] pt-1 border-t border-slate-800">
          <div class="flex items-center justify-between text-slate-400">
            <span>Shop ID:</span>
            <span class="text-white font-semibold font-mono truncate max-w-[130px]">{{ getAccountInfo('SHOPEE')?.account_id || (activeProfile?.name ? activeProfile.name.toLowerCase().replace(/\s+/g, '_') : 'shop_shopee') }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Giỏ hàng:</span>
            <span class="text-amber-300 font-bold flex items-center space-x-1">
              <span>🛍️</span>
              <span>Universal Link</span>
            </span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Sản phẩm:</span>
            <span class="text-slate-300 truncate max-w-[120px]">{{ getAccountInfo('SHOPEE')?.default_product_title || activeProfile?.default_product_title || activeProfile?.main_products || 'Sản phẩm chủ lực' }}</span>
          </div>
        </div>

        <div class="pt-2 flex items-center justify-between text-[10px] border-t border-slate-800/80">
          <span class="text-slate-500">Universal Link Shopee</span>
          <button
            type="button"
            @click="editAccount('SHOPEE')"
            class="px-2 py-1 bg-amber-500/10 hover:bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded-lg font-bold cursor-pointer transition-all"
          >
            ⚙️ Cấu hình
          </button>
        </div>
      </div>

      <!-- 3. FACEBOOK REELS -->
      <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-blue-500/50 transition-all space-y-3 relative overflow-hidden group">
        <div class="absolute top-0 right-0 w-24 h-24 bg-blue-500/10 rounded-full blur-2xl group-hover:bg-blue-500/20 transition-all"></div>
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-2xl">💙</span>
            <div>
              <h3 class="text-xs font-black text-white uppercase tracking-wider">Facebook Reels</h3>
              <p class="text-[10px] text-blue-400 font-mono">Meta Graph v21.0</p>
            </div>
          </div>
          <span
            class="px-2 py-0.5 rounded-full text-[9px] font-bold border"
            :class="getAccountInfo('FACEBOOK')?.has_token ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-amber-500/20 text-amber-300 border-amber-500/30'"
          >
            {{ getAccountInfo('FACEBOOK')?.has_token ? '🟢 Live API' : '🟡 Sandbox' }}
          </span>
        </div>

        <div class="space-y-1.5 text-[11px] pt-1 border-t border-slate-800">
          <div class="flex items-center justify-between text-slate-400">
            <span>Fanpage:</span>
            <span class="text-white font-semibold truncate max-w-[130px]">{{ getAccountInfo('FACEBOOK')?.account_name || `Fanpage ${activeProfile?.name || 'Shop'}` }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Định dạng:</span>
            <span class="text-blue-300 font-bold">Facebook Reels 9:16</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Theo dõi:</span>
            <span class="font-mono text-teal-300 font-bold">
              {{ getAccountInfo('FACEBOOK')?.extra_data?.followers ? Number(getAccountInfo('FACEBOOK').extra_data.followers).toLocaleString() + ' followers' : 'Tự động đồng bộ' }}
            </span>
          </div>
        </div>

        <div class="pt-2 flex items-center justify-between text-[10px] border-t border-slate-800/80">
          <button
            type="button"
            @click="testAccountDirectly('FACEBOOK')"
            :disabled="isTestingPlatform === 'FACEBOOK'"
            class="text-emerald-400 hover:text-emerald-300 font-bold flex items-center space-x-1 cursor-pointer disabled:opacity-50"
          >
            <span v-if="isTestingPlatform === 'FACEBOOK'" class="animate-spin">⏳</span>
            <span v-else>🔍</span>
            <span>Test Kết Nối</span>
          </button>
          <button
            type="button"
            @click="editAccount('FACEBOOK')"
            class="px-2 py-1 bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 border border-blue-500/30 rounded-lg font-bold cursor-pointer transition-all"
          >
            ⚙️ Cấu hình Token
          </button>
        </div>
      </div>

      <!-- 4. YOUTUBE SHORTS -->
      <div class="p-4 bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-red-500/50 transition-all space-y-3 relative overflow-hidden group">
        <div class="absolute top-0 right-0 w-24 h-24 bg-red-500/10 rounded-full blur-2xl group-hover:bg-red-500/20 transition-all"></div>
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span class="text-2xl">🔴</span>
            <div>
              <h3 class="text-xs font-black text-white uppercase tracking-wider">YouTube Shorts</h3>
              <p class="text-[10px] text-red-400 font-mono">Data API v3 Resumable</p>
            </div>
          </div>
          <span
            class="px-2 py-0.5 rounded-full text-[9px] font-bold border"
            :class="getAccountInfo('YOUTUBE')?.has_token ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-amber-500/20 text-amber-300 border-amber-500/30'"
          >
            {{ getAccountInfo('YOUTUBE')?.has_token ? '🟢 Live API' : '🟡 Sandbox' }}
          </span>
        </div>

        <div class="space-y-1.5 text-[11px] pt-1 border-t border-slate-800">
          <div class="flex items-center justify-between text-slate-400">
            <span>Kênh:</span>
            <span class="text-white font-semibold truncate max-w-[130px]">{{ getAccountInfo('YOUTUBE')?.account_name || (activeProfile?.name ? activeProfile.name + ' Official' : 'Kênh YouTube Shop') }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Phân loại:</span>
            <span class="text-red-300 font-bold">Auto Tag #Shorts</span>
          </div>
          <div class="flex items-center justify-between text-slate-400">
            <span>Người đăng ký:</span>
            <span class="font-mono text-emerald-400 font-bold">
              {{ getAccountInfo('YOUTUBE')?.extra_data?.subscribers ? Number(getAccountInfo('YOUTUBE').extra_data.subscribers).toLocaleString() + ' subs' : 'Tự động đồng bộ' }}
            </span>
          </div>
        </div>

        <div class="pt-2 flex items-center justify-between text-[10px] border-t border-slate-800/80">
          <button
            type="button"
            @click="testAccountDirectly('YOUTUBE')"
            :disabled="isTestingPlatform === 'YOUTUBE'"
            class="text-emerald-400 hover:text-emerald-300 font-bold flex items-center space-x-1 cursor-pointer disabled:opacity-50"
          >
            <span v-if="isTestingPlatform === 'YOUTUBE'" class="animate-spin">⏳</span>
            <span v-else>🔍</span>
            <span>Test Kết Nối</span>
          </button>
          <button
            type="button"
            @click="editAccount('YOUTUBE')"
            class="px-2 py-1 bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 rounded-lg font-bold cursor-pointer transition-all"
          >
            ⚙️ Cấu hình OAuth
          </button>
        </div>
      </div>
    </div>

    <!-- ĐIỀU HƯỚNG TẬP TRUNG VỀ TRUNG TÂM QUẢN LÝ TÁC VỤ (TASK HUB) -->
    <div class="bg-gradient-to-r from-purple-950/40 via-slate-900 to-slate-900 border border-purple-500/30 p-5 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl">
      <div class="flex items-center space-x-3.5">
        <span class="p-3 bg-purple-500/20 text-purple-300 rounded-xl text-2xl border border-purple-500/30 shrink-0">
          📋
        </span>
        <div>
          <h3 class="text-sm font-bold text-white flex items-center space-x-2">
            <span>Toàn Bộ Tiến Độ & Lịch Đăng Đã Được Gom Về Task Hub</span>
            <span class="text-[10px] bg-purple-500/20 text-purple-300 px-2 py-0.5 rounded-full font-semibold">Tập Trung</span>
          </h3>
          <p class="text-xs text-slate-400 mt-0.5">
            Xem danh sách video đã lên lịch, theo dõi link xuất bản (TikTok, Shopee, Reels, Shorts), lọc trạng thái và dọn dẹp tại một nơi duy nhất.
          </p>
        </div>
      </div>
      <NuxtLink
        to="/tasks"
        class="px-4 py-2.5 bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold rounded-xl transition-all shadow-md shadow-purple-600/25 flex items-center space-x-2 shrink-0 cursor-pointer no-underline"
      >
        <span>Mở Trung Tâm Tác Vụ</span>
        <span>↗</span>
      </NuxtLink>
    </div>

    <!-- MODAL ĐĂNG VIDEO NHANH LÊN ĐA KÊNH -->
    <!-- MODAL XUẤT BẢN ĐA KÊNH & GIỎ HÀNG (2 LOẠI CAPTION + CHỌN SẢN PHẨM RIÊNG) -->
    <div
      v-if="showPublishModal"
      class="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-md flex items-center justify-center p-3 sm:p-4"
      @click.self="showPublishModal = false"
    >
      <div class="bg-slate-900 border border-slate-700 w-full max-w-4xl max-h-[92vh] rounded-2xl shadow-2xl flex flex-col overflow-hidden">
        <!-- HEADER CỐ ĐỊNH -->
        <div class="flex items-center justify-between p-4 sm:p-5 border-b border-slate-800 shrink-0 bg-slate-900">
          <div>
            <h3 class="text-sm font-black text-white flex items-center space-x-2">
              <span>🚀</span>
              <span>Xuất Bản Video Lên Đa Kênh — {{ activeProfile?.name || 'Shop' }}</span>
            </h3>
            <p class="text-[11px] text-slate-400 mt-0.5">
              Tách 2 loại Caption: <strong>E-commerce</strong> (TikTok/Shopee không SĐT) & <strong>Social</strong> (FB/YT có Hotline).
            </p>
          </div>
          <button
            type="button"
            @click="showPublishModal = false"
            class="w-7 h-7 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white flex items-center justify-center text-xs font-bold transition-all cursor-pointer"
          >
            ✕
          </button>
        </div>

        <!-- BODY CUỘN BÊN TRONG -->
        <div class="p-4 sm:p-6 overflow-y-auto space-y-4 text-xs flex-1">
          <!-- 1. CHỌN VIDEO THÀNH PHẨM -->
          <div>
            <label class="block text-slate-300 font-bold mb-1.5 flex items-center justify-between">
              <span>1. Chọn video thành phẩm cần đăng:</span>
              <span class="text-[11px] text-emerald-400 font-normal">({{ renderedVideos.length }} video sẵn sàng)</span>
            </label>
            <select
              v-model="selectedVideoId"
              @change="onSelectedVideoChanged"
              class="w-full bg-slate-950 border border-slate-700 text-white rounded-xl p-2.5 focus:border-emerald-500 focus:outline-none"
            >
              <option v-for="vid in renderedVideos" :key="vid.id" :value="vid.id">
                🎬 {{ cleanTitle(vid.title) }} ({{ Math.round(vid.duration) }}s) • {{ formatTime(vid.created_at) }}
              </option>
            </select>

            <!-- ẢNH BÌA của video (TikTok: tải lên đúng ảnh này; Shopee: chọn đúng khung hình này) -->
            <div v-if="selectedRendered" class="mt-2 flex items-center space-x-3 p-2.5 bg-slate-950 border border-slate-800 rounded-xl">
              <img v-if="selectedRendered.cover_url" :src="selectedRendered.cover_url" alt="Ảnh bìa" class="w-14 h-24 object-cover rounded-lg border border-slate-700" />
              <div v-else class="w-14 h-24 rounded-lg border border-dashed border-slate-700 flex items-center justify-center text-[10px] text-slate-500 text-center px-1">Chưa có ảnh bìa</div>
              <div class="flex-1 space-y-1.5">
                <p class="text-[11px] text-slate-300 font-bold">🖼️ Ảnh bìa video</p>
                <p class="text-[10px] text-slate-500">
                  {{ selectedRendered.cover_url ? 'TikTok dùng đúng ảnh này làm bìa; Shopee chọn đúng khung hình đẹp nhất đó.' : 'Chưa có ảnh bìa: bấm tạo để dùng khi đăng (khung hình thật đẹp nhất + kiểu của shop).' }}
                </p>
                <button
                  type="button"
                  @click="regenerateCover"
                  :disabled="coverBusy"
                  class="px-2.5 py-1 rounded-lg bg-pink-500/15 hover:bg-pink-500/25 border border-pink-500/40 text-pink-200 text-[11px] font-bold cursor-pointer disabled:opacity-50"
                >{{ coverBusy ? '⏳ Đang tạo...' : (selectedRendered.cover_url ? '🔄 Tạo lại ảnh bìa' : '✨ Tạo ảnh bìa') }}</button>
              </div>
            </div>
          </div>

          <!-- 2. CHỌN CÁC NỀN TẢNG PHÂN PHỐI -->
          <div>
            <div class="flex items-center justify-between mb-1.5">
              <label class="block text-slate-300 font-bold">2. Chọn các nền tảng phân phối:</label>
              <div class="flex items-center space-x-1.5">
                <button
                  type="button"
                  @click="selectedPlatforms = ['TIKTOK', 'SHOPEE']"
                  class="text-[10px] px-2 py-0.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/30 rounded-md font-bold cursor-pointer transition-all"
                >
                  🛒 TikTok + Shopee
                </button>
                <button
                  type="button"
                  @click="selectOnlyFbAndYt"
                  class="text-[10px] px-2 py-0.5 bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 border border-blue-500/30 rounded-md font-bold cursor-pointer transition-all"
                >
                  💙 FB + 🔴 YT
                </button>
                <button
                  type="button"
                  @click="selectAllPlatforms"
                  class="text-[10px] px-2 py-0.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-md font-semibold cursor-pointer"
                >
                  Tất cả 4 kênh
                </button>
              </div>
            </div>

            <label class="flex items-center gap-2 mb-2 text-xs text-slate-300 cursor-pointer">
              <input type="checkbox" v-model="attachTiktokCart" class="w-4 h-4 accent-pink-500" />
              <span>Gắn giỏ hàng TikTok Shop (Product Anchor) cho bài TikTok</span>
              <span class="text-[10px] text-slate-500">— tắt = đăng video thuần</span>
            </label>
            <div class="grid grid-cols-2 gap-2">
              <label
                v-for="p in platformOptions"
                :key="p.key"
                class="flex items-center space-x-2 p-2 rounded-xl border cursor-pointer transition-all"
                :class="selectedPlatforms.includes(p.key) ? 'bg-emerald-500/10 border-emerald-500 text-white' : 'bg-slate-950 border-slate-800 text-slate-400'"
              >
                <input
                  type="checkbox"
                  :value="p.key"
                  v-model="selectedPlatforms"
                  class="rounded border-slate-700 text-emerald-500 focus:ring-emerald-500 bg-slate-900"
                />
                <span class="text-base">{{ p.icon }}</span>
                <span class="text-xs font-semibold">{{ p.label }}</span>
              </label>
            </div>
          </div>

          <!-- 3. GIỎ HÀNG SẢN PHẨM E2E (TỰ ĐỘNG LẤY TỪ CẤU HÌNH SHOP) -->
          <div class="px-4 py-3 bg-slate-950/90 border border-slate-800 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs">
              <span class="text-slate-300 font-bold flex items-center space-x-1.5">
                <span>🛒</span>
                <span>3. Giỏ hàng E2E tự động (từ Cấu Hình Shop):</span>
              </span>
              <span class="text-pink-300 font-mono">
                🎵 TikTok ID: <strong class="text-white">{{ activeProfile?.default_product_id || tiktokProduct.product_id || 'Chưa cài' }}</strong>
                <span class="text-slate-400 font-sans">({{ activeProfile?.default_product_title || tiktokProduct.product_title || 'Bể Bạt Trọng Trung' }})</span>
              </span>
              <span class="text-amber-300 font-mono">
                🧡 Shopee ID: <strong class="text-white">{{ activeProfile?.default_shopee_product_id || activeProfile?.default_product_id || shopeeProduct.product_id || 'Chưa cài' }}</strong>
              </span>
            </div>
            <NuxtLink
              to="/profiles"
              class="text-[11px] px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-emerald-300 border border-emerald-500/30 rounded-lg font-bold shrink-0 no-underline transition-all"
            >
              ⚙️ Sửa ở Cấu Hình Shop
            </NuxtLink>
          </div>

          <!-- 4. CAPTION 4 LOẠI RIÊNG BIỆT CHO TỪNG NỀN TẢNG -->
          <div class="p-3.5 bg-slate-950/80 border border-slate-800 rounded-xl space-y-3">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between pb-2 border-b border-slate-800 gap-2">
              <div class="flex items-center space-x-2">
                <span class="text-[11px] font-bold text-slate-200 flex items-center space-x-1.5">
                  <span>📝</span>
                  <span>4. Caption Đăng Bài (AI Viết Riêng Từng Kênh)</span>
                </span>
                <button
                  type="button"
                  @click="generateAiCaptionsForCurrentVideo"
                  :disabled="isGeneratingAiCaptions"
                  class="px-2.5 py-1 bg-gradient-to-r from-purple-500/20 to-pink-500/20 hover:from-purple-500/30 hover:to-pink-500/30 border border-purple-500/40 text-purple-300 rounded-lg text-[10px] font-bold flex items-center space-x-1 cursor-pointer transition-all disabled:opacity-50"
                  title="Nhờ AI viết lại cả 4 caption độc nhất, bám sát nội dung video, chuẩn SEO từng nền tảng"
                >
                  <span v-if="isGeneratingAiCaptions" class="animate-spin">⏳</span>
                  <span v-else>✨</span>
                  <span>{{ isGeneratingAiCaptions ? 'AI đang viết...' : 'AI Viết Lại Cả 4 Ô' }}</span>
                </button>
              </div>
              <div class="grid grid-cols-2 sm:flex sm:items-center gap-1">
                <button
                  type="button"
                  @click="publishCaptionTab = 'tiktok'"
                  class="px-2.5 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer flex items-center justify-center space-x-1"
                  :class="publishCaptionTab === 'tiktok' ? 'bg-pink-500/20 text-pink-400 border border-pink-500 font-black shadow-md' : 'bg-slate-900 text-slate-400 hover:text-white border border-slate-800'"
                >
                  <span>🎵</span>
                  <span>TikTok Shop</span>
                </button>
                <button
                  type="button"
                  @click="publishCaptionTab = 'shopee'"
                  class="px-2.5 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer flex items-center justify-center space-x-1"
                  :class="publishCaptionTab === 'shopee' ? 'bg-amber-500/20 text-amber-400 border border-amber-500 font-black shadow-md' : 'bg-slate-900 text-slate-400 hover:text-white border border-slate-800'"
                >
                  <span>🟠</span>
                  <span>Shopee Video</span>
                </button>
                <button
                  type="button"
                  @click="publishCaptionTab = 'facebook'"
                  class="px-2.5 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer flex items-center justify-center space-x-1"
                  :class="publishCaptionTab === 'facebook' ? 'bg-blue-600/20 text-blue-400 border border-blue-500 font-black shadow-md' : 'bg-slate-900 text-slate-400 hover:text-white border border-slate-800'"
                >
                  <span>💙</span>
                  <span>FB Reels</span>
                </button>
                <button
                  type="button"
                  @click="publishCaptionTab = 'youtube'"
                  class="px-2.5 py-1 rounded-lg text-[10px] font-bold transition-all cursor-pointer flex items-center justify-center space-x-1"
                  :class="publishCaptionTab === 'youtube' ? 'bg-red-600/20 text-red-400 border border-red-500 font-black shadow-md' : 'bg-slate-900 text-slate-400 hover:text-white border border-slate-800'"
                >
                  <span>🔴</span>
                  <span>YouTube Shorts</span>
                </button>
              </div>
            </div>

            <!-- TAB 1: TIKTOK SHOP (GIỚI HẠN 150 KÝ TỰ CẢ HASHTAGS) -->
            <div v-if="publishCaptionTab === 'tiktok'" class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[10px] text-pink-400 font-bold flex items-center space-x-1">
                  <span>🛡️</span>
                  <span>Không SĐT • Giới hạn 150 ký tự cả tags</span>
                </span>
                <div class="flex items-center space-x-2">
                  <button
                    type="button"
                    @click="generateAiCaptionForChannel('tiktok')"
                    :disabled="generatingCaptionChannel === 'tiktok' || isGeneratingAiCaptions"
                    class="px-2 py-0.5 bg-pink-500/20 hover:bg-pink-500/30 text-pink-300 border border-pink-500/40 rounded text-[10px] font-bold cursor-pointer transition-all disabled:opacity-50"
                  >
                    {{ generatingCaptionChannel === 'tiktok' ? '⏳ Đang viết...' : '✨ AI Viết Lại Ô Này' }}
                  </button>
                  <button
                    v-if="captionTikTok.length > 150"
                    type="button"
                    @click="trimTo150('tiktok')"
                    class="px-2 py-0.5 bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 rounded text-[10px] font-bold cursor-pointer transition-all animate-pulse"
                    title="Tự động cắt tỉa câu từ & hashtag sao cho đúng 150 ký tự"
                  >
                    ✂️ Rút gọn về 150 ký tự
                  </button>
                  <button
                    type="button"
                    @click="resetCaptionTab('tiktok')"
                    class="text-[10px] text-slate-400 hover:text-pink-400 underline cursor-pointer"
                    title="Lấy lại nội dung caption TikTok từ video đang chọn"
                  >
                    🔄 Lấy lại từ Video
                  </button>
                </div>
              </div>
              <textarea
                v-model="captionTikTok"
                rows="6"
                class="w-full bg-slate-900 border rounded-xl p-3 text-xs sm:text-sm leading-relaxed focus:outline-none transition-all"
                :class="captionTikTok.length > 150 ? 'border-rose-500 text-rose-200' : 'border-slate-700 text-slate-100 focus:border-pink-500'"
                placeholder="Caption TikTok Shop (tối đa 150 ký tự cả tags)..."
              ></textarea>
              <div class="flex items-center justify-between text-[10px]">
                <span class="text-slate-400">⚡ TikTok chỉ cho phép tối đa 150 ký tự bao gồm cả hashtags.</span>
                <span
                  class="font-mono font-bold px-2 py-0.5 rounded"
                  :class="captionTikTok.length > 150 ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40' : captionTikTok.length >= 130 ? 'bg-amber-500/20 text-amber-300' : 'bg-emerald-500/20 text-emerald-300'"
                >
                  {{ captionTikTok.length }}/150 ký tự
                </span>
              </div>
            </div>

            <!-- TAB 2: SHOPEE VIDEO (GIỚI HẠN 150 KÝ TỰ CẢ HASHTAGS) -->
            <div v-else-if="publishCaptionTab === 'shopee'" class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[10px] text-amber-400 font-bold flex items-center space-x-1">
                  <span>🛡️</span>
                  <span>Không SĐT • Giới hạn 150 ký tự cả tags</span>
                </span>
                <div class="flex items-center space-x-2">
                  <button
                    type="button"
                    @click="generateAiCaptionForChannel('shopee')"
                    :disabled="generatingCaptionChannel === 'shopee' || isGeneratingAiCaptions"
                    class="px-2 py-0.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 rounded text-[10px] font-bold cursor-pointer transition-all disabled:opacity-50"
                  >
                    {{ generatingCaptionChannel === 'shopee' ? '⏳ Đang viết...' : '✨ AI Viết Lại Ô Này' }}
                  </button>
                  <button
                    v-if="captionShopee.length > 150"
                    type="button"
                    @click="trimTo150('shopee')"
                    class="px-2 py-0.5 bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 rounded text-[10px] font-bold cursor-pointer transition-all animate-pulse"
                    title="Tự động cắt tỉa câu từ & hashtag sao cho đúng 150 ký tự"
                  >
                    ✂️ Rút gọn về 150 ký tự
                  </button>
                  <button
                    type="button"
                    @click="resetCaptionTab('shopee')"
                    class="text-[10px] text-slate-400 hover:text-amber-400 underline cursor-pointer"
                    title="Lấy lại nội dung caption Shopee từ video đang chọn"
                  >
                    🔄 Lấy lại từ Video
                  </button>
                </div>
              </div>
              <textarea
                v-model="captionShopee"
                rows="6"
                class="w-full bg-slate-900 border rounded-xl p-3 text-xs sm:text-sm leading-relaxed focus:outline-none transition-all"
                :class="captionShopee.length > 150 ? 'border-rose-500 text-rose-200' : 'border-slate-700 text-slate-100 focus:border-amber-500'"
                placeholder="Caption Shopee Video (tối đa 150 ký tự cả tags)..."
              ></textarea>
              <div class="flex items-center justify-between text-[10px]">
                <span class="text-slate-400">⚡ Shopee Video chỉ cho phép tối đa 150 ký tự bao gồm cả hashtags.</span>
                <span
                  class="font-mono font-bold px-2 py-0.5 rounded"
                  :class="captionShopee.length > 150 ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40' : captionShopee.length >= 130 ? 'bg-amber-500/20 text-amber-300' : 'bg-emerald-500/20 text-emerald-300'"
                >
                  {{ captionShopee.length }}/150 ký tự
                </span>
              </div>
            </div>

            <!-- TAB 3: FACEBOOK REELS -->
            <div v-else-if="publishCaptionTab === 'facebook'" class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[10px] text-blue-400 font-bold flex items-center space-x-1">
                  <span>📞</span>
                  <span>Đầy đủ Hotline/Zalo, Link Shopee + TikTok • Chỉ gắn #facebookreels</span>
                </span>
                <div class="flex items-center space-x-2">
                  <button
                    type="button"
                    @click="generateAiCaptionForChannel('facebook')"
                    :disabled="generatingCaptionChannel === 'facebook' || isGeneratingAiCaptions"
                    class="px-2 py-0.5 bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 border border-blue-500/40 rounded text-[10px] font-bold cursor-pointer transition-all disabled:opacity-50"
                  >
                    {{ generatingCaptionChannel === 'facebook' ? '⏳ Đang viết...' : '✨ AI Viết Lại Ô Này' }}
                  </button>
                  <button
                    type="button"
                    @click="resetCaptionTab('facebook')"
                    class="text-[10px] text-slate-400 hover:text-blue-400 underline cursor-pointer"
                    title="Lấy lại nội dung caption FB Reels từ video đang chọn"
                  >
                    🔄 Lấy lại từ Video
                  </button>
                </div>
              </div>
              <textarea
                v-model="captionFacebook"
                rows="6"
                class="w-full bg-slate-900 border border-slate-700 text-slate-100 rounded-xl p-3 text-xs sm:text-sm leading-relaxed focus:border-blue-500 focus:outline-none"
                placeholder="Caption Facebook Reels (giữ Hotline, địa chỉ, Link Shopee & TikTok, chỉ hashtag Reels)..."
              ></textarea>
            </div>

            <!-- TAB 4: YOUTUBE SHORTS -->
            <div v-else class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-[10px] text-red-400 font-bold flex items-center space-x-1">
                  <span>📞</span>
                  <span>Đầy đủ Hotline/Zalo, Link Shopee + TikTok • Chỉ gắn #shorts #youtubeshorts</span>
                </span>
                <div class="flex items-center space-x-2">
                  <button
                    type="button"
                    @click="generateAiCaptionForChannel('youtube')"
                    :disabled="generatingCaptionChannel === 'youtube' || isGeneratingAiCaptions"
                    class="px-2 py-0.5 bg-red-500/20 hover:bg-red-500/30 text-red-300 border border-red-500/40 rounded text-[10px] font-bold cursor-pointer transition-all disabled:opacity-50"
                  >
                    {{ generatingCaptionChannel === 'youtube' ? '⏳ Đang viết...' : '✨ AI Viết Lại Ô Này' }}
                  </button>
                  <button
                    type="button"
                    @click="resetCaptionTab('youtube')"
                    class="text-[10px] text-slate-400 hover:text-red-400 underline cursor-pointer"
                    title="Lấy lại nội dung caption YouTube Shorts từ video đang chọn"
                  >
                    🔄 Lấy lại từ Video
                  </button>
                </div>
              </div>
              <textarea
                v-model="captionYouTube"
                rows="6"
                class="w-full bg-slate-900 border border-slate-700 text-slate-100 rounded-xl p-3 text-xs sm:text-sm leading-relaxed focus:border-red-500 focus:outline-none"
                placeholder="Caption YouTube Shorts (giữ Hotline, địa chỉ, Link Shopee & TikTok, chỉ hashtag Shorts)..."
              ></textarea>
            </div>
          </div>

          <!-- 5. THỜI GIAN XUẤT BẢN (ĐĂNG NGAY HOẶC ĐẶT LỊCH HẸN GIỜ) -->
          <div class="p-3.5 bg-slate-950/80 border border-slate-800 rounded-xl space-y-3">
            <div class="flex items-center justify-between pb-1.5 border-b border-slate-800">
              <span class="text-[11px] font-bold text-teal-300 flex items-center space-x-1.5">
                <span>⏰</span>
                <span>5. Thời Gian Xuất Bản (Đăng Ngay Hoặc Đặt Lịch Hẹn Giờ)</span>
              </span>
              <span class="text-[10px] text-slate-400 font-mono">{{ publishMode === 'now' ? 'Xuất bản tức thì' : (publishMode === 'slots' ? 'Tự chọn khung giờ trống' : 'Tự động đăng theo lịch') }}</span>
            </div>

            <!-- CHỌN CHẾ ĐỘ -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <button
                type="button"
                @click="publishMode = 'now'"
                class="p-2.5 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-2"
                :class="publishMode === 'now' ? 'bg-emerald-500/10 border-emerald-500 text-emerald-300 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-base">⚡</span>
                <div>
                  <p class="text-xs font-bold">Đăng Ngay Lập Tức</p>
                  <p class="text-[10px] text-slate-400">Xuất bản video ngay khi bấm xác nhận</p>
                </div>
              </button>

              <button
                type="button"
                @click="setScheduleMode"
                class="p-2.5 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-2"
                :class="publishMode === 'schedule' ? 'bg-purple-500/10 border-purple-500 text-purple-300 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-base">⏰</span>
                <div>
                  <p class="text-xs font-bold">Đặt Lịch Hẹn Giờ</p>
                  <p class="text-[10px] text-slate-400">Chọn ngày & khung giờ vàng kéo tương tác</p>
                </div>
              </button>

              <button
                type="button"
                @click="setSlotsMode"
                class="p-2.5 rounded-xl border text-left transition-all cursor-pointer flex items-center space-x-2"
                :class="publishMode === 'slots' ? 'bg-amber-500/10 border-amber-500 text-amber-300 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
              >
                <span class="text-base">🎯</span>
                <div>
                  <p class="text-xs font-bold">Đăng Theo Khung Giờ</p>
                  <p class="text-[10px] text-slate-400">Tự chọn khung giờ trống kế tiếp của shop</p>
                </div>
              </button>
            </div>

            <!-- CHẾ ĐỘ 3: KHUNG GIỜ TRỐNG THEO CẤU HÌNH SHOP -->
            <div v-if="publishMode === 'slots'" class="p-3 bg-amber-950/20 border border-amber-500/30 rounded-xl space-y-1.5">
              <template v-if="nextSlotInfo.slots.length">
                <p class="text-[11px] text-slate-300">
                  Khung giờ của shop:
                  <span v-for="t in nextSlotInfo.slots" :key="t" class="inline-block mx-0.5 px-1.5 py-0.5 rounded bg-slate-900 border border-slate-700 font-mono text-[10px] text-amber-200">{{ t }}</span>
                </p>
                <p class="text-xs font-black text-amber-300">🎯 Sẽ đăng vào: {{ nextSlotInfo.next_slot_label || 'Đã hết khung trống trong 4 tuần tới' }}</p>
                <p class="text-[10px] text-slate-400">Hôm nay khung nào còn trống thì đăng vào khung đó, hết thì sang khung kế tiếp / ngày mai (mỗi khung 1 video).</p>
              </template>
              <p v-else class="text-[11px] text-rose-300">Shop chưa cấu hình khung giờ. Vào <strong>Cấu Hình Shop</strong> → "Khung Giờ Đăng Bài" để thêm (ví dụ 01:00, 02:00, 19:00, 20:00).</p>
            </div>

            <!-- NẾU CHỌN ĐẶT LỊCH HẸN GIỜ (CHỌN NGÀY & GIỜ RÕ RÀNG TRỰC QUAN) -->
            <div v-if="publishMode === 'schedule'" class="p-3 bg-purple-950/20 border border-purple-500/30 rounded-xl space-y-3">
              <!-- CHỌN NGÀY RÕ RÀNG -->
              <div class="space-y-1.5">
                <div class="flex items-center justify-between">
                  <label class="block text-slate-200 font-bold text-[11px] flex items-center space-x-1">
                    <span>📅</span>
                    <span>1. Chọn Ngày Đăng:</span>
                  </label>
                  <input
                    type="date"
                    v-model="selectedScheduleDate"
                    class="bg-slate-950 border border-purple-500/50 rounded-lg px-2.5 py-1 text-white text-xs font-mono focus:outline-none focus:border-purple-400"
                  />
                </div>
                <div class="grid grid-cols-4 sm:grid-cols-7 gap-1.5">
                  <button
                    v-for="day in weekDayOptions"
                    :key="day.dateStr"
                    type="button"
                    @click="selectedScheduleDate = day.dateStr"
                    class="p-1.5 rounded-lg text-center border transition-all cursor-pointer flex flex-col items-center justify-center space-y-0.5"
                    :class="selectedScheduleDate === day.dateStr
                      ? 'bg-purple-600 text-white border-purple-400 shadow-md shadow-purple-500/25 font-bold ring-1 ring-purple-300'
                      : 'bg-slate-900 text-slate-300 border-slate-700/80 hover:bg-slate-800 hover:border-slate-600'"
                  >
                    <span class="text-[10px] font-bold">{{ day.shortLabel }}</span>
                    <span class="text-[9px] font-mono opacity-80">{{ day.dateFormatted }}</span>
                  </button>
                </div>
              </div>

              <!-- CHỌN GIỜ ĐĂNG (KHUNG GIỜ VÀNG) -->
              <div class="space-y-1.5 pt-2 border-t border-purple-900/40">
                <div class="flex items-center justify-between">
                  <label class="block text-slate-200 font-bold text-[11px] flex items-center space-x-1">
                    <span>⏰</span>
                    <span>2. Chọn Giờ Đăng (Khung Giờ Vàng):</span>
                  </label>
                  <input
                    type="time"
                    v-model="selectedScheduleTime"
                    class="bg-slate-950 border border-purple-500/50 rounded-lg px-2.5 py-1 text-white text-xs font-mono focus:outline-none focus:border-purple-400"
                  />
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5">
                  <button
                    type="button"
                    @click="setScheduleQuickTime('11:30')"
                    class="p-1.5 rounded-lg text-[10px] border transition-all text-left cursor-pointer"
                    :class="selectedScheduleTime === '11:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌤️ 11:30 Trưa</p>
                    <p class="text-[9px] text-slate-500">Giờ nghỉ trưa</p>
                  </button>
                  <button
                    type="button"
                    @click="setScheduleQuickTime('19:30')"
                    class="p-1.5 rounded-lg text-[10px] border transition-all text-left cursor-pointer"
                    :class="selectedScheduleTime === '19:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌙 19:30 Tối</p>
                    <p class="text-[9px] text-slate-500">Vàng TikTok</p>
                  </button>
                  <button
                    type="button"
                    @click="setScheduleQuickTime('20:30')"
                    class="p-1.5 rounded-lg text-[10px] border transition-all text-left cursor-pointer"
                    :class="selectedScheduleTime === '20:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">✨ 20:30 Tối</p>
                    <p class="text-[9px] text-slate-500">Tương tác cao</p>
                  </button>
                  <button
                    type="button"
                    @click="setScheduleQuickTime('07:30')"
                    class="p-1.5 rounded-lg text-[10px] border transition-all text-left cursor-pointer"
                    :class="selectedScheduleTime === '07:30' ? 'bg-purple-500/30 border-purple-400 text-purple-200 font-bold' : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'"
                  >
                    <p class="font-bold">🌅 07:30 Sáng</p>
                    <p class="text-[9px] text-slate-500">Đầu ngày</p>
                  </button>
                </div>
              </div>

              <!-- DÒNG XÁC NHẬN LỊCH HẸN TRỰC QUAN -->
              <div class="p-2.5 bg-purple-900/30 border border-purple-500/40 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-1 text-[11px]">
                <span class="text-purple-300 font-semibold flex items-center space-x-1">
                  <span>🎯</span>
                  <span>Lịch hẹn phát sóng:</span>
                </span>
                <span class="font-mono font-bold text-amber-300">
                  {{ formattedSchedulePreview || 'Vui lòng chọn ngày & giờ' }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- FOOTER CỐ ĐỊNH Ở ĐÁY (LUÔN HIỂN THỊ NÚT ĐĂNG NGAY / ĐẶT LỊCH) -->
        <div class="flex items-center justify-end space-x-2 p-4 border-t border-slate-800 shrink-0 bg-slate-900/95">
          <button
            type="button"
            @click="showPublishModal = false"
            class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-bold cursor-pointer transition-all"
          >
            Hủy
          </button>
          <button
            type="button"
            @click="submitPublishNow"
            :disabled="isSubmitting || !selectedVideoId || selectedPlatforms.length === 0 || (publishMode === 'slots' && !nextSlotInfo.next_slot)"
            class="px-5 py-2.5 rounded-xl text-xs font-black shadow-lg transition-all flex items-center space-x-1.5 disabled:opacity-50 disabled:pointer-events-none cursor-pointer"
            :class="publishMode === 'schedule' ? 'bg-gradient-to-r from-purple-500 to-indigo-400 hover:from-purple-400 hover:to-indigo-300 text-white shadow-purple-500/20' : (publishMode === 'slots' ? 'bg-gradient-to-r from-amber-500 to-orange-400 hover:from-amber-400 hover:to-orange-300 text-slate-950 shadow-amber-500/20' : 'bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 shadow-emerald-500/20')"
          >
            <span v-if="isSubmitting" class="animate-spin">⏳</span>
            <span v-else>{{ publishMode === 'schedule' ? '⏰' : (publishMode === 'slots' ? '🎯' : '🚀') }}</span>
            <span>{{ publishMode === 'schedule' ? `XÁC NHẬN ĐẶT LỊCH (${selectedPlatforms.length} KÊNH)` : (publishMode === 'slots' ? `ĐĂNG VÀO KHUNG GIỜ TRỐNG (${selectedPlatforms.length} KÊNH)` : `BẮT ĐẦU ĐĂNG NGAY (${selectedPlatforms.length} KÊNH)`) }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL CẤU HÌNH TÀI KHOẢN KÊNH TRỰC TIẾP TRÊN UI -->
    <div
      v-if="showAccountModal"
      class="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto"
      @click.self="showAccountModal = false"
    >
      <div class="bg-slate-900 border border-slate-700 w-full max-w-lg rounded-2xl shadow-2xl p-6 space-y-4 max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between pb-3 border-b border-slate-800">
          <div>
            <h3 class="text-sm font-black text-white flex items-center space-x-2">
              <span>⚙️</span>
              <span>Cấu Hình: {{ accountForm.platform_display || accountForm.platform }}</span>
            </h3>
            <p class="text-[11px] text-slate-400 mt-0.5">
              Cấu hình trực tiếp API Token, ID Kênh & Sản phẩm liên kết.
            </p>
          </div>
          <button
            type="button"
            @click="showAccountModal = false"
            class="text-slate-400 hover:text-white cursor-pointer"
          >
            ✕
          </button>
        </div>

        <form @submit.prevent="saveAccountConfig" class="space-y-3.5 text-xs">
          <!-- TÊN HIỂN THỊ KÊNH -->
          <div>
            <label class="block font-semibold text-slate-300 mb-1">Tên Hiển Thị Kênh / Fanpage</label>
            <input
              v-model="accountForm.name"
              type="text"
              required
              class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-emerald-500"
            />
          </div>

          <!-- TRƯỜNG DÀNH RIÊNG CHO FACEBOOK -->
          <div v-if="accountForm.platform === 'FACEBOOK'" class="space-y-3 p-3 bg-blue-500/5 border border-blue-500/20 rounded-xl">
            <div class="flex items-center justify-between text-blue-400 font-bold">
              <span>💙 Cài Đặt Facebook Graph API v21.0</span>
              <span class="text-[10px] font-normal text-slate-400">Page Reels API</span>
            </div>
            <div>
              <label class="block font-semibold text-slate-300 mb-1">Fanpage ID (ID Trang Facebook)</label>
              <input
                v-model="accountForm.account_id"
                type="text"
                required
                placeholder="VD: 104829104928172"
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <div class="flex items-center justify-between mb-1">
                <label class="block font-semibold text-slate-300">Page Access Token (Token Quản Trị Trang)</label>
                <button
                  type="button"
                  @click="scanFacebookPages"
                  :disabled="isFetchingFbPages"
                  class="px-2 py-0.5 bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 border border-blue-500/40 rounded text-[10px] font-bold flex items-center space-x-1 cursor-pointer transition-all disabled:opacity-50"
                >
                  <span v-if="isFetchingFbPages" class="animate-spin">⏳</span>
                  <span v-else>📋</span>
                  <span>Quét & Chọn Fanpage từ Token</span>
                </button>
              </div>
              <textarea
                v-model="accountForm.access_token"
                rows="3"
                placeholder="Dán Page Access Token (EAA...) để đăng Reels thật hoặc để trống để chạy Sandbox..."
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono text-[11px] focus:outline-none focus:border-blue-500"
              ></textarea>
            </div>

            <!-- DANH SÁCH FANPAGE QUÉT ĐƯỢC TỪ TOKEN -->
            <div v-if="fbDiscoveredPages.length > 0" class="p-2.5 bg-blue-950/40 border border-blue-500/30 rounded-xl space-y-2">
              <div class="flex items-center justify-between text-[11px] font-bold text-blue-300">
                <span>📋 Danh Sách Fanpage Quét Được ({{ fbDiscoveredPages.length }})</span>
                <span class="text-[9px] text-slate-400">Click để chọn</span>
              </div>
              <div class="space-y-1.5 max-h-40 overflow-y-auto">
                <div
                  v-for="p in fbDiscoveredPages"
                  :key="p.id"
                  @click="selectFacebookPage(p)"
                  class="flex items-center justify-between p-2 rounded-lg border cursor-pointer transition-all hover:bg-blue-500/20"
                  :class="accountForm.account_id === p.id ? 'bg-blue-500/20 border-blue-400 text-white' : 'bg-slate-950 border-slate-800 text-slate-300'"
                >
                  <div class="flex items-center space-x-2">
                    <img v-if="p.avatar_url" :src="p.avatar_url" class="w-6 h-6 rounded-full object-cover" />
                    <span v-else class="text-base">🚩</span>
                    <div>
                      <p class="font-bold text-xs">{{ p.name }}</p>
                      <p class="text-[9px] text-slate-400 font-mono">ID: {{ p.id }} • {{ p.followers }} followers</p>
                    </div>
                  </div>
                  <span class="text-[10px] px-2 py-0.5 rounded font-bold" :class="accountForm.account_id === p.id ? 'bg-emerald-500 text-slate-950' : 'bg-blue-500/20 text-blue-300'">
                    {{ accountForm.account_id === p.id ? '✓ Đang chọn' : 'Chọn Page' }}
                  </span>
                </div>
              </div>
            </div>

            <div class="text-[11px] text-slate-400 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800 space-y-1.5">
              <p class="font-bold text-slate-300">💡 Hướng dẫn chọn đúng Fanpage (Không nhầm sang nick cá nhân):</p>
              <p>1. Vào <a href="https://developers.facebook.com/tools/explorer/" target="_blank" class="text-blue-400 underline font-bold">Meta Graph API Explorer ↗</a>.</p>
              <p>2. Ở ô <strong class="text-white">User or Page</strong>, bấm chọn đúng <strong>Trang Fanpage Bán Hàng</strong>, đừng để mặc định là User Token cá nhân.</p>
              <p>3. Hoặc chỉ cần dán Token vào ô trên &gt; Bấm nút <strong class="text-blue-300">📋 Quét & Chọn Fanpage từ Token</strong> để hệ thống tự lọc ra danh sách Page cho sếp chọn 1-click!</p>
            </div>
          </div>

          <!-- TRƯỜNG DÀNH RIÊNG CHO YOUTUBE -->
          <div v-else-if="accountForm.platform === 'YOUTUBE'" class="space-y-3 p-3 bg-red-500/5 border border-red-500/20 rounded-xl">
            <div class="flex items-center justify-between text-red-400 font-bold">
              <span>🔴 Cài Đặt YouTube Data API v3 (Shorts)</span>
              <span class="text-[10px] font-normal text-slate-400">Google OAuth 2.0</span>
            </div>
            <div>
              <label class="block font-semibold text-slate-300 mb-1">YouTube Channel ID</label>
              <input
                v-model="accountForm.account_id"
                type="text"
                placeholder="VD: UCxxxxxxxxxxxx hoặc để trống nếu dùng /mine"
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-red-500"
              />
            </div>
            <div class="grid grid-cols-2 gap-2">
              <div>
                <label class="block font-semibold text-slate-300 mb-1">Google Client ID</label>
                <input
                  v-model="accountForm.api_key"
                  type="text"
                  placeholder="xxxxx.apps.googleusercontent.com"
                  class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono text-[10px] focus:outline-none focus:border-red-500"
                />
              </div>
              <div>
                <label class="block font-semibold text-slate-300 mb-1">Google Client Secret</label>
                <input
                  v-model="accountForm.api_secret"
                  type="text"
                  placeholder="GOCSPX-xxxx"
                  class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono text-[10px] focus:outline-none focus:border-red-500"
                />
              </div>
            </div>
            <div>
              <label class="block font-semibold text-slate-300 mb-1">Google OAuth Refresh Token (Tự Động Gia Hạn)</label>
              <textarea
                v-model="accountForm.refresh_token"
                rows="2"
                placeholder="Dán Refresh Token (1//04...) để hệ thống tự duy trì kết nối vĩnh viễn..."
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono text-[11px] focus:outline-none focus:border-red-500"
              ></textarea>
            </div>
            <div>
              <label class="block font-semibold text-slate-300 mb-1">Access Token Tạm Thời (Tùy chọn)</label>
              <input
                v-model="accountForm.access_token"
                type="text"
                placeholder="Dán Access Token tạm thời (nếu không có Refresh Token)..."
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono text-[11px] focus:outline-none focus:border-red-500"
              />
            </div>
            <!-- NÚT 1-CLICK KẾT NỐI TRỰC TIẾP QUA GOOGLE OAUTH -->
            <div class="pt-1 pb-1">
              <a
                :href="youtubeAuthUrl"
                class="w-full py-2.5 px-3 bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white text-xs font-bold rounded-xl shadow-lg shadow-red-500/20 transition-all flex items-center justify-center space-x-2 cursor-pointer no-underline block text-center"
              >
                <span>🚀</span>
                <span>Bấm 1-Click: Đăng Nhập & Kết Nối Kênh YouTube Tự Động</span>
              </a>
            </div>

            <div class="text-[11px] text-slate-400 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800 space-y-1">
              <p class="font-bold text-slate-300">💡 Hướng dẫn kết nối YouTube:</p>
              <p>1. Bật <strong class="text-red-400">YouTube Data API v3</strong> trên Google Cloud Console.</p>
              <p>2. Scope cần cấp: <code class="text-amber-300">https://www.googleapis.com/auth/youtube.upload</code>.</p>
              <p>3. Chỉ cần bấm nút đỏ ở trên hoặc dán <strong>Client ID + Client Secret + Refresh Token</strong>.</p>
            </div>
          </div>

          <!-- TRƯỜNG DÀNH RIÊNG CHO TIKTOK SHOP -->
          <div v-else-if="accountForm.platform === 'TIKTOK_SHOP'" class="space-y-3 p-3 bg-fuchsia-500/5 border border-fuchsia-500/20 rounded-xl">
            <div class="flex items-center justify-between text-fuchsia-400 font-bold">
              <span>🛍️ TikTok Shop (Seller Center)</span>
              <span class="text-[10px] font-normal text-slate-400">Chỉ lưu token để kéo đơn — không đăng video</span>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label class="block text-[11px] text-slate-400 mb-1">Tên shop</label>
                <input v-model="accountForm.name" type="text" class="w-full bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2" />
              </div>
              <div>
                <label class="block text-[11px] text-slate-400 mb-1">Shop Cipher (lấy từ API Get Authorization Shop)</label>
                <input v-model="accountForm.account_id" type="text" class="w-full bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 font-mono" />
              </div>
              <div>
                <label class="block text-[11px] text-slate-400 mb-1">App Key</label>
                <input v-model="accountForm.api_key" type="text" class="w-full bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 font-mono" />
              </div>
              <div>
                <label class="block text-[11px] text-slate-400 mb-1">App Secret</label>
                <input v-model="accountForm.api_secret" type="password" placeholder="Để trống nếu giữ nguyên" class="w-full bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 font-mono" />
              </div>
              <div class="md:col-span-2">
                <label class="block text-[11px] text-slate-400 mb-1">Access Token</label>
                <input v-model="accountForm.access_token" type="password" placeholder="Để trống nếu giữ nguyên" class="w-full bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 font-mono" />
              </div>
            </div>
          </div>

          <div v-else-if="accountForm.platform === 'TIKTOK'" class="space-y-3 p-3 bg-pink-500/5 border border-pink-500/20 rounded-xl">
            <div class="flex items-center justify-between text-pink-400 font-bold">
              <span>🎵 Kênh TikTok Shop</span>
              <span class="text-[10px] font-normal text-slate-400">Đăng qua trình duyệt</span>
            </div>
            <div>
              <label class="block font-semibold text-slate-300 mb-1">Username Kênh TikTok</label>
              <input
                v-model="accountForm.account_id"
                type="text"
                required
                :placeholder="'VD: @' + (activeProfile?.name ? activeProfile.name.toLowerCase().replace(/\s+/g, '') : 'ten_shop')"
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-pink-500"
              />
            </div>
            <!-- KẾT NỐI BẰNG TRÌNH DUYỆT (PLAYWRIGHT) - KHÔNG CẦN API KEY -->
            <div class="p-3 bg-slate-950/80 border border-pink-500/30 rounded-xl space-y-2">
              <div class="flex items-center justify-between">
                <span class="font-bold text-pink-300 text-xs">🌐 Kết nối bằng trình duyệt (không cần API key)</span>
                <span
                  class="text-[10px] px-2 py-0.5 rounded font-bold"
                  :class="accountForm.is_verified ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >{{ accountForm.is_verified ? '✓ Đã kết nối' : 'Chưa kết nối' }}</span>
              </div>
              <p class="text-[11px] text-slate-400 leading-relaxed">
                Bấm nút dưới: một cửa sổ trình duyệt mở ra, bạn đăng nhập tài khoản TikTok <strong>của shop này</strong> (1 lần, chờ tối đa 5 phút).
                Phiên đăng nhập được lưu riêng cho từng shop trên máy này, các lần đăng sau tự dùng lại.
              </p>
              <button
                v-if="accountForm.id"
                type="button"
                @click="testCurrentFormConnection"
                :disabled="isTestingPlatform === accountForm.platform"
                class="w-full py-2.5 px-3 bg-gradient-to-r from-pink-600 to-pink-500 hover:from-pink-500 hover:to-pink-400 text-white text-xs font-bold rounded-xl shadow-lg transition-all flex items-center justify-center space-x-2 cursor-pointer disabled:opacity-60"
              >
                <span v-if="isTestingPlatform === accountForm.platform" class="animate-spin">⏳</span>
                <span v-else>🔗</span>
                <span>{{ isTestingPlatform === accountForm.platform ? 'Đang chờ bạn đăng nhập trong cửa sổ trình duyệt...' : (accountForm.is_verified ? 'Kết nối lại / Kiểm tra TikTok' : 'Mở cửa sổ đăng nhập TikTok') }}</span>
              </button>
              <p v-else class="text-[11px] text-amber-300">Bấm "Lưu" trước, sau đó mở lại hộp thoại này để kết nối.</p>
            </div>

            <!-- SẢN PHẨM MẶC ĐỊNH GẮN GIỎ HÀNG TIKTOK SHOP (TỪ CẤU HÌNH SHOP) -->
            <div class="p-3 bg-slate-950/80 border border-slate-800 rounded-xl space-y-2.5">
              <div class="flex items-center justify-between">
                <label class="font-bold text-amber-400 text-xs flex items-center space-x-1.5">
                  <span>🛒</span>
                  <span>Sản Phẩm Mặc Định Gắn Giỏ Hàng TikTok Shop (E2E)</span>
                </label>
                <NuxtLink to="/profiles" class="text-[10px] text-emerald-400 hover:text-emerald-300 underline">
                  ⚙️ Sửa ở Cấu Hình Shop →
                </NuxtLink>
              </div>

              <div class="grid grid-cols-3 gap-2">
                <div class="col-span-1">
                  <label class="block text-[10px] text-slate-400 mb-1">ID SP TikTok (E2E)</label>
                  <input
                    v-model="accountForm.default_product_id"
                    type="text"
                    placeholder="Item ID Shopee (dãy số), VD: 57356390177"
                    class="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono text-[11px] focus:outline-none focus:border-pink-500"
                  />
                </div>
                <div class="col-span-2">
                  <label class="block text-[10px] text-slate-400 mb-1">Tên Hiển Thị Trên Giỏ Hàng</label>
                  <input
                    v-model="accountForm.default_product_title"
                    type="text"
                    placeholder="VD: Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung"
                    class="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white text-[11px] focus:outline-none focus:border-pink-500"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- TRƯỜNG DÀNH CHO SHOPEE -->
          <div v-else class="space-y-3.5">
            <div>
              <label class="block font-semibold text-slate-300 mb-1">Username / ID Kênh Shopee</label>
              <input
                v-model="accountForm.account_id"
                type="text"
                required
                :placeholder="'VD: ' + (activeProfile?.name ? activeProfile.name.toLowerCase().replace(/\s+/g, '_') : 'ten_shop_official')"
                class="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-white font-mono focus:outline-none focus:border-amber-500"
              />
            </div>

            <!-- SẢN PHẨM MẶC ĐỊNH GẮN GIỎ HÀNG SHOPEE (TỪ CẤU HÌNH SHOP) -->
            <div class="p-3 bg-slate-950/80 border border-slate-800 rounded-xl space-y-2.5">
              <div class="flex items-center justify-between">
                <label class="font-bold text-amber-400 text-xs flex items-center space-x-1.5">
                  <span>🛒</span>
                  <span>Sản Phẩm Mặc Định Gắn Giỏ Hàng Shopee (E2E)</span>
                </label>
                <NuxtLink to="/profiles" class="text-[10px] text-emerald-400 hover:text-emerald-300 underline">
                  ⚙️ Sửa ở Cấu Hình Shop →
                </NuxtLink>
              </div>

              <div class="grid grid-cols-3 gap-2">
                <div class="col-span-1">
                  <label class="block text-[10px] text-slate-400 mb-1">ID SP Shopee (E2E)</label>
                  <input
                    v-model="accountForm.default_product_id"
                    type="text"
                    placeholder="Item ID Shopee (dãy số), VD: 57356390177"
                    class="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white font-mono text-[11px] focus:outline-none focus:border-amber-500"
                  />
                </div>
                <div class="col-span-2">
                  <label class="block text-[10px] text-slate-400 mb-1">Tên Sản Phẩm Hiển Thị</label>
                  <input
                    v-model="accountForm.default_product_title"
                    type="text"
                    placeholder="VD: Bể Bạt 4x3x1m (30m2) - Bể Bạt Trọng Trung"
                    class="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white text-[11px] focus:outline-none focus:border-amber-500"
                  />
                </div>
              </div>
            </div>

            <!-- KẾT NỐI BẰNG TRÌNH DUYỆT (PLAYWRIGHT) - KHÔNG CẦN API KEY -->
            <div class="p-3 bg-slate-950/80 border border-amber-500/30 rounded-xl space-y-2">
              <div class="flex items-center justify-between">
                <span class="font-bold text-amber-300 text-xs">🌐 Kết nối bằng trình duyệt (không cần API key)</span>
                <span
                  class="text-[10px] px-2 py-0.5 rounded font-bold"
                  :class="accountForm.is_verified ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >{{ accountForm.is_verified ? '✓ Đã kết nối' : 'Chưa kết nối' }}</span>
              </div>
              <p class="text-[11px] text-slate-400 leading-relaxed">
                Bấm nút dưới: một cửa sổ trình duyệt mở ra, bạn đăng nhập tài khoản Shopee (Kênh Người Bán) <strong>của shop này</strong> (1 lần, chờ tối đa 5 phút).
                Phiên đăng nhập được lưu riêng cho từng shop trên máy này, các lần đăng sau tự dùng lại.
              </p>
              <button
                v-if="accountForm.id"
                type="button"
                @click="testCurrentFormConnection"
                :disabled="isTestingPlatform === accountForm.platform"
                class="w-full py-2.5 px-3 bg-gradient-to-r from-amber-600 to-amber-500 hover:from-amber-500 hover:to-amber-400 text-white text-xs font-bold rounded-xl shadow-lg transition-all flex items-center justify-center space-x-2 cursor-pointer disabled:opacity-60"
              >
                <span v-if="isTestingPlatform === accountForm.platform" class="animate-spin">⏳</span>
                <span v-else>🔗</span>
                <span>{{ isTestingPlatform === accountForm.platform ? 'Đang chờ bạn đăng nhập trong cửa sổ trình duyệt...' : (accountForm.is_verified ? 'Kết nối lại / Kiểm tra Shopee (Kênh Người Bán)' : 'Mở cửa sổ đăng nhập Shopee (Kênh Người Bán)') }}</span>
              </button>
              <p v-else class="text-[11px] text-amber-300">Bấm "Lưu" trước, sau đó mở lại hộp thoại này để kết nối.</p>
            </div>
          </div>

          <div class="flex items-center space-x-2 pt-1">
            <input
              id="autoPublishCheck"
              type="checkbox"
              v-model="accountForm.auto_publish_enabled"
              class="rounded text-emerald-500 focus:ring-0 bg-slate-900 border-slate-700"
            />
            <label for="autoPublishCheck" class="text-slate-300 font-semibold cursor-pointer text-xs">
              Tự động xuất bản khi video vừa cook xong
            </label>
          </div>

          <div class="flex items-center justify-between pt-3 border-t border-slate-800">
            <button
              v-if="accountForm.id"
              type="button"
              @click="testCurrentFormConnection"
              :disabled="isTestingPlatform === accountForm.platform"
              class="px-3 py-2 bg-slate-800 hover:bg-slate-700 text-teal-300 rounded-xl text-xs font-bold flex items-center space-x-1 cursor-pointer disabled:opacity-50"
            >
              <span v-if="isTestingPlatform === accountForm.platform" class="animate-spin">⏳</span>
              <span v-else>🔍</span>
              <span>Test Kết Nối</span>
            </button>
            <div v-else></div>

            <div class="flex items-center space-x-2">
              <button
                type="button"
                @click="showAccountModal = false"
                class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-bold cursor-pointer"
              >
                Hủy
              </button>
              <button
                type="submit"
                :disabled="isSavingAccount"
                class="px-5 py-2 bg-gradient-to-r from-emerald-500 to-teal-400 hover:from-emerald-400 hover:to-teal-300 text-slate-950 rounded-xl text-xs font-black shadow-md cursor-pointer disabled:opacity-50"
              >
                <span v-if="isSavingAccount">⏳</span>
                <span v-else>💾</span>
                <span>Lưu Cấu Hình</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useBrandProfile } from '~/composables/useBrandProfile'

const route = useRoute()
const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8008'

const youtubeAuthUrl = computed(() => {
  const ytAcc = accountsList.value?.find((a: any) => a.platform === 'YOUTUBE') || accountsSummary.value?.find((a: any) => a.platform === 'YOUTUBE')
  const clientId = (ytAcc?.api_key || accountForm.value?.api_key || '').trim() || 'THAY_GIA_TRI_CUA_BAN'
  const isCloudDomain = typeof window !== 'undefined' && window.location.hostname.includes('bebat-trongtrung')
  const redirectUriStr = isCloudDomain
    ? 'https://bebat-trongtrung.io.vn/api/v1/publishing/accounts/youtube/callback/'
    : 'http://localhost:8008/api/v1/publishing/accounts/youtube/callback/'
  const redirectUri = encodeURIComponent(redirectUriStr)
  const scope = encodeURIComponent('https://www.googleapis.com/auth/youtube.upload')
  const state = activeProfile.value?.id || ''
  return `https://accounts.google.com/o/oauth2/v2/auth?client_id=${clientId}&redirect_uri=${redirectUri}&response_type=code&scope=${scope}&access_type=offline&prompt=consent&state=${state}`
})

const openAccountSettingsModal = (platform: string = 'YOUTUBE') => {
  editAccount(platform)
}


const { activeProfile, workspaceVersion, fetchActiveProfile } = useBrandProfile()

const getWorkspaceId = () => {
  if (activeProfile.value?.id) return activeProfile.value.id
  if (process.client) return localStorage.getItem('active_workspace_id') || ''
  return ''
}

const getFetchHeaders = () => {
  const wId = getWorkspaceId()
  const headers: Record<string, string> = {}
  if (wId) headers['X-Workspace-Id'] = wId
  return headers
}

const tasksList = ref<any[]>([])
const isLoadingTasks = ref(false)
const renderedVideos = ref<any[]>([])
const coverBusy = ref(false)
const selectedRendered = computed(() => renderedVideos.value.find((v: any) => v.id === selectedVideoId.value) || null)

const regenerateCover = async () => {
  if (!selectedVideoId.value) return
  coverBusy.value = true
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/rendered/${selectedVideoId.value}/generate-cover/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined,
      body: {}
    })
    const v = renderedVideos.value.find((x: any) => x.id === selectedVideoId.value)
    if (v && res?.cover_url) v.cover_url = res.cover_url + '?t=' + Date.now()
  } catch (err: any) {
    alert('Không tạo được ảnh bìa: ' + (err?.data?.error || err?.message))
  } finally {
    coverBusy.value = false
  }
}
const shopProducts = ref<any[]>([])

const showPublishModal = ref(false)
const selectedVideoId = ref('')
const selectedPlatforms = ref(['TIKTOK', 'SHOPEE', 'FACEBOOK', 'YOUTUBE'])
const attachTiktokCart = ref(false)
const isSubmitting = ref(false)
const isTestingPlatform = ref<string | null>(null)

const publishCaptionTab = ref<'tiktok' | 'shopee' | 'facebook' | 'youtube'>('tiktok')
const captionTikTok = ref('')
const captionShopee = ref('')
const captionFacebook = ref('')
const captionYouTube = ref('')
const captionEcommerce = ref('')
const captionSocial = ref('')

const selectedTiktokProductCode = ref('')
const selectedShopeeProductCode = ref('')

const tiktokProduct = ref({
  product_id: '',
  product_title: '',
  product_url: ''
})

const shopeeProduct = ref({
  product_id: '',
  product_title: '',
  product_url: ''
})

const platformOptions = [
  { key: 'TIKTOK', label: 'TikTok Video', icon: '🎵' },
  { key: 'SHOPEE', label: 'Shopee Video (Giỏ Hàng)', icon: '🧡' },
  { key: 'FACEBOOK', label: 'Facebook Reels Fanpage', icon: '💙' },
  { key: 'YOUTUBE', label: 'YouTube Shorts #Shorts', icon: '🔴' }
]

const selectOnlyFbAndYt = () => {
  selectedPlatforms.value = ['FACEBOOK', 'YOUTUBE']
}

const selectAllPlatforms = () => {
  selectedPlatforms.value = ['TIKTOK', 'SHOPEE', 'FACEBOOK', 'YOUTUBE']
}

const fetchShopProducts = async () => {
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/products/`, {
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined
    })
    shopProducts.value = res?.results || res || []
  } catch (err) {
    console.error('Lỗi tải danh mục sản phẩm của shop:', err)
  }
}

const fetchTasks = async () => {
  isLoadingTasks.value = true
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/`, {
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined
    })
    tasksList.value = res?.results || res || []
  } catch (err) {
    console.error('Lỗi tải lịch sử đăng:', err)
  } finally {
    isLoadingTasks.value = false
  }
}

const fetchRenderedVideos = async () => {
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/videos/rendered/`, {
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined
    })
    renderedVideos.value = res?.results || res || []
    if (renderedVideos.value.length > 0 && !selectedVideoId.value) {
      selectedVideoId.value = renderedVideos.value[0].id
    }
  } catch (err) {
    console.error('Lỗi tải danh sách video thành phẩm:', err)
  }
}

// Lấy hashtag phù hợp theo Shop
const getHashtagsForShop = () => {
  const profile = activeProfile.value
  if (profile?.default_hashtags?.trim()) return profile.default_hashtags.trim()
  const cleanName = (profile?.name || 'shop').toLowerCase().replace(/\s+/g, '')
  const niche = (profile?.niche || '').toLowerCase()
  if (niche.includes('thời trang') || niche.includes('váy')) {
    return `#${cleanName} #thoitrangnu #vayxinh #outfitdep #tiktokshop #shopeevideo`
  }
  if (niche.includes('gia dụng') || niche.includes('tiện ích')) {
    return `#${cleanName} #giadungthongminh #dogiadung #meovat #tiktokshop #shopeevideo`
  }
  if (niche.includes('thủy sản') || niche.includes('bạt') || niche.includes('nông nghiệp')) {
    return `#${cleanName} #bebatpvc #bebatnuoithuysan #nuoiluonkhongbun #tiktokshop`
  }
  return `#${cleanName} #review #tiktokshop #shopeevideo`
}

// Tạo mẫu Caption E-commerce (Không SĐT, không Hotline)
const buildEcommerceCaption = (vidTitle: string) => {
  const profile = activeProfile.value
  const cleanT = cleanTitle(vidTitle)
  const pName = tiktokProduct.value.product_title || profile?.default_product_title || profile?.main_products || 'sản phẩm'
  const usp = profile?.usp_highlights ? `👉 ${profile.usp_highlights}` : (profile?.slogan ? `👉 ${profile.slogan}` : '')
  const cta = profile?.default_cta
    ? `🛒 ${profile.default_cta}`
    : '🛒 Bà con / các bác nhấp ngay tay vào giỏ hàng màu vàng ở góc dưới video hoặc giỏ hàng Shopee bên dưới để đặt mua trực tiếp và nhận voucher freeship hôm nay nhé!'
  const hashtags = getHashtagsForShop()

  const parts = [
    `🎯 ${cleanT.toUpperCase()}`,
    usp,
    `📦 Sản phẩm: ${pName}`,
    cta,
    hashtags
  ].filter(Boolean)
  return parts.join('\n\n')
}

// Tạo mẫu Caption Social (Có SĐT, Hotline, Địa chỉ)
const buildSocialCaption = (vidTitle: string) => {
  const profile = activeProfile.value
  const cleanT = cleanTitle(vidTitle)
  const pName = tiktokProduct.value.product_title || profile?.default_product_title || profile?.main_products || 'sản phẩm'
  const usp = profile?.usp_highlights ? `👉 ${profile.usp_highlights}` : (profile?.slogan ? `👉 ${profile.slogan}` : '')
  const hotline = profile?.hotline ? `📞 Hotline/Zalo tư vấn trực tiếp: ${profile.hotline}` : ''
  const address = profile?.address ? `🏢 Địa chỉ kho: ${profile.address}` : ''
  const shopeeLink = profile?.shopee_shop_url?.trim() ? `🌐 Đặt mua Shopee: ${profile.shopee_shop_url.trim()}` : ''
  const tiktokLink = profile?.tiktok_shop_url?.trim() ? `🛒 Đặt mua TikTok Shop: ${profile.tiktok_shop_url.trim()}` : ''
  const website = profile?.website_or_shop_url?.trim() ? `🌐 Website: ${profile.website_or_shop_url.trim()}` : ''
  const cta = '👉 Nhắn tin cho Shop hoặc gọi Hotline/Zalo để được tư vấn kích thước và nhận báo giá ưu đãi tốt nhất!'
  const hashtags = `${getHashtagsForShop()} #facebookreels #youtubeshorts`

  const parts = [
    `🎯 ${cleanT.toUpperCase()}`,
    usp,
    `📦 Sản phẩm: ${pName}`,
    hotline,
    address,
    shopeeLink,
    tiktokLink,
    website,
    cta,
    hashtags
  ].filter(Boolean)
  return parts.join('\n\n')
}

const cleanTitle = (t: string) => {
  if (!t) return ''
  return t
    .replace(/^(\[[^\]]*\]\s*)+/, '')
    .replace(/\s*\(\s*\d+(?:\.\d+)?\s*s\s*\)/gi, '')
    .replace(/\s+/g, ' ')
    .trim()
}

const cleanPhoneFromCaption = (caption: string) => {
  if (!caption) return ''
  return caption
    .split('\n')
    .filter(line => {
      const lower = line.toLowerCase()
      if (lower.includes('hotline') || lower.includes('sđt') || lower.includes('sdt') || lower.includes('zalo') || lower.includes('liên hệ')) {
        return false
      }
      if (/(0\d{2,3}[.\s-]?\d{3}[.\s-]?\d{3,4})/.test(line)) {
        return false
      }
      return true
    })
    .join('\n')
    .trim()
}

const cleanChannelHashtags = (text: string, removeTags: string[]): string => {
  if (!text) return ''
  const lowerRemoves = removeTags.map(t => t.toLowerCase().replace(/^#/, ''))
  return text
    .split('\n')
    .map(line => {
      if (line.includes('#')) {
        const words = line.split(/\s+/)
        const filtered = words.filter(w => {
          if (!w.startsWith('#')) return true
          const tag = w.toLowerCase().replace(/^#/, '')
          return !lowerRemoves.includes(tag)
        })
        return filtered.join(' ')
      }
      return line
    })
    .join('\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
}

const updateCaptionsFromSelectedVideo = () => {
  const currentVid = renderedVideos.value.find(v => v.id === selectedVideoId.value)
  if (!currentVid) return

  const profileTtTags = activeProfile.value?.hashtags_tiktok?.trim() || '#tiktokshop #xuhuong'
  const profileSpTags = activeProfile.value?.hashtags_shopee?.trim() || '#shopeevideo #shopeecheck'
  const profileFbTags = activeProfile.value?.hashtags_facebook?.trim() || '#facebookreels #reelsvn'
  const profileYtTags = activeProfile.value?.hashtags_youtube?.trim() || '#shorts #youtubeshorts'

  // 1. TikTok Shop (Tuyệt đối không SĐT/Hotline, chỉ hashtag TikTok)
  if (currentVid.caption_tiktok && currentVid.caption_tiktok.trim()) {
    captionTikTok.value = currentVid.caption_tiktok.trim()
  } else if (currentVid.caption_ecommerce && currentVid.caption_ecommerce.trim()) {
    let cap = cleanChannelHashtags(currentVid.caption_ecommerce.trim(), ['facebookreels', 'youtubeshorts', 'shopeevideo', 'reelsvn'])
    if (!cap.toLowerCase().includes('#tiktokshop')) cap = `${cap} ${profileTtTags}`.trim()
    captionTikTok.value = cap
  } else if (currentVid.caption && currentVid.caption.trim()) {
    const cleaned = cleanPhoneFromCaption(currentVid.caption)
    let cap = cleanChannelHashtags(cleaned, ['facebookreels', 'youtubeshorts', 'shopeevideo', 'reelsvn'])
    if (!cap.toLowerCase().includes('#tiktokshop')) cap = `${cap} ${profileTtTags}`.trim()
    captionTikTok.value = cap
  } else {
    captionTikTok.value = cleanTitle(currentVid.title || '')
  }

  // 2. Shopee Video (Tuyệt đối không SĐT/Hotline, chỉ hashtag Shopee)
  if (currentVid.caption_shopee && currentVid.caption_shopee.trim()) {
    captionShopee.value = currentVid.caption_shopee.trim()
  } else if (currentVid.caption_ecommerce && currentVid.caption_ecommerce.trim()) {
    let cap = cleanChannelHashtags(currentVid.caption_ecommerce.trim(), ['facebookreels', 'youtubeshorts', 'tiktokshop', 'reelsvn'])
    if (!cap.toLowerCase().includes('#shopeevideo')) cap = `${cap} ${profileSpTags}`.trim()
    captionShopee.value = cap
  } else if (currentVid.caption && currentVid.caption.trim()) {
    let cap = cleanPhoneFromCaption(currentVid.caption)
    cap = cleanChannelHashtags(cap, ['facebookreels', 'youtubeshorts', 'tiktokshop', 'reelsvn'])
    if (!cap.toLowerCase().includes('#shopeevideo')) cap = `${cap} ${profileSpTags}`.trim()
    captionShopee.value = cap
  } else {
    captionShopee.value = cleanTitle(currentVid.title || '')
  }

  // 3. Facebook Reels (Đầy đủ Hotline/Zalo, Độc quyền hashtag Facebook Reels, TUYỆT ĐỐI KHÔNG dính #youtubeshorts)
  if (currentVid.caption_facebook && currentVid.caption_facebook.trim()) {
    captionFacebook.value = currentVid.caption_facebook.trim()
  } else {
    const baseCap = (currentVid.caption_social || currentVid.caption || cleanTitle(currentVid.title || '')).trim()
    let fbCap = cleanChannelHashtags(baseCap, ['youtubeshorts', 'shorts', 'shortsfeed', 'shopeevideo', 'tiktokshop'])
    if (!fbCap.toLowerCase().includes('#facebookreels')) fbCap = `${fbCap} ${profileFbTags}`.trim()
    captionFacebook.value = fbCap
  }

  // 4. YouTube Shorts (Đầy đủ Hotline/Zalo, Độc quyền hashtag YouTube Shorts, TUYỆT ĐỐI KHÔNG dính #facebookreels)
  if (currentVid.caption_youtube && currentVid.caption_youtube.trim()) {
    captionYouTube.value = currentVid.caption_youtube.trim()
  } else {
    const baseCap = (currentVid.caption_social || currentVid.caption || cleanTitle(currentVid.title || '')).trim()
    let ytCap = cleanChannelHashtags(baseCap, ['facebookreels', 'reelsvn', 'viralreels', 'shopeevideo', 'tiktokshop'])
    if (!ytCap.toLowerCase().includes('#shorts') && !ytCap.toLowerCase().includes('#youtubeshorts')) {
      ytCap = `${ytCap} ${profileYtTags}`.trim()
    }
    captionYouTube.value = ytCap
  }

  // Đồng bộ cho backward compatibility
  captionEcommerce.value = captionTikTok.value
  captionSocial.value = captionFacebook.value
}

const resetCaptionTab = (tab: 'tiktok' | 'shopee' | 'facebook' | 'youtube') => {
  const currentVid = renderedVideos.value.find(v => v.id === selectedVideoId.value)
  if (!currentVid) return

  const profileTtTags = activeProfile.value?.hashtags_tiktok?.trim() || '#tiktokshop #xuhuong'
  const profileSpTags = activeProfile.value?.hashtags_shopee?.trim() || '#shopeevideo #shopeecheck'
  const profileFbTags = activeProfile.value?.hashtags_facebook?.trim() || '#facebookreels #reelsvn'
  const profileYtTags = activeProfile.value?.hashtags_youtube?.trim() || '#shorts #youtubeshorts'

  if (tab === 'tiktok') {
    if (currentVid.caption_tiktok?.trim()) {
      captionTikTok.value = currentVid.caption_tiktok.trim()
    } else {
      const base = currentVid.caption_ecommerce || cleanPhoneFromCaption(currentVid.caption || '') || cleanTitle(currentVid.title || '')
      let cap = cleanChannelHashtags(base, ['facebookreels', 'youtubeshorts', 'shopeevideo', 'reelsvn'])
      if (!cap.toLowerCase().includes('#tiktokshop')) cap = `${cap} ${profileTtTags}`.trim()
      captionTikTok.value = cap
    }
  } else if (tab === 'shopee') {
    if (currentVid.caption_shopee?.trim()) {
      captionShopee.value = currentVid.caption_shopee.trim()
    } else {
      const base = currentVid.caption_ecommerce || cleanPhoneFromCaption(currentVid.caption || '') || cleanTitle(currentVid.title || '')
      let cap = cleanChannelHashtags(base, ['facebookreels', 'youtubeshorts', 'tiktokshop', 'reelsvn'])
      if (!cap.toLowerCase().includes('#shopeevideo')) cap = `${cap} ${profileSpTags}`.trim()
      captionShopee.value = cap
    }
  } else if (tab === 'facebook') {
    if (currentVid.caption_facebook?.trim()) {
      captionFacebook.value = currentVid.caption_facebook.trim()
    } else {
      const base = (currentVid.caption_social || currentVid.caption || cleanTitle(currentVid.title || '')).trim()
      let fbCap = cleanChannelHashtags(base, ['youtubeshorts', 'shorts', 'shortsfeed', 'shopeevideo', 'tiktokshop'])
      if (!fbCap.toLowerCase().includes('#facebookreels')) fbCap = `${fbCap} ${profileFbTags}`.trim()
      captionFacebook.value = fbCap
    }
  } else if (tab === 'youtube') {
    if (currentVid.caption_youtube?.trim()) {
      captionYouTube.value = currentVid.caption_youtube.trim()
    } else {
      const base = (currentVid.caption_social || currentVid.caption || cleanTitle(currentVid.title || '')).trim()
      let ytCap = cleanChannelHashtags(base, ['facebookreels', 'reelsvn', 'viralreels', 'shopeevideo', 'tiktokshop'])
      if (!ytCap.toLowerCase().includes('#shorts') && !ytCap.toLowerCase().includes('#youtubeshorts')) {
        ytCap = `${ytCap} ${profileYtTags}`.trim()
      }
      captionYouTube.value = ytCap
    }
  }
}

const resetCaptionEcommerce = () => {
  updateCaptionsFromSelectedVideo()
}

const resetCaptionSocial = () => {
  updateCaptionsFromSelectedVideo()
}

const onSelectedVideoChanged = () => {
  updateCaptionsFromSelectedVideo()
}

const selectedAccountConfigProductCode = ref('')

const onAccountConfigProductSelected = () => {
  const prod = shopProducts.value.find(p => p.code === selectedAccountConfigProductCode.value)
  if (prod) {
    accountForm.value.default_product_id = prod.code
    accountForm.value.default_product_title = prod.name
    if (!accountForm.value.extra_data) accountForm.value.extra_data = {}
    if (!accountForm.value.extra_data.allowed_products) accountForm.value.extra_data.allowed_products = []
    if (!accountForm.value.extra_data.allowed_products.includes(prod.code)) {
      accountForm.value.extra_data.allowed_products.push(prod.code)
    }
  }
}

const toggleSelectAllAccountProducts = () => {
  if (!accountForm.value.extra_data) accountForm.value.extra_data = {}
  const current = accountForm.value.extra_data.allowed_products || []
  if (current.length === shopProducts.value.length) {
    accountForm.value.extra_data.allowed_products = []
  } else {
    accountForm.value.extra_data.allowed_products = shopProducts.value.map(p => p.code)
  }
}

const toggleProductForAccount = (code: string) => {
  if (!accountForm.value.extra_data) accountForm.value.extra_data = {}
  const list = accountForm.value.extra_data.allowed_products || []
  const idx = list.indexOf(code)
  if (idx > -1) {
    list.splice(idx, 1)
  } else {
    list.push(code)
  }
  accountForm.value.extra_data.allowed_products = [...list]
}

const isAutoSyncProducts = ref(true)
const isFetchingFbPages = ref(false)
const fbDiscoveredPages = ref<any[]>([])
const fbUserInfo = ref<any>(null)

const syncTiktokToShopee = () => {
  shopeeProduct.value.product_id = tiktokProduct.value.product_id
  shopeeProduct.value.product_title = tiktokProduct.value.product_title
  shopeeProduct.value.product_url = tiktokProduct.value.product_url || activeProfile.value?.shopee_shop_url || ''
  selectedShopeeProductCode.value = selectedTiktokProductCode.value
}

const syncShopeeToTiktok = () => {
  tiktokProduct.value.product_id = shopeeProduct.value.product_id
  tiktokProduct.value.product_title = shopeeProduct.value.product_title
  tiktokProduct.value.product_url = shopeeProduct.value.product_url || ''
  selectedTiktokProductCode.value = selectedShopeeProductCode.value
}

const syncBothChannels = () => {
  if (selectedTiktokProductCode.value) {
    syncTiktokToShopee()
  } else if (selectedShopeeProductCode.value) {
    syncShopeeToTiktok()
  } else if (shopProducts.value.length > 0) {
    const first = shopProducts.value[0]
    selectedTiktokProductCode.value = first.code
    selectedShopeeProductCode.value = first.code
    tiktokProduct.value.product_id = first.code
    tiktokProduct.value.product_title = first.name
    shopeeProduct.value.product_id = first.code
    shopeeProduct.value.product_title = first.name
  }
  resetCaptionEcommerce()
  alert('🔄 Đã đồng bộ sản phẩm gắn giỏ hàng giữa TikTok Shop & Shopee Video!')
}

const scanFacebookPages = async () => {
  if (!accountForm.value.access_token) {
    alert('Vui lòng dán Access Token vào ô bên trên trước khi quét!')
    return
  }
  isFetchingFbPages.value = true
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/accounts/fetch-facebook-pages/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      body: { token: accountForm.value.access_token }
    })
    if (res.success) {
      fbDiscoveredPages.value = res.pages || []
      fbUserInfo.value = res.user_info || null
      if (res.pages.length === 0) {
        alert('Không tìm thấy Fanpage nào dưới quyền của tài khoản này. Vui lòng kiểm tra lại quyền trong Meta Graph API Explorer.')
      } else {
        alert(`🎉 Quét thành công! Tìm thấy ${res.pages.length} Fanpage. Vui lòng click chọn Fanpage mong muốn bên dưới.`)
      }
    }
  } catch (err: any) {
    const msg = err.data?.error || err.data?.message || err.message
    alert(`⚠️ Lỗi quét Fanpage: ${msg}`)
  } finally {
    isFetchingFbPages.value = false
  }
}

const selectFacebookPage = (p: any) => {
  accountForm.value.account_id = p.id
  accountForm.value.name = `Fanpage ${p.name}`
  if (p.access_token) {
    accountForm.value.access_token = p.access_token
  }
  alert(`✅ Đã chọn Fanpage: "${p.name}" (ID: ${p.id})!\nBấm "Lưu Cấu Hình" rồi bấm "Test Kết Nối" nhé.`)
}

const isSyncingProductsToChannels = ref(false)
const syncShopProductsToBothChannels = async () => {
  isSyncingProductsToChannels.value = true
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/accounts/sync-products/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined,
      body: {
        product_id: activeProfile.value?.default_product_id || (activeProfile.value?.name ? 'SP_' + activeProfile.value.name.toUpperCase().replace(/\s+/g, '_').slice(0, 15) : 'SP_DEFAULT'),
        product_title: activeProfile.value?.default_product_title || activeProfile.value?.main_products || activeProfile.value?.name || 'Sản phẩm chủ lực'
      }
    })
    alert(`🎉 ${res?.message || 'Đã đồng bộ sản phẩm từ Cấu Hình Shop vào TikTok & Shopee thành công!'}`)
    await fetchAccounts()
  } catch (err: any) {
    const msg = err.data?.error || err.data?.message || err.message
    alert(`⚠️ Lỗi: ${msg}`)
  } finally {
    isSyncingProductsToChannels.value = false
  }
}

const openQuickPublishModal = async () => {
  await fetchRenderedVideos()

  const profile = activeProfile.value

  // Khởi tạo sản phẩm TikTok Shop trực tiếp từ Cấu Hình Shop
  tiktokProduct.value = {
    product_id: profile?.default_product_id || 'SP_DEFAULT',
    product_title: profile?.default_product_title || `Sản phẩm ${profile?.name || 'Shop'}`,
    product_url: profile?.tiktok_shop_url || ''
  }

  // Khởi tạo sản phẩm Shopee Video trực tiếp từ Cấu Hình Shop
  shopeeProduct.value = {
    product_id: profile?.default_shopee_product_id || profile?.default_product_id || 'SP_SHOPEE_01',
    product_title: profile?.default_shopee_product_title || profile?.default_product_title || `Sản phẩm ${profile?.name || 'Shop'}`,
    product_url: profile?.shopee_shop_url || ''
  }

  updateCaptionsFromSelectedVideo()
  publishCaptionTab.value = 'tiktok'
  initScheduleDefaults()

  showPublishModal.value = true
  applyDefaultPublishMode()
}

const publishMode = ref<'now' | 'schedule' | 'slots'>('now')
const nextSlotInfo = ref<{ slots: string[]; next_slot: string | null; next_slot_label: string | null }>({ slots: [], next_slot: null, next_slot_label: null })

const loadNextSlot = async () => {
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/next-slot/`, {
      headers: getFetchHeaders(),
      params: { ...(wId ? { profile_id: wId } : {}), platforms: (selectedPlatforms.value || []).join(',') }
    })
    nextSlotInfo.value = { slots: res?.slots || [], next_slot: res?.next_slot || null, next_slot_label: res?.next_slot_label || null }
  } catch {
    nextSlotInfo.value = { slots: [], next_slot: null, next_slot_label: null }
  }
}

watch(() => [...(selectedPlatforms.value || [])], () => {
  if (publishMode.value === 'slots') loadNextSlot()
})

const setSlotsMode = async () => {
  publishMode.value = 'slots'
  await loadNextSlot()
}

// Mặc định chọn "Đăng Theo Khung Giờ" khi shop đã cấu hình khung giờ; chưa có thì dùng "Đăng Ngay"
const applyDefaultPublishMode = async () => {
  publishMode.value = 'now'
  await loadNextSlot()
  publishMode.value = nextSlotInfo.value.slots.length ? 'slots' : 'now'
}
const selectedScheduleDate = ref('')
const selectedScheduleTime = ref('19:30')

const padZero = (n: number) => String(n).padStart(2, '0')

// Dải 7 ngày trong tuần tới (1 chạm chọn nhanh cho cả tuần)
const weekDayOptions = computed(() => {
  const options = []
  const shortDays = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7']
  const dayNames = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy']
  
  for (let i = 0; i < 7; i++) {
    const d = new Date()
    d.setDate(d.getDate() + i)
    const dateStr = `${d.getFullYear()}-${padZero(d.getMonth() + 1)}-${padZero(d.getDate())}`
    const shortLabel = i === 0 ? 'Hôm Nay' : (i === 1 ? 'Ngày Mai' : shortDays[d.getDay()])
    const dateFormatted = `${padZero(d.getDate())}/${padZero(d.getMonth() + 1)}`
    
    options.push({
      offset: i,
      dateStr,
      shortLabel,
      dateFormatted,
      dayName: dayNames[d.getDay()]
    })
  }
  return options
})

const isScheduleToday = computed(() => {
  const now = new Date()
  const todayStr = `${now.getFullYear()}-${padZero(now.getMonth() + 1)}-${padZero(now.getDate())}`
  return selectedScheduleDate.value === todayStr
})

const isScheduleTomorrow = computed(() => {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  const tomorrowStr = `${d.getFullYear()}-${padZero(d.getMonth() + 1)}-${padZero(d.getDate())}`
  return selectedScheduleDate.value === tomorrowStr
})

const isScheduleDayAfter = computed(() => {
  const d = new Date()
  d.setDate(d.getDate() + 2)
  const dayAfterStr = `${d.getFullYear()}-${padZero(d.getMonth() + 1)}-${padZero(d.getDate())}`
  return selectedScheduleDate.value === dayAfterStr
})

const formattedSchedulePreview = computed(() => {
  if (!selectedScheduleDate.value || !selectedScheduleTime.value) return ''
  try {
    const [y, m, d] = selectedScheduleDate.value.split('-').map(Number)
    const [hh, mm] = selectedScheduleTime.value.split(':').map(Number)
    const dt = new Date(y, m - 1, d, hh, mm)
    const dayNames = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy']
    const dayName = dayNames[dt.getDay()]
    return `${padZero(hh)}:${padZero(mm)} - ${dayName}, ngày ${padZero(d)}/${padZero(m)}/${y}`
  } catch {
    return `${selectedScheduleTime.value} ngày ${selectedScheduleDate.value}`
  }
})

const initScheduleDefaults = () => {
  const now = new Date()
  const curHour = now.getHours()
  const curMin = now.getMinutes()
  
  const targetDate = new Date(now)
  let targetTime = '19:30'
  
  if (curHour > 20 || (curHour === 20 && curMin >= 30)) {
    targetDate.setDate(targetDate.getDate() + 1)
    targetTime = '11:30'
  } else if (curHour < 11 || (curHour === 11 && curMin < 30)) {
    targetTime = '11:30'
  } else if (curHour < 19 || (curHour === 19 && curMin < 30)) {
    targetTime = '19:30'
  } else {
    targetTime = '20:30'
  }
  
  selectedScheduleDate.value = `${targetDate.getFullYear()}-${padZero(targetDate.getMonth() + 1)}-${padZero(targetDate.getDate())}`
  selectedScheduleTime.value = targetTime
}

const setScheduleMode = () => {
  publishMode.value = 'schedule'
  if (!selectedScheduleDate.value) {
    initScheduleDefaults()
  }
}

const setScheduleQuickDate = (offsetDays: number) => {
  const d = new Date()
  d.setDate(d.getDate() + offsetDays)
  selectedScheduleDate.value = `${d.getFullYear()}-${padZero(d.getMonth() + 1)}-${padZero(d.getDate())}`
}

const setScheduleQuickTime = (timeStr: string) => {
  selectedScheduleTime.value = timeStr
}

const trimTo150 = (tab: 'tiktok' | 'shopee') => {
  const target = tab === 'tiktok' ? captionTikTok : captionShopee
  let text = target.value.trim()
  if (text.length <= 150) return

  const parts = text.split(/\s+/)
  const tags = parts.filter(p => p.startsWith('#'))
  const words = parts.filter(p => !p.startsWith('#'))
  
  const allTagsStr = tags.join(' ')
  // Dành tối đa ký tự còn lại cho câu mở đầu
  const maxBodyLen = 150 - allTagsStr.length - 1
  if (maxBodyLen <= 10) {
    alert('Hashtags đã chiếm gần hết 150 ký tự, bạn vui lòng tự điều chỉnh câu mở đầu hoặc bớt tag theo ý muốn!')
    return
  }

  let body = words.join(' ').trim().replace(/[.…]*$/, '')
  if (body.length > maxBodyLen) {
    const trimmedWords: string[] = []
    let curLen = 0
    for (const w of words) {
      if ((curLen + 1 + w.length) <= (maxBodyLen - 1)) {
        trimmedWords.push(w)
        curLen += 1 + w.length
      } else {
        break
      }
    }
    body = trimmedWords.join(' ').trim()
    if (!body.endsWith('!') && !body.endsWith('.')) {
      body += '!'
    }
  }

  // BẢO TOÀN 100% HASHTAGS CỦA SHOP (KHÔNG TỰ Ý BỎ BỚT TAG NÀO)
  target.value = `${body} ${allTagsStr}`.trim()
}

const isGeneratingAiCaptions = ref(false)
const generatingCaptionChannel = ref<string | null>(null)

const generateAiCaptionForChannel = async (channel: 'tiktok' | 'shopee' | 'facebook' | 'youtube') => {
  if (!selectedVideoId.value) {
    alert('Vui lòng chọn 1 video trước khi nhờ AI viết Caption!')
    return
  }
  generatingCaptionChannel.value = channel
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/generate-captions/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined,
      body: { video_id: selectedVideoId.value, channel }
    })
    if (res?.captions) {
      if (channel === 'tiktok' && res.captions.tiktok) captionTikTok.value = res.captions.tiktok
      if (channel === 'shopee' && res.captions.shopee) captionShopee.value = res.captions.shopee
      if (channel === 'facebook' && res.captions.facebook) captionFacebook.value = res.captions.facebook
      if (channel === 'youtube' && res.captions.youtube) captionYouTube.value = res.captions.youtube
      captionEcommerce.value = captionTikTok.value
      captionSocial.value = captionFacebook.value
    }
  } catch (err: any) {
    alert('Lỗi sinh caption: ' + (err.data?.error || err.message))
  } finally {
    generatingCaptionChannel.value = null
  }
}

const generateAiCaptionsForCurrentVideo = async () => {
  if (!selectedVideoId.value) {
    alert('Vui lòng chọn 1 video trước khi nhờ AI viết Caption!')
    return
  }
  isGeneratingAiCaptions.value = true
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/generate-captions/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined,
      body: { video_id: selectedVideoId.value }
    })
    if (res?.captions) {
      captionTikTok.value = res.captions.tiktok || ''
      captionShopee.value = res.captions.shopee || ''
      captionFacebook.value = res.captions.facebook || ''
      captionYouTube.value = res.captions.youtube || ''
      captionEcommerce.value = captionTikTok.value
      captionSocial.value = captionFacebook.value
      alert('🎉 ' + (res.message || 'AI đã viết xong 4 Caption chuẩn SEO cho 4 kênh!'))
    }
  } catch (err: any) {
    alert('Lỗi sinh caption: ' + (err.data?.error || err.message))
  } finally {
    isGeneratingAiCaptions.value = false
  }
}

const triggerTaskNow = async (task: any) => {
  if (confirm(`Bạn có muốn xuất bản ngay lập tức bài đăng "${task.title}" không?`)) {
    try {
      const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/publish-now/`, {
        method: 'POST',
        headers: getFetchHeaders()
      })
      alert(`🎉 ${res?.message || 'Đã kích hoạt đăng bài thành công!'}`)
      await fetchTasks()
    } catch (err: any) {
      alert('Lỗi: ' + (err.data?.error || err.message))
    }
  }
}

const cancelTaskSchedule = async (task: any) => {
  if (confirm(`Bạn có chắc muốn hủy lịch hẹn giờ của bài "${task.title}" không?`)) {
    try {
      const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/cancel-schedule/`, {
        method: 'POST',
        headers: getFetchHeaders()
      })
      alert(`✅ ${res?.message || 'Đã hủy lịch đăng thành công!'}`)
      await fetchTasks()
    } catch (err: any) {
      alert('Lỗi: ' + (err.data?.error || err.message))
    }
  }
}

const deleteTask = async (task: any) => {
  if (!confirm(`Bạn có chắc muốn xóa nhiệm vụ "${cleanTitle(task.title)}" khỏi danh sách không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/publishing/tasks/${task.id}/`, {
      method: 'DELETE',
      headers: getFetchHeaders()
    })
    tasksList.value = tasksList.value.filter(t => t.id !== task.id)
  } catch (err: any) {
    alert('Lỗi khi xóa nhiệm vụ: ' + (err.data?.error || err.message))
  }
}

const retryTaskPlatform = async (task: any, platform: string) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/retry/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      body: { platform }
    })
    alert(`🚀 ${res?.message || 'Đã kích hoạt thử lại trong nền!'}`)
    await fetchTasks()
  } catch (err: any) {
    alert('Lỗi thử lại: ' + (err.data?.error || err.message))
  }
}

const failedYoutubeTasks = computed(() => {
  return tasksList.value.filter(t => {
    const yt = t.platform_results?.YOUTUBE
    return yt && yt.success === false && yt.error
  })
})

const failedYoutubeTasksCount = computed(() => failedYoutubeTasks.value.length)

const retryingBulkYoutube = ref(false)
const retryAllFailedYoutubeTasks = async () => {
  if (failedYoutubeTasksCount.value === 0) return
  if (!confirm(`🚀 Bạn có chắc muốn kích hoạt đăng lại ${failedYoutubeTasksCount.value} video lên YouTube Shorts trong nền không?`)) return

  retryingBulkYoutube.value = true
  try {
    for (const t of failedYoutubeTasks.value) {
      await $fetch(`${apiBase}/api/v1/publishing/tasks/${t.id}/retry/`, {
        method: 'POST',
        headers: getFetchHeaders(),
        body: { platform: 'YOUTUBE' }
      }).catch(e => console.warn('Retry error task:', t.id, e))
    }
    alert(`🎉 Đã kích hoạt chạy lại cả ${failedYoutubeTasksCount.value} video YouTube Shorts!`)
    await fetchTasks()
  } catch (err: any) {
    alert('Lỗi kích hoạt đăng lại hàng loạt: ' + (err.data?.error || err.message))
  } finally {
    retryingBulkYoutube.value = false
  }
}

const submitPublishNow = async () => {
  if (isSubmitting.value) return // 🛡️ Anti-duplicate guard

  if (!selectedVideoId.value) {
    alert('Vui lòng chọn 1 video để đăng!')
    return
  }
  if (!selectedPlatforms.value || selectedPlatforms.value.length === 0) {
    alert('Vui lòng chọn ít nhất 1 nền tảng phân phối!')
    return
  }

  // Không tự động cắt tỉa hashtag hay câu từ - bảo toàn 100% nội dung người dùng duyệt

  let scheduledIso: string | null = null
  if (publishMode.value === 'schedule') {
    if (!selectedScheduleDate.value || !selectedScheduleTime.value) {
      alert('Vui lòng chọn ngày và giờ hẹn đăng video lên nền tảng!')
      return
    }
    const [y, m, d] = selectedScheduleDate.value.split('-').map(Number)
    const [hh, mm] = selectedScheduleTime.value.split(':').map(Number)
    const chosen = new Date(y, m - 1, d, hh, mm)
    if (chosen <= new Date()) {
      alert('Thời gian hẹn giờ đăng bài phải ở tương lai!')
      return
    }
    scheduledIso = chosen.toISOString()
  }

  isSubmitting.value = true
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/publish-now/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined,
      body: {
        video_id: selectedVideoId.value,
        platforms: selectedPlatforms.value,
        caption_tiktok: captionTikTok.value.trim(),
        caption_shopee: captionShopee.value.trim(),
        caption_facebook: captionFacebook.value.trim(),
        caption_youtube: captionYouTube.value.trim(),
        caption_ecommerce: captionTikTok.value.trim(),
        caption_social: captionFacebook.value.trim(),
        tiktok_product: attachTiktokCart.value ? tiktokProduct.value : { product_id: '', product_title: '', product_url: '', no_cart: true },
        shopee_product: shopeeProduct.value,
        attached_product: attachTiktokCart.value ? tiktokProduct.value : { product_id: '', product_title: '', product_url: '', no_cart: true },
        attach_tiktok_cart: attachTiktokCart.value,
        scheduled_at: scheduledIso,
        schedule_mode: publishMode.value === 'slots' ? 'auto_slot' : undefined
      }
    })

    alert(`🎉 ${res?.message || 'Đã gửi yêu cầu xuất bản video thành công!'}`)
    showPublishModal.value = false
    await fetchTasks()
  } catch (err: any) {
    alert('Lỗi đăng video: ' + (err.data?.error || err.message))
  } finally {
    isSubmitting.value = false
  }
}

const accountsList = ref<any[]>([])
const accountsSummary = ref<any[]>([])
const showAccountModal = ref(false)
const isSavingAccount = ref(false)
const accountForm = ref<any>({
  id: '',
  platform: '',
  platform_display: '',
  name: '',
  account_id: '',
  default_product_id: '',
  default_product_title: '',
  access_token: '',
  refresh_token: '',
  api_key: '',
  api_secret: '',
  auto_publish_enabled: true
})

const getAccountInfo = (platform: string) => {
  return accountsSummary.value.find(a => a.platform === platform) || accountsList.value.find(a => a.platform === platform)
}

const fetchAccounts = async () => {
  try {
    const wId = getWorkspaceId()
    const [listRes, summaryRes] = await Promise.all([
      $fetch<any>(`${apiBase}/api/v1/publishing/accounts/`, {
        headers: getFetchHeaders(),
        params: wId ? { profile_id: wId } : undefined
      }),
      $fetch<any>(`${apiBase}/api/v1/publishing/accounts/summary/`, {
        headers: getFetchHeaders(),
        params: wId ? { profile_id: wId } : undefined
      })
    ])
    accountsList.value = listRes?.results || listRes || []
    accountsSummary.value = summaryRes || []
  } catch (err) {
    console.error('Lỗi tải danh sách tài khoản kênh:', err)
  }
}

const editAccount = async (platform: string) => {
  const acc = accountsList.value.find(a => a.platform === platform) || accountsSummary.value.find(a => a.platform === platform)
  if (acc) {
    accountForm.value = {
      ...acc,
      access_token: acc.access_token || '',
      refresh_token: acc.refresh_token || '',
      api_secret: acc.api_secret || ''
    }
  } else {
    accountForm.value = {
      id: '',
      platform,
      platform_display: platform,
      name: `Kênh ${platform}`,
      account_id: '',
      default_product_id: platform === 'SHOPEE' ? (activeProfile.value?.default_shopee_product_id || activeProfile.value?.default_product_id || '') : (activeProfile.value?.default_product_id || ''),
      default_product_title: platform === 'SHOPEE' ? (activeProfile.value?.default_shopee_product_title || activeProfile.value?.default_product_title || '') : (activeProfile.value?.default_product_title || ''),
      access_token: '',
      refresh_token: '',
      api_key: '',
      api_secret: '',
      auto_publish_enabled: true
    }
  }
  showAccountModal.value = true
}

const testAccountDirectly = async (platform: string) => {
  const acc = getAccountInfo(platform)
  if (!acc || !acc.id) {
    alert('Chưa tìm thấy cấu hình tài khoản cho kênh này!')
    return
  }
  isTestingPlatform.value = platform
  try {
    const wId = getWorkspaceId()
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/accounts/${acc.id}/test-connection/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined
    })
    if (res.success) {
      alert(`✅ Kết nối thành công tới ${res.name || acc.account_name}!\nChi tiết: ${res.message}`)
    } else {
      alert(`ℹ️ Thông báo kết nối:\n${res.message || res.error || 'Chưa kết nối được.'}`)
    }
    await refreshData()
  } catch (err: any) {
    const msg = err.data?.message || err.data?.error || err.message
    alert(`⚠️ Thông báo: ${msg}`)
  } finally {
    isTestingPlatform.value = null
  }
}

const testCurrentFormConnection = async () => {
  if (accountForm.value.id) {
    await testAccountDirectly(accountForm.value.platform)
  }
}

const saveAccountConfig = async () => {
  isSavingAccount.value = true
  try {
    const payload: any = { ...accountForm.value }
    if (!payload.access_token) delete payload.access_token
    if (!payload.refresh_token) delete payload.refresh_token
    if (!payload.api_secret) delete payload.api_secret

    const wId = getWorkspaceId()
    const fetchOpts = {
      headers: getFetchHeaders(),
      params: wId ? { profile_id: wId } : undefined
    }

    if (accountForm.value.id) {
      await $fetch(`${apiBase}/api/v1/publishing/accounts/${accountForm.value.id}/`, {
        method: 'PATCH',
        body: payload,
        ...fetchOpts
      })
    } else {
      await $fetch(`${apiBase}/api/v1/publishing/accounts/`, {
        method: 'POST',
        body: payload,
        ...fetchOpts
      })
    }
    alert(`✅ Đã lưu cấu hình kênh ${accountForm.value.name} thành công!`)
    showAccountModal.value = false
    await fetchAccounts()
  } catch (err: any) {
    alert('Lỗi lưu cài đặt kênh: ' + (err.data?.error || err.message))
  } finally {
    isSavingAccount.value = false
  }
}

const formatTime = (isoString?: string) => {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) + ' ' + d.toLocaleDateString('vi-VN')
}

const refreshData = async () => {
  await Promise.all([
    fetchTasks(),
    fetchAccounts()
  ])
}

watch(workspaceVersion, async () => {
  await refreshData()
})

watch(() => activeProfile.value?.id, async (newId, oldId) => {
  if (newId && newId !== oldId) {
    await refreshData()
  }
})

onMounted(async () => {
  if (!activeProfile.value) {
    await fetchActiveProfile()
  }
  await refreshData()
  if (route.query.youtube_connected) {
    alert("🎉 Kết Nối Thành Công! Kênh YouTube Shorts đã được liên kết trực tiếp với Google API v3 và sẵn sàng đăng video!")
  }
  if (route.query.tiktok_connected) {
    alert("🎉 Kết Nối Thành Công! Kênh TikTok Shop đã được liên kết trực tiếp với TikTok API và sẵn sàng đăng video + gắn giỏ hàng!")
  }
  if (route.query.video_id) {
    await fetchRenderedVideos()
    selectedVideoId.value = String(route.query.video_id)
    await openQuickPublishModal()
  }
})
</script>
