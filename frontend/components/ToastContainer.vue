<template>
  <div class="fixed bottom-5 right-5 z-50 flex flex-col gap-2.5 max-w-sm w-full pointer-events-none">
    <div
      v-for="item in toasts"
      :key="item.id"
      class="pointer-events-auto flex items-start justify-between gap-3 px-4 py-3 rounded-xl shadow-lg border text-sm bg-white"
      :class="{
        'border-forest-200 text-forest-800': item.type === 'success',
        'border-red-200 text-red-700': item.type === 'error',
        'border-gray-200 text-charcoal-800': item.type === 'info'
      }"
      role="status"
    >
      <div class="flex items-start gap-2.5">
        <CheckCircle2 v-if="item.type === 'success'" class="w-4 h-4 text-forest-600 mt-0.5 shrink-0" />
        <AlertCircle v-else-if="item.type === 'error'" class="w-4 h-4 text-red-600 mt-0.5 shrink-0" />
        <Info v-else class="w-4 h-4 text-gold-600 mt-0.5 shrink-0" />
        <span class="leading-snug">{{ item.message }}</span>
      </div>
      <button
        type="button"
        class="text-gray-400 hover:text-gray-600"
        aria-label="Tutup notifikasi"
        @click="dismiss(item.id)"
      >
        <X class="w-4 h-4" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { CheckCircle2, AlertCircle, Info, X } from 'lucide-vue-next'

const { toasts, dismiss } = useToast()
</script>
