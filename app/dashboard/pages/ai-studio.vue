<template>
  <!-- phủ toàn màn hình nhưng vẫn nằm trong layout để dùng chung thông báo và shop đang chọn -->
  <div class="fixed inset-0 z-40 bg-black">
    <ClientOnly>
      <VueFlowProvider v-bind="INTERACTIONS">
        <AiStudioCanvas />
      </VueFlowProvider>
    </ClientOnly>
  </div>
</template>

<script setup lang="ts">
import { VueFlowProvider } from '@xyflow/vue'

// VueFlowProvider 2.1 hiểu tùy chọn không khai báo là "tắt", nên phải bật rõ từng cái
const INTERACTIONS = {
  nodesDraggable: true,
  nodesConnectable: true,
  nodesFocusable: true,
  edgesFocusable: true,
  elementsSelectable: true,
  selectNodesOnDrag: true,
  connectOnClick: true,
  panOnDrag: true,
  zoomOnScroll: true,
  zoomOnPinch: true,
  zoomOnDoubleClick: true,
  preventScrolling: true,
  elevateNodesOnSelect: true,
  autoPanOnConnect: true,
  autoPanOnNodeDrag: true,
  autoPanOnNodeFocus: true
}
</script>
