<template>
  <div class="min-h-screen bg-slate-900 text-slate-100 flex font-sans">
    <!-- SIDEBAR -->
    <aside class="w-64 bg-slate-950 border-r border-slate-800 flex flex-col justify-between shrink-0">
      <div>
        <!-- BRAND -->
        <div class="p-5 border-b border-slate-800 flex items-center space-x-3">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-600 to-teal-400 flex items-center justify-center text-xl font-black shadow-lg shadow-emerald-500/20">
            🐟
          </div>
          <div>
            <h1 class="font-extrabold text-sm leading-tight tracking-tight text-white uppercase">TRỌNG TRUNG</h1>
            <p class="text-[11px] text-emerald-400 font-semibold tracking-wide">BỂ BẠT THỦY SẢN</p>
          </div>
        </div>

        <!-- NAVIGATION -->
        <nav class="p-3 space-y-1 text-sm font-medium">
          <NuxtLink
            to="/"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <span class="mr-3 text-lg">📊</span>
            <span>Bảng Điều Khiển</span>
          </NuxtLink>

          <NuxtLink
            to="/factory"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/factory' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <span class="mr-3 text-lg">🎬</span>
            <span>Xưởng Cắt Trộn Video</span>
          </NuxtLink>

          <NuxtLink
            to="/ideas"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/ideas' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <span class="mr-3 text-lg">💡</span>
            <span>Máy Đẻ Content AI</span>
          </NuxtLink>

          <NuxtLink
            to="/footage"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/footage' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <span class="mr-3 text-lg">🗄️</span>
            <span>Kho Video (Cook & Crawl)</span>
          </NuxtLink>

          <NuxtLink
            to="/products"
            class="flex items-center px-3.5 py-2.5 rounded-xl transition-all"
            :class="$route.path === '/products' ? 'bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'"
          >
            <span class="mr-3 text-lg">📦</span>
            <span>22 Quy Cách Bể Bạt</span>
          </NuxtLink>

          <div class="pt-4 mt-4 border-t border-slate-800/80">
            <span class="px-3 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Hệ Thống</span>
            <a
              href="http://localhost:8000/admin/core/dynamicconstant/"
              target="_blank"
              class="flex items-center justify-between px-3.5 py-2.5 mt-2 rounded-xl text-teal-400/90 hover:text-teal-300 hover:bg-teal-500/10 border border-teal-500/20 transition-all font-semibold"
            >
              <div class="flex items-center">
                <span class="mr-3 text-lg">⚡</span>
                <span>Dynamic Constants</span>
              </div>
              <span class="text-[10px] bg-teal-500/20 px-1.5 py-0.5 rounded text-teal-300">Admin</span>
            </a>

            <a
              href="http://localhost:8000/admin/"
              target="_blank"
              class="flex items-center justify-between px-3.5 py-2.5 mt-2 rounded-xl text-amber-400/90 hover:text-amber-300 hover:bg-amber-500/10 border border-amber-500/20 transition-all font-semibold"
            >
              <div class="flex items-center">
                <span class="mr-3 text-lg">⚙️</span>
                <span>Django Admin</span>
              </div>
              <span class="text-xs bg-amber-500/20 px-1.5 py-0.5 rounded text-amber-300">8000</span>
            </a>
          </div>
        </nav>
      </div>

      <!-- FOOTER STATUS -->
      <div class="p-4 border-t border-slate-800/80 text-xs space-y-2 text-slate-400">
        <div class="flex items-center justify-between">
          <span class="flex items-center">
            <span class="w-2 h-2 rounded-full bg-emerald-500 mr-2 animate-pulse"></span>
            Postgres DB (5433)
          </span>
          <span class="text-[10px] font-mono text-emerald-400">Online</span>
        </div>
        <div class="flex items-center justify-between">
          <span class="flex items-center">
            <span class="w-2 h-2 rounded-full bg-emerald-500 mr-2 animate-pulse"></span>
            Redis Broker (6385)
          </span>
          <span class="text-[10px] font-mono text-emerald-400">Online</span>
        </div>
        <div class="pt-2 text-[11px] text-slate-500 border-t border-slate-800/50">
          Brand: Bể Bạt Trọng Trung
        </div>
      </div>
    </aside>

    <!-- CONTENT WRAPPER -->
    <div class="flex-1 flex flex-col min-w-0 overflow-hidden">
      <!-- HEADER -->
      <header class="h-16 bg-slate-950/80 backdrop-blur border-b border-slate-800 flex items-center justify-between px-8 z-10 shrink-0">
        <div class="flex items-center space-x-3">
          <span class="text-xs font-bold px-2.5 py-1 rounded-md bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            BỂ BẠT TRỌNG TRUNG
          </span>
          <span class="text-slate-500">/</span>
          <span class="text-sm font-medium text-slate-300">Hệ thống sản xuất video ngắn TikTok điện thoại (9:16)</span>
        </div>
        <div class="flex items-center space-x-3">
          <NuxtLink
            to="/factory"
            class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl shadow-md shadow-emerald-600/20 transition-all flex items-center space-x-2"
          >
            <span>🚀 Vào Xưởng Video</span>
          </NuxtLink>
        </div>
      </header>

      <!-- VIEW CONTENT -->
      <main class="flex-1 overflow-y-auto p-8">
        <slot />
      </main>
    </div>
  </div>
</template>
