<template>
  <div class="min-h-screen bg-slate-900 text-slate-100 flex font-sans">
    <!-- SIDEBAR -->
    <aside class="w-64 bg-slate-950 border-r border-slate-800 flex flex-col justify-between shrink-0">
      <div>
        <!-- BRAND & APP ICON (TIKTOK DEVELOPER COMPLIANT) -->
        <div class="p-5 border-b border-slate-800 flex items-center space-x-3">
          <img
            src="/icon.png"
            class="w-10 h-10 rounded-xl object-cover shadow-lg border border-emerald-500/30"
            alt="Bebat Studio Logo"
          />
          <div class="min-w-0">
            <h1 class="font-extrabold text-sm leading-tight tracking-tight text-white uppercase truncate max-w-[140px]">
              {{ activeProfile?.name || 'BEBAT STUDIO' }}
            </h1>
            <p class="text-[11px] text-emerald-400 font-semibold tracking-wide truncate max-w-[140px]">
              {{ activeProfile?.niche || 'VIDEO AUTOMATION SAAS' }}
            </p>
          </div>
        </div>

        <!-- NAVIGATION -->
        <nav class="p-3 space-y-1 text-sm font-medium">
          <NuxtLink
            to="/"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <LayoutDashboard class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Bảng Điều Khiển</span>
          </NuxtLink>

          <NuxtLink
            to="/factory"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/factory' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <Scissors class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Xưởng Cắt Trộn Video</span>
          </NuxtLink>

          <NuxtLink
            to="/ai-studio"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all text-slate-400 hover:text-slate-200 hover:bg-slate-900"
          >
            <Clapperboard class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Tạo Video Bằng AI</span>
          </NuxtLink>

          <NuxtLink
            to="/tasks"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/tasks' ? 'bg-purple-500/10 text-purple-400 font-semibold border border-purple-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <ListChecks class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Quản Lý Tác Vụ</span>
          </NuxtLink>

          <NuxtLink
            to="/footage"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/footage' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <FolderOpen class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Kho Video Đã Cook</span>
          </NuxtLink>

          <NuxtLink
            to="/orders"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/orders' ? 'bg-orange-500/10 text-orange-400 font-semibold border border-orange-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <ReceiptText class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Đơn Hàng & Lãi Lỗ</span>
          </NuxtLink>

          <NuxtLink
            to="/channels"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/channels' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <Send class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Đăng Đa Kênh & Giỏ Hàng</span>
          </NuxtLink>

          <NuxtLink
            to="/profiles"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/profiles' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <Store class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
            <span>Thương Hiệu & Ngành Hàng</span>
          </NuxtLink>

          <div class="pt-4 mt-4 border-t border-slate-800/80">
            <span class="px-3 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Cài Đặt</span>
            <NuxtLink
              to="/profiles"
              class="flex items-center justify-between px-3.5 py-2.5 mt-2 rounded-xl text-emerald-400 hover:text-emerald-300 hover:bg-emerald-500/10 border border-emerald-500/20 transition-all font-semibold"
            >
              <div class="flex items-center">
                <Store class="mr-3 h-[18px] w-[18px] shrink-0" :stroke-width="1.75" />
                <span>Cấu Hình Shop</span>
              </div>
              <span class="text-[10px] bg-emerald-500/20 px-1.5 py-0.5 rounded text-emerald-300">Đa Ngành</span>
            </NuxtLink>
          </div>
        </nav>
      </div>

      <!-- FOOTER STATUS -->
      <div class="p-4 border-t border-slate-800/80 text-xs space-y-2 text-slate-400">
        <div class="flex items-center justify-between">
          <span class="flex items-center">
            <span class="w-2 h-2 rounded-full bg-emerald-500 mr-2 animate-pulse"></span>
            SQLite3 Database
          </span>
          <span class="text-[10px] font-mono text-emerald-400">100% Local</span>
        </div>
        <div class="flex items-center justify-between">
          <span class="flex items-center truncate max-w-[150px]" :title="aiConfig.ai_base_url ? `Endpoint: ${aiConfig.ai_base_url}` : 'Google Gemini Direct SDK'">
            <span class="w-2 h-2 rounded-full mr-2 shrink-0" :class="aiConfig.is_configured ? 'bg-cyan-400 animate-pulse' : 'bg-amber-400'"></span>
            <span class="truncate font-mono text-[11px]">{{ aiConfig.gemini_model || 'Gemini AI' }}</span>
          </span>
          <button @click="openAiModal" class="text-[10px] font-mono hover:underline cursor-pointer" :class="aiConfig.is_configured ? 'text-cyan-400' : 'text-amber-400 font-bold'">
            {{ aiConfig.is_configured ? (aiConfig.ai_base_url ? 'Custom URL' : 'Sẵn sàng') : 'Cần Key' }}
          </button>
        </div>
        <div class="pt-2 text-[11px] text-slate-500 border-t border-slate-800/50 truncate">
          Shop: {{ activeProfile?.name || 'Hệ Thống Shop' }}
        </div>
        <!-- LEGAL / COMPLIANCE LINKS (TIKTOK DEVELOPER REQUIREMENT) -->
        <div class="pt-2 text-[10px] text-slate-500 border-t border-slate-800/50 flex flex-wrap gap-x-2 gap-y-1">
          <NuxtLink to="/privacy" class="hover:text-emerald-400 transition-colors">Privacy</NuxtLink>
          <span>•</span>
          <NuxtLink to="/terms" class="hover:text-emerald-400 transition-colors">Terms</NuxtLink>
          <span>•</span>
          <NuxtLink to="/data-deletion" class="hover:text-emerald-400 transition-colors">Data Deletion</NuxtLink>
        </div>
      </div>
    </aside>

    <!-- CONTENT WRAPPER -->
    <div class="flex-1 flex flex-col min-w-0 overflow-hidden">
      <!-- HEADER -->
      <header class="h-16 bg-slate-950/80 backdrop-blur border-b border-slate-800 flex items-center justify-between px-8 z-30 shrink-0 relative">
        <div class="flex items-center space-x-3">
          <!-- WORKSPACE / SHOP SWITCHER DROPDOWN -->
          <div class="relative" ref="dropdownRef">
            <button
              @click="isDropdownOpen = !isDropdownOpen"
              class="flex items-center space-x-2.5 px-3 py-1.5 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700/80 hover:border-emerald-500/50 transition-all cursor-pointer group shadow-sm"
              title="Nhấn để đổi Môi trường / Shop ngay"
            >
              <span class="text-base">
                {{ activeProfile?.niche?.includes('Thời trang') ? '👗' : (activeProfile?.niche?.includes('Gia dụng') ? '🍳' : (activeProfile?.niche?.includes('Mỹ phẩm') ? '💄' : '🏪')) }}
              </span>
              <div class="text-left">
                <div class="flex items-center space-x-1.5">
                  <span class="block text-[11px] font-bold text-white group-hover:text-emerald-400 transition-colors truncate max-w-[150px]">
                    {{ activeProfile?.name || 'Chọn Shop / Môi trường' }}
                  </span>
                  <span class="text-[9px] px-1.5 py-0.2 rounded bg-emerald-500/20 text-emerald-300 font-mono">Đang Chọn</span>
                </div>
                <span class="block text-[9px] text-emerald-400 font-mono truncate max-w-[150px]">
                  {{ activeProfile?.niche || 'Đa ngành hàng' }}
                </span>
              </div>
              <span class="text-xs text-slate-500 group-hover:text-slate-300 ml-1 transition-transform" :class="{ 'rotate-180': isDropdownOpen }">▼</span>
            </button>

            <!-- DROPDOWN MENU -->
            <div
              v-if="isDropdownOpen"
              class="absolute left-0 mt-2 w-72 bg-slate-900/95 backdrop-blur-xl border border-slate-700 rounded-2xl shadow-2xl py-2 z-50 animate-in fade-in slide-in-from-top-2 duration-150"
            >
              <div class="px-3.5 py-2 border-b border-slate-800 flex items-center justify-between">
                <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Chuyển Đổi Môi Trường (Shop)</span>
                <span class="text-[10px] text-emerald-400 font-semibold">{{ profilesList.length }} Shop</span>
              </div>

              <!-- LIST SHOPS -->
              <div class="max-h-60 overflow-y-auto py-1">
                <button
                  v-for="prof in profilesList"
                  :key="prof.id"
                  @click="handleSelectShop(prof)"
                  class="w-full text-left px-3.5 py-2.5 flex items-center justify-between hover:bg-slate-800/80 transition-colors cursor-pointer group"
                  :class="activeProfile?.id === prof.id ? 'bg-emerald-500/10' : ''"
                >
                  <div class="flex items-center space-x-2.5 min-w-0">
                    <span class="text-base shrink-0">
                      {{ prof.niche?.includes('Thời trang') ? '👗' : (prof.niche?.includes('Gia dụng') ? '🍳' : (prof.niche?.includes('Mỹ phẩm') ? '💄' : '🏪')) }}
                    </span>
                    <div class="min-w-0">
                      <div class="text-xs font-semibold text-slate-200 group-hover:text-white truncate">
                        {{ prof.name }}
                      </div>
                      <div class="text-[10px] text-slate-400 truncate">
                        {{ prof.niche }}
                      </div>
                    </div>
                  </div>
                  <div v-if="activeProfile?.id === prof.id" class="text-emerald-400 text-xs font-bold pl-2 shrink-0">
                    ✓
                  </div>
                </button>
              </div>

              <!-- FOOTER ACTIONS -->
              <div class="pt-2 mt-1 border-t border-slate-800 px-2 space-y-1">
                <NuxtLink
                  to="/profiles"
                  @click="isDropdownOpen = false"
                  class="w-full flex items-center justify-center space-x-1.5 px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 text-xs font-medium transition-colors cursor-pointer"
                >
                  <span>➕ Thêm Môi Trường / Cấu Hình Shop</span>
                </NuxtLink>
              </div>
            </div>
          </div>

          <span class="text-slate-600 hidden sm:inline">/</span>
          <span class="text-xs font-medium text-slate-400 hidden md:inline">Hệ thống sản xuất video ngắn & thương mại đa ngành hàng</span>
        </div>
        <div class="flex items-center space-x-3">
          <!-- CÀI ĐẶT AI (GEMINI KEY & MODEL) CHO BẢN LOCAL DESKTOP -->
          <button
            @click="openAiModal"
            class="px-3 py-2 bg-slate-900 hover:bg-slate-800 text-cyan-300 border border-cyan-500/30 text-xs font-bold rounded-xl transition-all flex items-center space-x-1.5 cursor-pointer relative"
            title="Cài đặt Google Gemini API Key & Tên Model"
          >
            <span>⚡</span>
            <span class="hidden sm:inline">Cài Đặt AI</span>
            <span v-if="!aiConfig.is_configured" class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-amber-500 rounded-full animate-ping"></span>
            <span v-if="!aiConfig.is_configured" class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-amber-500 rounded-full" title="Chưa nhập API Key"></span>
          </button>

          <NuxtLink
            to="/profiles"
            class="px-3 py-2 bg-slate-900 hover:bg-slate-800 text-teal-300 border border-teal-500/30 text-xs font-bold rounded-xl transition-all flex items-center space-x-1.5 cursor-pointer"
          >
            <span>🏪</span>
            <span class="hidden sm:inline">Quản Lý Shop</span>
          </NuxtLink>
          <NuxtLink
            to="/factory"
            class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-md shadow-emerald-600/20 transition-all flex items-center space-x-2"
          >
            <span>🚀 Vào Xưởng Video</span>
          </NuxtLink>
        </div>
      </header>

      <!-- VIEW CONTENT -->
      <main class="flex-1 overflow-y-auto p-8 flex flex-col justify-between">
        <div>
          <slot />
        </div>

        <!-- COMPLIANCE & LEGAL FOOTER (TIKTOK DEVELOPER COMPLIANT) -->
        <footer class="mt-12 pt-6 border-t border-slate-800/80 text-xs text-slate-500 flex flex-col md:flex-row items-center justify-between gap-3">
          <div class="flex items-center space-x-2">
            <img src="/icon.png" class="w-5 h-5 rounded-md object-cover border border-emerald-500/20" alt="Bebat Studio" />
            <span class="font-bold text-slate-400">Bebat Studio</span>
            <span>— AI Video Automation & Multi-Platform SaaS</span>
          </div>
          <div class="flex items-center space-x-4 text-[11px]">
            <NuxtLink to="/terms" class="hover:text-emerald-400 transition-colors">Terms of Service</NuxtLink>
            <NuxtLink to="/privacy" class="hover:text-emerald-400 transition-colors">Privacy Policy</NuxtLink>
            <NuxtLink to="/data-deletion" class="hover:text-emerald-400 transition-colors">Data Deletion Instructions</NuxtLink>
            <span class="text-slate-600">© 2026 Bebat Platform</span>
          </div>
        </footer>
      </main>
    </div>

    <!-- AI CONFIGURATION MODAL (DESKTOP LOCAL SETUP - GEMINI KEY & MODEL) -->
    <div
      v-if="isAiModalOpen"
      class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-[99998] flex items-center justify-center p-4"
    >
      <div class="bg-slate-900 border border-slate-700 rounded-2xl max-w-lg w-full p-6 shadow-2xl relative animate-in fade-in zoom-in-95 duration-150">
        <button
          @click="isAiModalOpen = false"
          class="absolute top-4 right-4 text-slate-400 hover:text-white text-lg p-1"
        >
          ✕
        </button>

        <div class="flex items-center space-x-3 mb-4">
          <div class="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-xl">
            ⚡
          </div>
          <div>
            <h3 class="text-base font-bold text-white">Cấu Hình AI (Base URL, Key & Model)</h3>
            <p class="text-xs text-slate-400">100% Tùy biến — Hỗ trợ Google Gemini, OpenAI, DeepSeek, OpenRouter...</p>
          </div>
        </div>

        <form @submit.prevent="handleSaveAiConfig" class="space-y-4">
          <!-- 1. API BASE URL / ENDPOINT -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-semibold text-slate-300">
                API Base URL / Endpoint
              </label>
              <span class="text-[11px] text-slate-400">Để trống nếu dùng Google Gemini trực tiếp</span>
            </div>
            <input
              type="text"
              v-model="aiForm.ai_base_url"
              placeholder="VD: https://api.openai.com/v1 hoặc https://openrouter.ai/api/v1 (Để trống nếu dùng Gemini SDK)"
              class="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-700 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
            />
            <!-- Quick Chips URL -->
            <div class="flex flex-wrap gap-1.5 mt-1.5">
              <button
                type="button"
                @click="aiForm.ai_base_url = 'http://localhost:20128/v1'; aiForm.gemini_api_key = 'THAY_GIA_TRI_CUA_BAN'; aiForm.gemini_model = 'ag/gemini-3.8-flash'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.ai_base_url === 'http://localhost:20128/v1' ? 'bg-emerald-500/20 border-emerald-500/50 text-emerald-300 font-bold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                ⚡ 9Router Local (Đã điền sẵn)
              </button>
              <button
                type="button"
                @click="aiForm.ai_base_url = ''"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="!aiForm.ai_base_url ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                Mặc định (Google Gemini SDK)
              </button>
              <button
                type="button"
                @click="aiForm.ai_base_url = 'https://openrouter.ai/api/v1'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.ai_base_url === 'https://openrouter.ai/api/v1' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                OpenRouter
              </button>
              <button
                type="button"
                @click="aiForm.ai_base_url = 'https://api.deepseek.com/v1'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.ai_base_url === 'https://api.deepseek.com/v1' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                DeepSeek
              </button>
              <button
                type="button"
                @click="aiForm.ai_base_url = 'https://api.openai.com/v1'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.ai_base_url === 'https://api.openai.com/v1' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                OpenAI
              </button>
            </div>
          </div>

          <!-- 2. API KEY -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-semibold text-slate-300">
                API Key / Secret Token <span class="text-rose-400">*</span>
              </label>
              <a
                v-if="!aiForm.ai_base_url"
                href="https://aistudio.google.com/app/apikey"
                target="_blank"
                class="text-[11px] text-cyan-400 hover:underline"
              >
                Lấy Key Google miễn phí ↗
              </a>
            </div>
            <input
              type="text"
              v-model="aiForm.gemini_api_key"
              :placeholder="aiForm.ai_base_url ? 'Nhập API key của Provider (sk-..., Bearer token...)' : 'Nhập Google API Key AIzaSy...'"
              class="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-700 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono"
              required
            />
          </div>

          <!-- 3. TÊN MODEL (TỰ NHẬP 100%) -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-semibold text-slate-300">
                Tên Model AI (Tự do nhập bất kỳ model nào) <span class="text-rose-400">*</span>
              </label>
              <span class="text-[10px] text-emerald-400 font-mono">Tự do nhập tay 100%</span>
            </div>
            <input
              type="text"
              v-model="aiForm.gemini_model"
              placeholder="VD: ag/gemini-3.8-flash, gemini-2.0-flash, gpt-4o-mini..."
              class="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-700 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono font-medium"
              required
            />
            <!-- Gợi ý bấm nhanh model -->
            <div class="flex flex-wrap gap-1.5 mt-1.5">
              <button
                type="button"
                @click="aiForm.gemini_model = 'ag/gemini-3.8-flash'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'ag/gemini-3.8-flash' ? 'bg-emerald-500/20 border-emerald-500/50 text-emerald-300 font-bold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                ag/gemini-3.8-flash
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'gemini-2.0-flash'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'gemini-2.0-flash' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                gemini-2.0-flash
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'gemini-1.5-flash'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'gemini-1.5-flash' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                gemini-1.5-flash
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'gpt-4o-mini'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'gpt-4o-mini' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                gpt-4o-mini
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'deepseek-chat'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'deepseek-chat' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                deepseek-chat
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'claude-3-5-sonnet'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'claude-3-5-sonnet' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                claude-3-5-sonnet
              </button>
              <button
                type="button"
                @click="aiForm.gemini_model = 'gemini-2.5-flash'"
                class="text-[10px] px-2 py-0.5 rounded-lg border transition-colors cursor-pointer"
                :class="aiForm.gemini_model === 'gemini-2.5-flash' ? 'bg-cyan-500/20 border-cyan-500/50 text-cyan-300 font-semibold' : 'bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200'"
              >
                gemini-2.5-flash
              </button>
            </div>
          </div>

          <!-- 4. TTS SPEED -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-xs font-semibold text-slate-300">
                Tốc độ đọc giọng AI TTS
              </label>
              <span class="text-xs font-mono text-cyan-400 font-bold">{{ aiForm.tts_speed }}x</span>
            </div>
            <input
              type="range"
              min="0.9"
              max="1.5"
              step="0.05"
              v-model.number="aiForm.tts_speed"
              class="w-full accent-cyan-500 cursor-pointer"
            />
          </div>

          <div class="p-3 bg-slate-950/60 rounded-xl border border-slate-800 text-[11px] text-slate-400 space-y-1">
            <div class="flex items-center justify-between">
              <span>Cơ sở dữ liệu:</span>
              <strong class="text-emerald-400 font-mono">SQLite3 (Không cần Docker)</strong>
            </div>
            <div class="flex items-center justify-between">
              <span>Nơi lưu file video:</span>
              <strong class="text-slate-300 font-mono">Thư mục media/ trên ổ đĩa máy</strong>
            </div>
          </div>

          <!-- BUTTONS -->
          <!-- KIỂM TRA KẾT NỐI AI (dùng giá trị đang nhập, chưa lưu) -->
          <div class="space-y-2 pb-3">
            <button
              type="button"
              @click="testAiConnection"
              :disabled="isTestingAi"
              class="w-full px-4 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-700 disabled:opacity-60 text-teal-300 text-xs font-bold rounded-xl transition-all flex items-center justify-center space-x-2 cursor-pointer"
            >
              <span v-if="isTestingAi" class="animate-spin">⏳</span>
              <span v-else>🔍</span>
              <span>{{ isTestingAi ? 'Đang kiểm tra...' : 'Kiểm tra kết nối AI (không cần lưu)' }}</span>
            </button>
            <div
              v-if="aiTestResult"
              class="p-3 rounded-xl border text-[11px] leading-relaxed"
              :class="aiTestResult.success ? 'bg-emerald-500/10 border-emerald-500/40 text-emerald-300' : 'bg-rose-500/10 border-rose-500/40 text-rose-300'"
            >
              <p class="font-bold">{{ aiTestResult.success ? '✅' : '❌' }} {{ aiTestResult.message }}</p>
              <p v-if="aiTestResult.success && aiTestResult.reply" class="text-slate-300 mt-1">AI trả lời: "{{ aiTestResult.reply }}"</p>
              <p v-if="aiTestResult.hint" class="text-slate-300 mt-1">💡 {{ aiTestResult.hint }}</p>
            </div>
          </div>
          <div class="flex items-center justify-end space-x-3 pt-2">
            <button
              type="button"
              @click="isAiModalOpen = false"
              class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium rounded-xl transition-all cursor-pointer"
            >
              Hủy
            </button>
            <button
              type="submit"
              :disabled="isSavingAi"
              class="px-5 py-2 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-xs font-bold rounded-xl shadow-lg shadow-cyan-600/20 transition-all flex items-center space-x-2 cursor-pointer"
            >
              <span v-if="isSavingAi">Đang lưu...</span>
              <span v-else>💾 Lưu & Kích Hoạt Ngay</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- GLOBAL TOAST NOTIFICATION CONTAINER (THÔNG BÁO NỔI HIỆN ĐẠI THAY THẾ ALERT) -->
    <div
      class="fixed top-5 right-5 z-[99999] flex flex-col space-y-2.5 max-w-sm w-full pointer-events-none"
    >
      <TransitionGroup
        enter-active-class="transform ease-out duration-300 transition"
        enter-from-class="translate-y-2 opacity-0 sm:translate-y-0 sm:translate-x-4 scale-95"
        enter-to-class="translate-y-0 opacity-100 sm:translate-x-0 scale-100"
        leave-active-class="transition ease-in duration-200"
        leave-from-class="opacity-100 scale-100"
        leave-to-class="opacity-0 scale-95 translate-x-2"
      >
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="pointer-events-auto rounded-2xl border p-3.5 shadow-2xl backdrop-blur-xl flex items-start space-x-3 transition-all cursor-pointer relative overflow-hidden group"
          :class="[
            toast.type === 'success' ? 'bg-slate-900/95 border-emerald-500/40 text-emerald-200 shadow-emerald-950/50' :
            toast.type === 'error' ? 'bg-slate-900/95 border-rose-500/40 text-rose-200 shadow-rose-950/50' :
            toast.type === 'warning' ? 'bg-slate-900/95 border-amber-500/40 text-amber-200 shadow-amber-950/50' :
            'bg-slate-900/95 border-indigo-500/40 text-indigo-200 shadow-indigo-950/50'
          ]"
          @click="removeToast(toast.id)"
          title="Nhấn để đóng thông báo"
        >
          <!-- ICON TRẠNG THÁI -->
          <div class="text-xl shrink-0 mt-0.5">
            <span v-if="toast.type === 'success'">🎉</span>
            <span v-else-if="toast.type === 'error'">❌</span>
            <span v-else-if="toast.type === 'warning'">⚠️</span>
            <span v-else>💡</span>
          </div>

          <!-- NỘI DUNG -->
          <div class="flex-1 min-w-0 pr-2">
            <h5 v-if="toast.title" class="text-xs font-bold text-white tracking-wide">
              {{ toast.title }}
            </h5>
            <p class="text-[11px] text-slate-300 leading-snug mt-0.5 whitespace-pre-wrap break-words">
              {{ toast.message }}
            </p>
          </div>

          <!-- NÚT TẮT -->
          <button
            type="button"
            @click.stop="removeToast(toast.id)"
            class="text-slate-500 hover:text-white text-xs p-1 rounded-lg transition-colors shrink-0"
          >
            ✕
          </button>
        </div>
      </TransitionGroup>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Clapperboard, FolderOpen, LayoutDashboard, ListChecks, ReceiptText, Scissors, Send, Store } from 'lucide-vue-next'
