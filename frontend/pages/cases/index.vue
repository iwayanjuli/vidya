<template>
  <div class="space-y-6">
    <header class="vidya-card p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
          Pembelajaran Berbasis Studi Kasus Nyata
        </span>
        <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Case-Based Learning</h1>
        <p class="text-sm text-gray-600 mt-1 max-w-2xl">
          Analisis permasalahan nyata seputar etika keagamaan, konflik sosial, dan krisis ekologis, lalu terima umpan balik filosofis berbasis sumber pustaka VIDYA.
        </p>
      </div>

      <div class="flex flex-wrap gap-1.5">
        <button
          v-for="f in filters"
          :key="f.value"
          type="button"
          class="px-3 py-1.5 rounded-lg text-xs font-medium border transition"
          :class="selectedPillar === f.value ? 'bg-forest-700 text-white border-forest-700' : 'bg-white border-gray-200 hover:border-forest-500'"
          @click="selectFilter(f.value)"
        >
          {{ f.label }}
        </button>
      </div>
    </header>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="i in 4" :key="i" class="h-48 rounded-xl bg-gray-100 animate-pulse" />
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <NuxtLink
        v-for="item in cases"
        :key="item.id"
        :to="`/cases/${item.slug}`"
        class="vidya-card p-5 flex flex-col justify-between hover:border-forest-600 group"
      >
        <div class="space-y-2.5">
          <div class="flex items-center justify-between gap-2">
            <span class="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-gray-100 text-charcoal-700">
              {{ item.category }}
            </span>
            <span
              v-if="item.is_completed"
              class="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-forest-100 text-forest-800"
            >
              Telah Dianalisis
            </span>
          </div>

          <h2 class="text-base font-bold text-charcoal-900 group-hover:text-forest-800">
            {{ item.title }}
          </h2>
          <p class="text-xs text-gray-500">Konteks: {{ item.context_location }} · Tingkat {{ item.difficulty }}</p>
          <p class="text-xs text-charcoal-700 leading-relaxed">
            {{ item.scenario_preview }}
          </p>
        </div>

        <div class="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-xs">
          <span class="text-gray-400">Identifikasi pilar & susun solusi</span>
          <span class="font-semibold text-forest-700">Mulai Analisis →</span>
        </div>
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const cases = ref<any[]>([])
const selectedPillar = ref('')

const filters = [
  { label: 'Semua Kasus', value: '' },
  { label: 'Parahyangan', value: 'parahyangan' },
  { label: 'Pawongan', value: 'pawongan' },
  { label: 'Palemahan', value: 'palemahan' }
]

const loadCases = async () => {
  loading.value = true
  try {
    const q = selectedPillar.value ? `?pillar=${selectedPillar.value}` : ''
    cases.value = await apiFetch(`/cases${q}`)
  } catch (err: any) {
    notify(err.message || 'Gagal memuat daftar studi kasus.', 'error')
  } finally {
    loading.value = false
  }
}

const selectFilter = (val: string) => {
  selectedPillar.value = val
  loadCases()
}

onMounted(loadCases)
</script>
