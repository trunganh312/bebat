<template>
  <aside class="flex flex-col overflow-hidden rounded-[26px] bg-[#222] text-[14px] text-[#ededed] shadow-[0_24px_60px_-20px_rgba(0,0,0,.8)] ring-1 ring-white/[.06]" :aria-label="`Chỉnh ${kind.name}`">
    <div class="flex items-center gap-2 px-4 pb-1 pt-3">
      <input :value="data.label" :placeholder="kind.name" aria-label="Tên node" class="min-w-0 flex-1 rounded-md bg-transparent px-1 py-1 font-semibold outline-none placeholder:text-[#8c8c8c] focus:bg-white/5" @input="set({ label: value($event) })" />
      <button type="button" class="icon-btn" title="Xóa node" aria-label="Xóa node" :disabled="studio.isRunning.value" @click="$emit('remove')"><Trash2 class="h-4 w-4" /></button>
      <button type="button" class="icon-btn" title="Đóng" aria-label="Đóng" @click="$emit('close')"><X class="h-4 w-4" /></button>
    </div>

    <div class="flex-1 space-y-5 overflow-y-auto px-4 pb-4 pt-2">
      <div v-if="output" class="relative flex justify-center overflow-hidden rounded-2xl bg-[#191919]">
        <video v-if="output.kind === 'video'" :key="output.id" :src="studio.mediaUrl(output)" class="max-h-[220px]" controls loop playsinline preload="metadata" />
        <img v-else :src="studio.mediaUrl(output)" class="max-h-[220px] object-contain" :alt="data.label || kind.name" />
      </div>

      <p v-if="problem" class="rounded-lg bg-[#d9788a]/15 px-3.5 py-2.5 leading-snug text-[#f0b9c3]" role="alert">{{ problem }}</p>

      <label v-if="node.type === 'image'" class="flex cursor-pointer items-center justify-center gap-2 rounded-xl bg-white/10 py-2.5 font-medium hover:bg-white/15 focus-within:ring-2 focus-within:ring-white">
        <ImagePlus class="h-4 w-4" />{{ studio.uploading.value === node.id ? 'Đang tải ảnh...' : output ? 'Đổi ảnh khác' : 'Chọn ảnh' }}
        <input type="file" accept="image/jpeg,image/png,image/webp" class="sr-only" @change="studio.uploadImage(node.id, ($event.target as HTMLInputElement).files?.[0])" />
      </label>

      <!-- số thứ tự ở đây chính là "ảnh 1", "ảnh 2" trong mô tả -->
      <div v-if="node.type === 'compose' && inputs.length">
        <p class="field">Ảnh đầu vào</p>
        <div class="flex gap-2">
          <figure v-for="(input, i) in inputs" :key="input.id" class="w-14">
            <div class="aspect-[3/4] overflow-hidden rounded-lg bg-[#2a2a2a]">
              <img v-if="input.asset" :src="studio.mediaUrl(input.asset)" class="h-full w-full object-cover" :alt="input.label" />
            </div>
            <figcaption class="mt-1 text-center text-[12px] text-[#a3a3a3]">Ảnh {{ i + 1 }}</figcaption>
          </figure>
        </div>
      </div>

      <template v-if="node.type === 'compose' || node.type === 'video'">
        <div>
          <label class="field" :for="`prompt-${node.id}`">{{ node.type === 'video' ? 'Chuyển động trong clip' : 'Mô tả ảnh' }}</label>
          <textarea :id="`prompt-${node.id}`" :value="data.prompt" rows="6" maxlength="2500" class="input resize-none leading-relaxed" :placeholder="node.type === 'video' ? 'Ví dụ: máy quay tiến lại chậm, người trong ảnh mỉm cười' : 'Ví dụ: người trong ảnh 1 đứng cạnh bể trong ảnh 2'" @input="set({ prompt: value($event) })" />
        </div>
        <div v-if="node.type === 'video' && model?.talks">
          <label class="field" :for="`speech-${node.id}`">Lời người trong clip nói</label>
          <textarea :id="`speech-${node.id}`" :value="data.speech" rows="4" maxlength="400" class="input resize-none leading-relaxed" placeholder="Để trống nếu không cần nói" @input="set({ speech: value($event) })" />
          <p class="mt-1.5 text-[13px] leading-snug" :class="spoken > 24 ? 'text-[#f0b9c3]' : 'text-[#8c8c8c]'">{{ spoken > 24 ? `${spoken} từ, dễ nói không kịp trong 8 giây. Nên bớt còn khoảng 20 từ.` : `${spoken} từ. Khoảng 20 từ là vừa một clip.` }}</p>
          <select v-if="spoken" :value="data.speaker || 'nam'" class="input mt-2" aria-label="Giọng người nói" @change="set({ speaker: value($event) })">
            <option value="nam">Giọng nam</option>
            <option value="nu">Giọng nữ</option>
          </select>
        </div>
        <fieldset>
          <legend class="field">Model</legend>
          <div class="space-y-1">
            <label v-for="m in modelList" :key="m.id" class="flex cursor-pointer items-center justify-between rounded-xl px-3.5 py-2.5 transition-colors focus-within:ring-2 focus-within:ring-white" :class="m.id === model?.id ? 'bg-white/15' : 'text-[#a3a3a3] hover:bg-white/5'">
              <input type="radio" class="sr-only" :name="`model-${node.id}`" :checked="m.id === model?.id" @change="setModel(m)" />
              <span>{{ m.name }}</span>
              <span class="tabular-nums">{{ dong(m.price) }}{{ node.type === 'video' ? '/giây' : '' }}</span>
            </label>
          </div>
        </fieldset>
        <fieldset v-if="node.type === 'video'">
          <legend class="field">Thời lượng</legend>
          <div class="flex gap-1">
            <button v-for="d in model?.durations" :key="d" type="button" class="flex-1 rounded-xl py-2.5 tabular-nums transition-colors" :class="d === duration ? 'bg-white/15' : 'text-[#a3a3a3] hover:bg-white/5'" :aria-pressed="d === duration" @click="set({ duration: d })">{{ d }}s</button>
          </div>
        </fieldset>
      </template>

      <template v-if="node.type === 'merge'">
        <div>
          <p class="field">Thứ tự clip</p>
          <p v-if="!inputs.length" class="text-[#a3a3a3]">Kéo dây từ các clip vào node này.</p>
          <ol class="space-y-1">
            <li v-for="(clip, i) in inputs" :key="clip.id" class="flex items-center gap-3 rounded-xl bg-white/5 p-2">
              <div class="h-12 w-7 shrink-0 overflow-hidden rounded bg-[#2a2a2a]"><video v-if="clip.asset" :src="studio.mediaUrl(clip.asset)" class="h-full w-full object-cover" muted preload="metadata" /></div>
              <span class="min-w-0 flex-1 truncate">{{ i + 1 }}. {{ clip.label }}</span>
              <button type="button" class="icon-btn" :disabled="i === 0" :aria-label="`Đưa ${clip.label} lên trước`" @click="move(i, -1)"><ChevronUp class="h-4 w-4" /></button>
              <button type="button" class="icon-btn" :disabled="i === inputs.length - 1" :aria-label="`Đưa ${clip.label} ra sau`" @click="move(i, 1)"><ChevronDown class="h-4 w-4" /></button>
            </li>
          </ol>
        </div>
        <div>
          <label class="field" :for="`script-${node.id}`">{{ talking ? 'Lồng giọng khác đè lên' : 'Lời đọc' }}</label>
          <textarea :id="`script-${node.id}`" :value="data.script" rows="7" class="input resize-none leading-relaxed" :placeholder="talking ? 'Để trống để giữ tiếng người trong clip nói' : 'Để trống nếu không cần lồng tiếng'" @input="set({ script: value($event) })" />
          <p v-if="!talking" class="mt-1.5 text-[13px] leading-snug text-[#8c8c8c]">Mỗi dòng ứng với một clip theo thứ tự, để lời khớp hình.</p>
        </div>
        <template v-if="data.script?.trim() || talking">
          <div v-if="data.script?.trim()">
            <label class="field" :for="`voice-${node.id}`">Giọng đọc</label>
            <select :id="`voice-${node.id}`" :value="data.voice || ''" class="input" @change="set({ voice: value($event) })">
              <option value="">Giọng mặc định của shop</option>
              <option v-for="v in voices" :key="v.id" :value="v.id">{{ v.name }}</option>
            </select>
          </div>
          <label class="flex items-center gap-2"><input type="checkbox" class="h-4 w-4 accent-white" :checked="data.enable_sub !== false" @change="set({ enable_sub: ($event.target as HTMLInputElement).checked })" />Chạy phụ đề</label>
        </template>
      </template>

      <div v-if="output?.kind === 'video' && !output.is_mock">
        <template v-if="node.type === 'video'">
          <label class="field" :for="`basket-${node.id}`">Đưa vào kho footage</label>
          <div class="flex gap-2">
            <select :id="`basket-${node.id}`" v-model="basket" class="input flex-1">
              <option value="HOOK">Rổ Hook</option>
              <option value="EXPERIENCE">Rổ Trải nghiệm</option>
              <option value="DETAIL">Rổ Chi tiết</option>
              <option value="GENERAL">Rổ chung</option>
            </select>
            <button type="button" class="rounded-lg bg-white/15 px-4 font-medium hover:bg-white/25" @click="$emit('library', output, data.label, basket)">Đưa vào</button>
          </div>
        </template>
        <button v-else type="button" class="w-full rounded-lg bg-white/15 py-2.5 font-medium hover:bg-white/25" @click="$emit('library', output, data.label)">Đưa vào kho thành phẩm</button>
      </div>
    </div>

    <div v-if="node.type !== 'image'" class="p-4 pt-2">
      <button type="button" class="flex w-full items-center justify-center gap-2 rounded-full bg-[#ededed] py-3 font-semibold text-[#1d1d1d] transition-colors hover:bg-white disabled:opacity-40" :disabled="studio.isRunning.value" @click="studio.runNode(node.id, !!output)">
        <component :is="output ? RotateCw : Play" class="h-4 w-4" />
        {{ output ? 'Tạo lại' : 'Chạy tới đây' }}
        <span v-if="cost && live" class="font-normal tabular-nums text-black/60">{{ dong(cost) }}</span>
      </button>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, inject, ref } from 'vue'