import { useBrandProfile } from '~/composables/useBrandProfile'
import { useToast } from '~/composables/useToast'

const { toasts, removeToast, addToast } = useToast()

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8008'

const { activeProfile, profilesList, fetchActiveProfile, fetchProfiles, activateProfile } = useBrandProfile()

const isDropdownOpen = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

// AI CONFIG STATE (LOCAL DESKTOP)
const isAiModalOpen = ref(false)
const isSavingAi = ref(false)
const aiConfig = ref<any>({
  is_configured: true,
  ai_base_url: 'http://localhost:20128/v1',
  gemini_api_key: 'THAY_GIA_TRI_CUA_BAN',
  gemini_model: 'ag/gemini-3.8-flash',
  tts_speed: 1.15,
})

const aiForm = ref({
  ai_base_url: 'http://localhost:20128/v1',
  gemini_api_key: 'THAY_GIA_TRI_CUA_BAN',
  gemini_model: 'ag/gemini-3.8-flash',
  tts_speed: 1.15,
})

const fetchAiConfig = async () => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/system/config/`)
    aiConfig.value = res
  } catch (e) {
    console.warn('Chưa lấy được cấu hình AI từ backend:', e)
  }
}

const openAiModal = () => {
  aiForm.value.ai_base_url = aiConfig.value.ai_base_url || ''
  aiForm.value.gemini_api_key = aiConfig.value.gemini_api_key || ''
  aiForm.value.gemini_model = aiConfig.value.gemini_model || 'gemini-2.0-flash'
  aiForm.value.tts_speed = aiConfig.value.tts_speed || 1.15
  aiTestResult.value = null
  isAiModalOpen.value = true
}

const isTestingAi = ref(false)
const aiTestResult = ref<any>(null)

const testAiConnection = async () => {
  isTestingAi.value = true
  aiTestResult.value = null
  try {
    aiTestResult.value = await $fetch<any>(`${apiBase}/api/v1/system/config/test/`, {
      method: 'POST',
      body: {
        ai_base_url: aiForm.value.ai_base_url.trim(),
        gemini_api_key: aiForm.value.gemini_api_key.trim(),
        gemini_model: aiForm.value.gemini_model.trim(),
      }
    })
  } catch (err: any) {
    aiTestResult.value = err?.data && typeof err.data === 'object'
      ? { success: false, message: err.data.message || 'Không kiểm tra được kết nối.', hint: err.data.hint }
      : { success: false, message: err?.message || 'Không kiểm tra được kết nối.' }
  } finally {
    isTestingAi.value = false
  }
}

const handleSaveAiConfig = async () => {
  isSavingAi.value = true
  try {
    const finalModel = aiForm.value.gemini_model.trim() || 'gemini-2.0-flash'

    const res = await $fetch<any>(`${apiBase}/api/v1/system/config/`, {
      method: 'POST',
      body: {
        ai_base_url: aiForm.value.ai_base_url.trim(),
        gemini_api_key: aiForm.value.gemini_api_key.trim(),
        gemini_model: finalModel,
        tts_speed: aiForm.value.tts_speed,
      }
    })

    await fetchAiConfig()
    isAiModalOpen.value = false
    addToast({
      type: 'success',
      title: 'Cài Đặt AI Thành Công!',
      message: `Đã lưu cấu hình AI (Model: [${finalModel}]) vào máy! Bạn có thể sử dụng ngay.`
    })
  } catch (err: any) {
    addToast({
      type: 'error',
      title: 'Lỗi Lưu Cấu Hình',
      message: err.data?.message || err.message || 'Không thể lưu cấu hình AI!'
    })
  } finally {
    isSavingAi.value = false
  }
}

const handleSelectShop = async (shop: any) => {
  if (activeProfile.value?.id === shop.id) {
    isDropdownOpen.value = false
    return
  }
  try {
    await activateProfile(shop.id)
    isDropdownOpen.value = false
  } catch (err) {
    alert('Không thể chuyển shop: ' + (err as any)?.message)
  }
}

const handleClickOutside = (event: MouseEvent) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target as Node)) {
    isDropdownOpen.value = false
  }
}

onMounted(async () => {
  await fetchActiveProfile()
  await fetchProfiles()
  await fetchAiConfig()

  // Tự động mở modal Cài đặt AI nếu lần đầu mở app chưa có Key
  if (!aiConfig.value.is_configured) {
    openAiModal()
  }

  if (typeof window !== 'undefined') {
    document.addEventListener('click', handleClickOutside)
  }
})

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    document.removeEventListener('click', handleClickOutside)
  }
})
</script>

