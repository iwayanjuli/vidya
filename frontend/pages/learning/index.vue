<template>
  <div class="space-y-6">
    <!-- Header -->
    <header class="vidya-card p-6">
      <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
        Pusat Pembelajaran Interaktif
      </span>
      <h1 class="text-2xl font-bold text-charcoal-900 mt-1">
        Tri Hita Karana Learning Center
      </h1>
      <p class="text-sm text-gray-600 mt-1 max-w-3xl">
        Pelajari konsep filosofis, referensi pustaka suci, contoh nyata, dan aktivitas reflektif pada tiga pilar keharmonisan hidup Hindu: Parahyangan, Pawongan, dan Palemahan.
      </p>
    </header>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div v-for="i in 3" :key="i" class="h-64 rounded-xl bg-gray-100 animate-pulse" />
    </div>

    <template v-else>
      <!-- Three Visually Distinct Pillar Cards -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <button
          v-for="p in pillars"
          :key="p.key"
          type="button"
          class="vidya-card p-5 text-left transition border-2"
          :class="[
            selectedPillar === p.key ? activeBorderClass(p.key) : 'border-gray-200 hover:border-gray-300'
          ]"
          @click="selectedPillar = p.key"
        >
          <div class="flex items-center justify-between">
            <PillarBadge :pillar="p.key" />
            <span class="text-xs font-bold text-charcoal-800">{{ p.completion_percent }}%</span>
          </div>
          <h2 class="text-lg font-bold text-charcoal-900 mt-3">{{ p.name }}</h2>
          <p class="text-xs font-medium text-forest-700">{{ p.tagline }}</p>
          <p class="text-xs text-gray-500 mt-2 leading-relaxed line-clamp-3">
            {{ p.introduction }}
          </p>
          <div class="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500">
            <span>{{ p.completed_count }} dari {{ p.total_count }} materi selesai</span>
            <span class="font-semibold text-forest-700">Pilih Pilar →</span>
          </div>
        </button>
      </div>

      <!-- Active Pillar Curriculum -->
      <section v-if="currentPillarObj" class="vidya-card p-6 space-y-5">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-4 border-b border-gray-100">
          <div>
            <div class="flex items-center gap-2">
              <PillarBadge :pillar="currentPillarObj.key" />
              <span class="text-xs text-gray-500">Akar Kata: {{ currentPillarObj.sanskrit_root }}</span>
            </div>
            <h2 class="text-xl font-bold text-charcoal-900 mt-1.5">
              Kurikulum {{ currentPillarObj.name }}
            </h2>
            <p class="text-xs text-gray-600 mt-0.5">{{ currentPillarObj.introduction }}</p>
          </div>

          <button
            type="button"
            class="vidya-btn-secondary text-xs shrink-0"
            @click="selectedPillar = 'all'"
          >
            {{ selectedPillar === 'all' ? 'Menampilkan Semua Pilar' : 'Tampilkan Semua Pilar' }}
          </button>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <NuxtLink
            v-for="top in displayedTopics"
            :key="top.id"
            :to="`/learning/${top.slug}`"
            class="p-5 rounded-xl border border-gray-200 hover:border-forest-600 bg-white flex flex-col justify-between transition group"
          >
            <div class="space-y-2.5">
              <div class="flex items-center justify-between">
                <PillarBadge :pillar="top.pillar" />
                <span
                  class="text-[11px] px-2 py-0.5 rounded-full font-medium"
                  :class="statusBadgeClass(top.status)"
                >
                  {{ statusText(top.status) }}
                </span>
              </div>
              <h3 class="text-base font-bold text-charcoal-900 group-hover:text-forest-800 leading-snug">
                {{ top.title }}
              </h3>
              <p class="text-xs text-gray-500 leading-relaxed">
                {{ top.subtitle }}
              </p>
            </div>

            <div class="mt-5 pt-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500">
              <span class="capitalize">{{ top.difficulty }} · {{ top.estimated_minutes }} menit</span>
              <span class="font-semibold text-forest-700 group-hover:translate-x-0.5 transition-transform">
                Pelajari →
              </span>
            </div>
          </NuxtLink>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const pillars = ref<any[]>([])
const selectedPillar = ref<string>('parahyangan')

const currentPillarObj = computed(() => {
  if (!pillars.value.length) return null
  if (selectedPillar.value === 'all') {
    return {
      key: 'general',
      name: 'Seluruh Pilar Tri Hita Karana',
      sanskrit_root: 'Tri Hita Karana',
      introduction: 'Daftar lengkap seluruh modul pembelajaran Parahyangan, Pawongan, dan Palemahan.'
    }
  }
  return pillars.value.find((p) => p.key === selectedPillar.value) || pillars.value[0]
})

const displayedTopics = computed(() => {
  if (selectedPillar.value === 'all') {
    return pillars.value.flatMap((p) => p.topics)
  }
  const found = pillars.value.find((p) => p.key === selectedPillar.value)
  return found ? found.topics : []
})

const activeBorderClass = (key: string) => {
  if (key === 'parahyangan') return 'border-gold-500 bg-gold-50/20'
  if (key === 'pawongan') return 'border-forest-700 bg-forest-50/20'
  return 'border-sage-600 bg-sage-50/30'
}

const statusText = (s: string) => {
  if (s === 'completed') return 'Selesai'
  if (s === 'in_progress') return 'Sedang Dipelajari'
  return 'Belum Dimulai'
}

const statusBadgeClass = (s: string) => {
  if (s === 'completed') return 'bg-forest-100 text-forest-800'
  if (s === 'in_progress') return 'bg-gold-100 text-gold-700'
  return 'bg-gray-100 text-gray-600'
}

onMounted(async () => {
  try {
    const res = await apiFetch('/learning/pillars')
    pillars.value = res.pillars || []
  } catch (err: any) {
    notify(err.message || 'Gagal memuat modul pembelajaran.', 'error')
  } finally {
    loading.value = false
  }
})
</script>