import { useVueFlow } from '@xyflow/vue'
import { ChevronDown, ChevronUp, ImagePlus, Play, RotateCw, Trash2, X } from 'lucide-vue-next'
import { dong, NODE_KINDS, STUDIO_KEY, type StudioModel } from '~/composables/useAiStudio'

const props = defineProps<{ node: any; models: { image: StudioModel[]; video: StudioModel[] }; live: boolean }>()
defineEmits(['close', 'remove', 'library'])
const studio = inject(STUDIO_KEY)!
const { updateNodeData } = useVueFlow()
const { voices } = useVoices()
const basket = ref('HOOK')

const value = (e: Event) => (e.target as HTMLInputElement).value
const set = (patch: Record<string, any>) => updateNodeData(props.node.id, patch)

const data = computed(() => props.node.data)
const kind = computed(() => NODE_KINDS[props.node.type])
const output = computed(() => studio.outputOf(props.node))
const problem = computed(() => studio.problemOf(props.node.id))
const inputs = computed(() => studio.inputsOf(props.node.id))

const spoken = computed(() => (data.value.speech || '').trim().split(/\s+/).filter(Boolean).length)
const talking = computed(() => props.node.type === 'merge' && inputs.value.some(i => i.speech))
const modelList = computed(() => props.node.type === 'video' ? props.models.video : props.models.image)
const model = computed(() => modelList.value.find(m => m.id === data.value.model) || modelList.value[0])
const duration = computed(() => {
  const all = model.value?.durations || []
  return all.includes(data.value.duration) ? data.value.duration : all[0]
})
const cost = computed(() => props.node.type === 'merge' ? 0 : (model.value?.price || 0) * (props.node.type === 'video' ? duration.value || 0 : 1))

const setModel = (m: StudioModel) => set(m.durations && !m.durations.includes(data.value.duration) ? { model: m.id, duration: m.durations[0] } : { model: m.id })

const move = (index: number, step: number) => {
  const order = inputs.value.map(c => c.id)
  order.splice(index + step, 0, order.splice(index, 1)[0])
  set({ order })
}
</script>

<style scoped>
.field { @apply mb-1.5 block text-[13px] text-[#a3a3a3]; }
.input { @apply w-full rounded-xl border-0 bg-[#191919] px-3.5 py-3 text-[14px] text-[#ededed] outline-none ring-1 ring-white/[.06] transition-shadow placeholder:text-[#7d7d7d] focus:ring-white/40; }
.icon-btn { @apply flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[#a3a3a3] transition-colors hover:bg-white/10 hover:text-white disabled:pointer-events-none disabled:opacity-25; }
</style>
