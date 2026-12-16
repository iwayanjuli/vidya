<template>
  <div class="space-y-6">
    <header class="vidya-card p-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
          Analitik Kemajuan Belajar Personal
        </span>
        <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Learning Progress & Saved Materials</h1>
        <p class="text-sm text-gray-600 mt-1">
          Visualisasi pencapaian belajar Anda di sepanjang pilar Parahyangan, Pawongan, dan Palemahan.
        </p>
      </div>
      <div v-if="report" class="px-5 py-3 rounded-xl bg-forest-700 text-white text-right">
        <p class="text-[11px] text-forest-100">Indeks Penyelesaian Belajar</p>
        <p class="text-2xl font-bold">{{ report.overall_progress_percent }}%</p>
      </div>
    </header>

    <div v-if="loading" class="h-64 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="report">
      <!-- Visual Bar Comparison Chart Across Pillars -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div class="lg:col-span-7 vidya-card p-6 space-y-4">
          <h2 class="text-sm font-bold text-charcoal-900">
            Visualisasi Keseimbangan Tiga Pilar Tri Hita Karana
          </h2>
          <div class="space-y-4 pt-1">
            <div v-for="pKey in ['parahyangan', 'pawongan', 'palemahan']" :key="pKey" class="space-y-1.5">
              <div class="flex items-center justify-between text-xs">
                <div class="flex items-center gap-2">
                  <PillarBadge :pillar="pKey" />
                  <span class="text-gray-500">
                    {{ report.pillar_progress[pKey].completed_topics }}/{{ report.pillar_progress[pKey].total_topics }} Topik ·
                    {{ report.pillar_progress[pKey].cases_analyzed }} Kasus
                  </span>
                </div>
                <span class="font-bold text-charcoal-900">{{ report.pillar_progress[pKey].progress_percent }}%</span>
              </div>
              <div class="w-full h-3 rounded-full bg-gray-100 overflow-hidden">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :class="pKey === 'parahyangan' ? 'bg-gold-500' : pKey === 'pawongan' ? 'bg-forest-700' : 'bg-sage-600'"
                  :style="{ width: `${Math.max(3, report.pillar_progress[pKey].progress_percent)}%` }"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Assessment Score Progression Chart -->
        <div class="lg:col-span-5 vidya-card p-6 space-y-4">
          <h2 class="text-sm font-bold text-charcoal-900">Perkembangan Skor Evaluasi</h2>
          <div v-if="report.assessment_timeline.length === 0" class="py-10 text-center text-xs text-gray-500">
            Belum ada data evaluasi. Kerjakan Pre-Test atau Latihan di modul Knowledge Assessment.
          </div>
          <div v-else class="flex items-end gap-3 h-40 pt-4 px-2 border-b border-gray-200">
            <div
              v-for="att in report.assessment_timeline.slice(-6)"
              :key="att.id"
              class="flex-1 flex flex-col items-center justify-end h-full gap-1"
            >
              <span class="text-[10px] font-bold text-forest-800">{{ att.score_percent }}%</span>
              <div
                class="w-full max-w-[36px] rounded-t-md bg-forest-700 transition-all"
                :style="{ height: `${Math.max(10, att.score_percent)}%` }"
                :title="`${att.assessment_title} (${att.stage}): ${att.score_percent}%`"
              />
              <span class="text-[9px] text-gray-500 uppercase truncate w-full text-center">{{ att.stage }}</span>
            </div>
          </div>
        </div>
      </section>

      <!-- Saved Materials & Case Study Mastery -->
      <section class="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <!-- Saved Learning Materials -->
        <div class="vidya-card p-6 space-y-3">
          <h2 class="text-sm font-bold text-charcoal-900">
            Materi & Pustaka Tersimpan ({{ report.saved_materials.length }})
          </h2>
          <div v-if="report.saved_materials.length === 0" class="py-6 text-xs text-gray-500 text-center">
            Anda belum menyimpan topik pembelajaran atau dokumen pustaka.
          </div>
          <div v-else class="space-y-2">
            <NuxtLink
              v-for="sm in report.saved_materials"
              :key="sm.bookmark_id"
              :to="sm.item_type === 'document' ? `/library/${sm.slug}` : `/learning/${sm.slug}`"
              class="flex items-center justify-between p-3 rounded-xl border border-gray-200 hover:border-forest-600 transition text-xs"
            >
              <div class="min-w-0 pr-3">
                <span class="uppercase text-[10px] font-semibold text-gold-700">
                  {{ sm.item_type === 'document' ? 'Dokumen Pustaka' : 'Topik Pembelajaran' }}
                </span>
                <p class="font-bold text-charcoal-900 truncate">{{ sm.title }}</p>
              </div>
              <PillarBadge :pillar="sm.pillar" />
            </NuxtLink>
          </div>
        </div>

        <!-- Case Analysis Log -->
        <div class="vidya-card p-6 space-y-3">
          <h2 class="text-sm font-bold text-charcoal-900">
            Riwayat Analisis Studi Kasus ({{ report.case_history.length }})
          </h2>
          <div v-if="report.case_history.length === 0" class="py-6 text-xs text-gray-500 text-center">
            Belum ada studi kasus yang dianalisis.
          </div>
          <div v-else class="space-y-2">
            <div
              v-for="ch in report.case_history"
              :key="ch.id"
              class="flex items-center justify-between p-3 rounded-xl bg-gray-50 border border-gray-200 text-xs"
            >
              <div class="min-w-0 pr-3">
                <p class="font-bold text-charcoal-900 truncate">{{ ch.case_title }}</p>
                <p class="text-[11px] text-gray-500">
                  Identifikasi Pilar: {{ ch.pillar_is_correct ? 'Tepat' : 'Perlu Penguatan' }}
                </p>
              </div>
              <span class="font-bold text-forest-800 shrink-0">{{ ch.comprehension_score }}/100</span>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const report = ref<any>(null)

onMounted(async () => {
  try {
    report.value = await apiFetch('/dashboard/progress-report')
  } catch (err: any) {
    notify(err.message || 'Gagal memuat laporan kemajuan belajar.', 'error')
  } finally {
    loading.value = false
  }
})
</script>
