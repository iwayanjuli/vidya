<template>
  <div class="vidya-prose" v-html="renderedHtml" />
</template>

<script setup lang="ts">
import { marked } from 'marked'

const props = defineProps<{
  content: string
}>()

const escapeHtml = (unsafe: string) =>
  unsafe
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')

const renderedHtml = computed(() => {
  if (!props.content) return ''
  // Escape raw HTML tags for XSS safety, then parse markdown & style [S1] citation tags
  const safeInput = escapeHtml(props.content)
  const parsed = marked.parse(safeInput, { async: false }) as string
  return parsed.replace(
    /\[S(\d+)\]/g,
    '<span class="inline-flex items-center px-1.5 py-0.5 mx-0.5 rounded text-[11px] font-semibold bg-forest-50 text-forest-700 border border-forest-200">S$1</span>'
  )
})
</script>
