<template>
  <div class="space-y-6">
    <header class="vidya-card p-6">
      <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
        Evaluasi Pemahaman Interaktif & Adaptif
      </span>
      <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Knowledge Assessment</h1>
      <p class="text-sm text-gray-600 mt-1 max-w-3xl">
        Uji pemahaman konseptual dan kontekstual Anda melalui soal pilihan ganda, benar/salah, dan berbasis skenario dengan tingkat kesulitan bertingkat serta penjelasan bersumber pustaka terverifikasi.
      </p>
    </header>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="i in 4" :key="i" class="h-44 rounded-xl bg-gray-100 animate-pulse" />
    </div>

    <template v-else>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div
          v-for="ass in assessments"
          :key="ass.id"
          class="vidya-card p-5 flex flex-col justify-between hover:border-forest-600"
        >
          <div class="space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <PillarBadge :pillar="ass.pillar" />
              <span class="text-xs text-gray-500">{{ ass.question_count }} Soal · {{ ass.duration_minutes }} Menit</span>
            </div>
            <h2 class="text-base font-bold text-charcoal-900">{{ ass.title }}</h2>
            <p class="text-xs text-gray-600 leading-relaxed">{{ ass.description }}</p>
          </div>

          <div class="mt-5 pt-3.5 border-t border-gray-100 flex items-center justify-between gap-3">
            <div class="text-xs text-gray-500">
              <span v-if="ass.best_score_percent !== null">
                Skor Terbaik: <strong class="text-forest-800">{{ ass.best_score_percent }}%</strong> ({{ ass.attempts_count }}x)
              </span>
              <span v-else>Belum dikerjakan</span>
            </div>
            <NuxtLink :to="`/assessments/${ass.slug}`" class="vidya-btn-primary text-xs py-2 px-3.5">
              Mulai Evaluasi →
            </NuxtLink>
          </div>
        </div>
      </div>

      <!-- Recent Assessment History -->
      <section v-if="history.length" class="vidya-card p-5 space-y-3">
        <h2 class="text-sm font-bold text-charcoal-900">Riwayat Evaluasi Anda</h2>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left">
            <thead class="text-gray-500 border-b border-gray-100">
              <tr>
                <th class="py-2 pr-3">Modul Evaluasi</th>
                <th class="py-2 px-3">Tahap</th>
                <th class="py-2 px-3">Skor</th>
                <th class="py-2 px-3">Tingkat Tertinggi</th>
                <th class="py-2 pl-3">Tanggal</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100">
              <tr v-for="h in history" :key="h.id">
                <td class="py-2.5 pr-3 font-semibold text-charcoal-900">{{ h.assessment_title }}</td>
                <td class="py-2.5 px-3 uppercase text-[11px] font-medium text-gray-600">{{ h.stage }}</td>
                <td class="py-2.5 px-3 font-bold text-forest-700">
                  {{ h.score_percent }}% ({{ h.correct_count }}/{{ h.total_questions }})
                </td>
                <td class="py-2.5 px-3 capitalize">{{ h.highest_difficulty_reached }}</td>
                <td class="py-2.5 pl-3 text-gray-500">
                  {{ new Date(h.created_at).toLocaleDateString('id-ID') }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const assessments = ref<any[]>([])
const history = ref<any[]>([])

onMounted(async () => {
  try {
    const [aList, hList] = await Promise.all([
      apiFetch('/assessments'),
      apiFetch('/assessments/history/me')
    ])
    assessments.value = aList
    history.value = hList
  } catch (err: any) {
    notify(err.message || 'Gagal memuat modul asesmen.', 'error')
  } finally {
    loading.value = false
  }
})
</script>
