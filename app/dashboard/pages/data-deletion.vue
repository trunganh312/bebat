<template>
  <div class="min-h-screen bg-slate-900 text-slate-100 py-12 px-4 sm:px-6 lg:px-8 font-sans">
    <div class="max-w-3xl mx-auto bg-slate-950 border border-slate-800 rounded-2xl p-8 sm:p-12 shadow-2xl">
      <!-- HEADER WITH APP ICON CLEARLY DISPLAYED (MANDATORY REQUIREMENT) -->
      <div class="flex items-center space-x-4 pb-6 border-b border-rose-500/40">
        <img src="/icon.png" alt="Bebat Studio Official App Icon" class="w-14 h-14 rounded-2xl shadow-lg border border-rose-500/30 object-cover flex-shrink-0" />
        <div>
          <h1 class="text-2xl sm:text-3xl font-extrabold text-white">User Data Deletion Instructions</h1>
          <p class="text-xs text-slate-400 mt-1 font-mono">Bebat Studio SaaS Platform • Transparent Self-Service Privacy & Data Erasure</p>
        </div>
      </div>

      <div class="mt-8 space-y-6 text-sm text-slate-300 leading-relaxed">
        <p>
          In accordance with TikTok Developer Policies, Facebook Platform Terms, and international privacy regulations (GDPR/CCPA), Bebat Studio provides a transparent, immediate process for users to revoke access and request full deletion of their stored account data.
        </p>

        <!-- STEP 1 -->
        <div class="p-6 bg-slate-900 border-l-4 border-rose-500 rounded-r-xl space-y-3">
          <h3 class="text-base font-bold text-rose-400">Step 1: Instantly Revoke Permissions Inside the TikTok App</h3>
          <p class="text-xs text-slate-300">You can revoke Bebat Studio's permissions directly within the TikTok application at any time:</p>
          <ol class="list-decimal pl-5 space-y-1 text-xs text-slate-300">
            <li>Open the <strong>TikTok App</strong> on your mobile device.</li>
            <li>Go to your <strong>Profile</strong> tab in the bottom right corner.</li>
            <li>Tap the <strong>Menu icon (☰)</strong> in the top right and select <strong>Settings and privacy</strong>.</li>
            <li>Select <strong>Security</strong> (or <em>Security & Permissions</em>).</li>
            <li>Tap <strong>Manage app permissions</strong>.</li>
            <li>Find <strong>Bebat Studio</strong> in the authorized apps list and tap <strong>Remove Access</strong>.</li>
          </ol>
          <p class="text-[11px] text-slate-400 italic mt-2">
            Result: All OAuth access tokens held by Bebat Studio are instantly revoked and invalidated by TikTok servers.
          </p>
        </div>

        <!-- STEP 2 -->
        <div class="p-6 bg-slate-900 border-l-4 border-rose-500 rounded-r-xl space-y-3">
          <h3 class="text-base font-bold text-rose-400">Step 2: Request Full Server-Side Data Erasure</h3>
          <p class="text-xs text-slate-300">To permanently purge your channel records, task publishing history, and cached metadata from our cloud servers:</p>
          <ul class="list-disc pl-5 space-y-1 text-xs text-slate-300">
            <li>Send an email to: <a href="mailto:privacy@bebat.vn" class="text-rose-400 font-bold underline">privacy@bebat.vn</a></li>
            <li>Subject line: <code>Data Deletion Request - [Your TikTok Username or Channel OpenID]</code></li>
            <li>Our automated privacy compliance service will permanently delete your tokens, task logs, and profile records within <strong>24 to 48 hours</strong>.</li>
            <li>You will receive an automated confirmation email once the data purge is finalized.</li>
          </ul>
        </div>
      </div>

      <!-- FOOTER LINKS -->
      <div class="mt-12 pt-6 border-t border-slate-800 flex flex-wrap justify-between items-center text-xs text-slate-500 gap-4">
        <div class="flex space-x-4">
          <NuxtLink to="/" class="hover:text-rose-400">← Về Trang Chủ</NuxtLink>
          <NuxtLink to="/privacy" class="hover:text-rose-400">Chính Sách Bảo Mật</NuxtLink>
          <NuxtLink to="/terms" class="hover:text-rose-400">Điều Khoản Dịch Vụ</NuxtLink>
        </div>
        <div>
          © 2026 Bebat Platform Media & Technology Co., Ltd.
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
useHead({
  title: 'User Data Deletion Instructions - Bebat Studio',
  meta: [
    { name: 'description', content: 'Step-by-step instructions for users to revoke permissions and delete account data from Bebat Studio.' },
    { name: 'tiktok-developers-site-verification', content: 'T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5' }
  ],
  link: [
    { rel: 'icon', type: 'image/png', href: '/icon.png' },
    { rel: 'shortcut icon', href: '/favicon.ico' }
  ]
})
</script>
