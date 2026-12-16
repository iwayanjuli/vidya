<template>
  <span :class="badgeClass">
    <span class="w-1.5 h-1.5 rounded-full" :class="dotClass" />
    {{ labelText }}
  </span>
</template>

<script setup lang="ts">
const props = defineProps<{
  pillar?: string | null
}>()

const normalized = computed(() => (props.pillar || 'general').toLowerCase())

const labelText = computed(() => {
  switch (normalized.value) {
    case 'parahyangan':
      return 'Parahyangan'
    case 'pawongan':
      return 'Pawongan'
    case 'palemahan':
      return 'Palemahan'
    case 'comprehensive':
      return 'Komprehensif THK'
    default:
      return 'Integrasi Tri Hita Karana'
  }
})

const badgeClass = computed(() => {
  switch (normalized.value) {
    case 'parahyangan':
      return 'vidya-badge-parahyangan'
    case 'pawongan':
      return 'vidya-badge-pawongan'
    case 'palemahan':
      return 'vidya-badge-palemahan'
    default:
      return 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-charcoal-700 border border-gray-200'
  }
})

const dotClass = computed(() => {
  switch (normalized.value) {
    case 'parahyangan':
      return 'bg-gold-500'
    case 'pawongan':
      return 'bg-forest-600'
    case 'palemahan':
      return 'bg-sage-600'
    default:
      return 'bg-charcoal-700'
  }
})
</script>
