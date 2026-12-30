<template>
  <div class="relative w-[240px]">
    <!-- tên node nằm ngoài card, giữ nguyên cỡ chữ khi thu nhỏ canvas -->
    <div class="studio-title absolute bottom-full left-0 flex w-full items-center gap-[0.45em] pb-[0.5em]" :class="selected ? 'text-white' : 'text-[#9a9a9a]'">
      <span class="truncate">{{ data.label || kind.name }}</span>
    </div>

    <div
      class="group relative aspect-[9/16] overflow-hidden rounded-[26px] bg-[#232323] shadow-[0_18px_40px_-18px_rgba(0,0,0,.7)] ring-1 transition-shadow duration-200"
      :class="hasError ? 'ring-[3px] ring-[#d9788a]' : selected ? 'ring-[3px] ring-white/80' : 'ring-white/[.06] hover:ring-white/20'"
      @mouseenter="play"
      @mouseleave="pause"
      @dragover.prevent
      @drop.prevent.stop="type === 'image' && studio.uploadImage(id, $event.dataTransfer?.files?.[0])"
    >
      <video v-if="output?.kind === 'video'" ref="video" :key="output.id" :src="studio.mediaUrl(output)" class="h-full w-full object-cover" muted loop playsinline preload="metadata" />
      <img v-else-if="output" :src="studio.mediaUrl(output)" class="h-full w-full object-cover" :alt="data.label || kind.name" draggable="false" />

      <label v-else-if="type === 'image'" class="flex h-full cursor-pointer flex-col items-center justify-center gap-3 text-[#8c8c8c] hover:text-white">
        <ImagePlus class="h-9 w-9" :stroke-width="1.4" />
        <span class="studio-note">{{ studio.uploading.value === id ? 'Đang tải ảnh...' : 'Chọn hoặc thả ảnh' }}</span>
        <input type="file" accept="image/jpeg,image/png,image/webp" class="sr-only" @change="studio.uploadImage(id, ($event.target as HTMLInputElement).files?.[0])" />
      </label>
      <div v-else-if="type === 'script' && data.scenes?.length" class="studio-note flex h-full flex-col gap-[0.8em] overflow-hidden p-5 text-[#c4c4c4]">
        <p class="font-semibold text-white">{{ data.title }}</p>
        <p v-for="(s, i) in data.scenes" :key="i">{{ s.voice }}</p>
      </div>
      <div v-else class="flex h-full flex-col items-center justify-center gap-4 px-6 text-center text-[#8c8c8c]">
        <p class="studio-note line-clamp-[8]">{{ type === 'merge' && clips.length ? `Sẽ ghép ${clips.length} clip theo thứ tự này` : (type !== 'merge' && data.prompt) || kind.empty }}</p>
      </div>

      <span v-if="output?.is_mock" class="studio-note absolute left-3 top-3 rounded-full bg-black/45 px-[0.8em] py-[0.25em] text-white/85 backdrop-blur-sm">Giả lập</span>

      <!-- dải phim: thứ tự các clip trong video cuối -->
      <div v-if="type === 'merge' && clips.length" class="absolute inset-x-0 bottom-0 flex gap-1.5 bg-gradient-to-t from-black/70 to-transparent p-3 pt-10">
        <div v-for="c in clips" :key="c.id" class="aspect-[9/16] min-w-0 max-w-[52px] flex-1 overflow-hidden rounded-md bg-[#2a2a2a] ring-1 ring-white/20">
          <video v-if="c.asset" :src="studio.mediaUrl(c.asset)" class="h-full w-full object-cover" muted preload="metadata" />
        </div>
      </div>

      <div v-if="busy" class="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-black/75 studio-note px-5 text-center text-white">
        <LoaderCircle class="h-8 w-8" :class="running ? 'animate-spin motion-reduce:animate-none' : 'opacity-40'" :stroke-width="1.6" />
        {{ running ? state?.message : 'Chờ tới lượt' }}
      </div>
      <button
        v-else-if="type !== 'image' && type !== 'script' && !studio.isRunning.value"
        type="button"
        class="nodrag absolute right-2.5 top-2.5 flex h-10 w-10 items-center justify-center rounded-full bg-white/90 text-[#1d1d1d] opacity-0 shadow-lg transition-opacity duration-200 focus-visible:opacity-100 group-hover:opacity-100"
        :title="output ? 'Tạo lại' : 'Chạy tới đây'"
        :aria-label="output ? 'Tạo lại' : 'Chạy tới đây'"
        @click.stop="studio.runNode(id, !!output)"
      >
        <RotateCw v-if="output" class="h-[18px] w-[18px]" />
        <Play v-else class="h-[18px] w-[18px] fill-current" />
      </button>
    </div>

    <Handle v-if="type !== 'image' && type !== 'script'" type="target" :position="Position.Left" :style="{ background: WIRE_COLORS[type === 'merge' ? 'video' : 'image'] }" />
    <Handle v-if="type !== 'merge' && type !== 'script'" type="source" :position="Position.Right" :style="{ background: WIRE_COLORS[type] }" />
  </div>
</template>

<script setup lang="ts">
import { computed, inject, ref } from 'vue'
import { Handle, Position } from '@xyflow/vue'
import { ImagePlus, LoaderCircle, Play, RotateCw } from 'lucide-vue-next'
import { NODE_KINDS, STUDIO_KEY, WIRE_COLORS } from '~/composables/useAiStudio'

const props = defineProps<{ id: string; type: string; data: any; selected?: boolean }>()
const studio = inject(STUDIO_KEY)!
const video = ref<HTMLVideoElement>()

const kind = computed(() => NODE_KINDS[props.type])
const state = computed(() => studio.stateOf(props.id))
const output = computed(() => studio.outputOf(props))
const busy = computed(() => studio.isBusy(props.id))
const running = computed(() => state.value?.status === 'RUNNING')
const hasError = computed(() => studio.errorNode.value === props.id || (!busy.value && state.value?.status === 'FAILED'))
const clips = computed(() => props.type === 'merge' ? studio.inputsOf(props.id) : [])

const play = () => { video.value?.play().catch(() => {}) }
const pause = () => { video.value?.pause() }
</script>
