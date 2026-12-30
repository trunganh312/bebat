// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: false },
  modules: ['@nuxtjs/tailwindcss'],
  vite: {
    server: {
      allowedHosts: true
    }
  },
  runtimeConfig: {
    public: {
      apiBase: process.env.API_BASE_URL || 'http://localhost:8008'
    }
  },
  app: {
    head: {
      title: 'Bebat Studio - AI Short Video Automation & Multi-Platform Publishing SaaS',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Commercial AI short-form video automation and multi-channel publishing platform for TikTok Shop, YouTube Shorts, and Meta Reels.' },
        { name: 'theme-color', content: '#0f172a' },
        { name: 'mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-status-bar-style', content: 'black-translucent' },
        { name: 'tiktok-developers-site-verification', content: 'T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5' },
        { name: 'tiktok-developers-site-verification', content: 'tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5' }
      ],
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
        { rel: 'icon', type: 'image/png', href: '/icon.png' },
        { rel: 'shortcut icon', href: '/favicon.ico' },
        { rel: 'apple-touch-icon', href: '/icon.png' },
        { rel: 'manifest', href: '/manifest.webmanifest' }
      ]
    }
  }
})
