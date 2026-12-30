<template>
  <aside class="flex flex-col overflow-hidden rounded-[26px] bg-[#222] text-[14px] text-[#ededed] shadow-[0_24px_60px_-20px_rgba(0,0,0,.8)] ring-1 ring-white/[.06]" aria-label="Kịch bản">
    <div class="flex items-center justify-between px-5 pb-1 pt-4">
      <h2 class="font-semibold">Kịch bản</h2>
      <button type="button" class="flex h-8 w-8 items-center justify-center rounded-full text-[#a3a3a3] hover:bg-white/10 hover:text-white" title="Đóng" aria-label="Đóng" @click="$emit('close')"><X class="h-4 w-4" /></button>
    </div>

    <div class="flex-1 space-y-5 overflow-y-auto px-5 pb-4 pt-2">
      <div>
        <label class="field" for="script-idea">Ý tưởng video</label>
        <textarea id="script-idea" :value="data.idea" rows="4" maxlength="1500" class="input resize-none leading-relaxed" :disabled="writing" placeholder="Ví dụ: bể nuôi ếch cho nhà ít đất, nói về lắp nhanh và dễ thay nước" @input="set({ idea: value($event) })" />
      </div>
      <fieldset :disabled="writing">
        <legend class="field">Tiếng trong video</legend>
        <div class="flex gap-1">
          <button v-for="t in [true, false]" :key="String(t)" type="button" class="flex-1 rounded-xl px-2 py-2.5 transition-colors" :class="t === talk ? 'bg-white/15' : 'text-[#a3a3a3] hover:bg-white/5'" :aria-pressed="t === talk" @click="set({ talk: t })">{{ t ? 'Người trong video nói' : 'Lồng giọng đọc' }}</button>
        </div>
        <div v-if="talk" class="mt-1 flex gap-1">
          <button v-for="s in SPEAKERS" :key="s.id" type="button" class="flex-1 rounded-xl py-2.5 transition-colors" :class="s.id === speaker ? 'bg-white/15' : 'text-[#a3a3a3] hover:bg-white/5'" :aria-pressed="s.id === speaker" @click="set({ speaker: s.id })">{{ s.name }}</button>
        </div>
      </fieldset>
      <fieldset :disabled="writing">
        <legend class="field">Độ dài</legend>
        <div class="flex gap-1">
          <button v-for="n in lengths" :key="n" type="button" class="flex-1 rounded-xl py-2.5 tabular-nums transition-colors" :class="n === count ? 'bg-white/15' : 'text-[#a3a3a3] hover:bg-white/5'" :aria-pressed="n === count" @click="set({ count: n })">{{ n * seconds }} giây</button>
        </div>
      </fieldset>
      <button type="button" class="flex w-full items-center justify-center gap-2 rounded-full py-3 font-semibold transition-colors disabled:opacity-40" :class="scenes.length ? 'bg-white/10 hover:bg-white/15' : 'bg-[#ededed] text-[#1d1d1d] hover:bg-white'" :disabled="writing || (data.idea || '').trim().length < 5" @click="$emit('write', count, talk)">
        <LoaderCircle v-if="writing" class="h-4 w-4 animate-spin motion-reduce:animate-none" />
        {{ writing ? 'AI đang viết...' : scenes.length ? 'Viết lại từ ý tưởng này' : 'Viết kịch bản' }}
      </button>

      <template v-if="scenes.length">
        <div>
          <label class="field" for="script-setting">Bối cảnh và nhân vật</label>
          <textarea id="script-setting" :value="data.setting" rows="4" class="input resize-none leading-relaxed" @input="set({ setting: value($event) })" />
        </div>
        <section v-for="(scene, i) in scenes" :key="i" class="space-y-3 border-t border-white/10 pt-4">
          <h3 class="flex items-baseline justify-between font-semibold">
            Cảnh {{ i + 1 }}
            <span class="text-[13px] font-normal tabular-nums" :class="words(scene.voice) > 24 ? 'text-[#f0b9c3]' : 'text-[#8c8c8c]'">{{ words(scene.voice) }} từ{{ words(scene.voice) > 24 ? `, hơi dài cho ${seconds} giây` : '' }}</span>
          </h3>
          <div v-for="f in FIELDS" :key="f.key">
            <label class="field" :for="`scene-${i}-${f.key}`">{{ f.name }}</label>
            <textarea :id="`scene-${i}-${f.key}`" :value="scene[f.key]" :rows="f.rows" class="input resize-none leading-relaxed" @input="edit(i, f.key, value($event))" />
          </div>
        </section>
      </template>
    </div>

    <div v-if="scenes.length" class="p-4 pt-2">
      <button type="button" class="w-full rounded-full bg-[#ededed] py-3 font-semibold text-[#1d1d1d] transition-colors hover:bg-white disabled:opacity-40" :disabled="writing || locked" @click="build">
        {{ asking ? 'Bấm lần nữa để thay các cảnh đang có' : 'Dựng các cảnh lên canvas' }}
      </button>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useVueFlow } from '@xyflow/vue'
import { LoaderCircle, X } from 'lucide-vue-next'
import type { StudioScene } from '~/composables/useAiStudio'

const FIELDS: { key: keyof StudioScene; name: string; rows: number }[] = [
  { key: 'voice', name: 'Lời nói', rows: 3 },
  { key: 'image', name: 'Hình ảnh', rows: 3 },
  { key: 'motion', name: 'Chuyển động', rows: 2 }
]

const SPEAKERS = [{ id: 'nam', name: 'Giọng nam' }, { id: 'nu', name: 'Giọng nữ' }]

const props = defineProps<{ node: any; writing: boolean; locked: boolean; hasScenes: boolean }>()
const emit = defineEmits(['close', 'write', 'build'])
const { updateNodeData } = useVueFlow()
const asking = ref(false)

const data = computed(() => props.node.data)
const scenes = computed<StudioScene[]>(() => data.value.scenes || [])
const talk = computed(() => data.value.talk !== false)
const speaker = computed(() => data.value.speaker || 'nam')
const seconds = computed(() => talk.value ? 8 : 5)
const lengths = computed(() => talk.value ? [2, 3, 4, 5] : [3, 4, 5, 6])
const count = computed(() => lengths.value.includes(data.value.count) ? data.value.count : talk.value ? 3 : 5)

const value = (e: Event) => (e.target as HTMLTextAreaElement).value
const words = (text: string) => text.trim().split(/\s+/).filter(Boolean).length
const set = (patch: Record<string, any>) => { asking.value = false; updateNodeData(props.node.id, patch) }
const edit = (index: number, key: keyof StudioScene, text: string) => set({ scenes: scenes.value.map((s, i) => i === index ? { ...s, [key]: text } : s) })

// dựng lại sẽ thay mô tả đã sửa tay ở các ô cảnh, nên phải bấm hai lần
const build = () => {
  if (props.hasScenes && !asking.value) { asking.value = true; return }
  asking.value = false
  emit('build')
}
</script>

<style scoped>
.field { @apply mb-1.5 block text-[13px] text-[#a3a3a3]; }
.input { @apply w-full rounded-xl border-0 bg-[#191919] px-3.5 py-3 text-[14px] text-[#ededed] outline-none ring-1 ring-white/[.06] transition-shadow placeholder:text-[#7d7d7d] focus:ring-white/40; }
</style>
