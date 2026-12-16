<template>
  <div class="space-y-6">
    <header class="vidya-card p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <NuxtLink to="/admin" class="text-xs font-semibold text-forest-700 hover:underline">
          ← Kembali ke Administrator Dashboard
        </NuxtLink>
        <h1 class="text-2xl font-bold text-charcoal-900 mt-1">
          RAG & Educational Evaluation Framework
        </h1>
        <p class="text-sm text-gray-600 mt-0.5">
          Pengukuran teknis berbasis RAGAS (Faithfulness, Answer Relevancy, Context Precision/Recall, Recall@K, Citation Accuracy) serta dampak pembelajaran Tri Hita Karana.
        </p>
      </div>

      <button type="button" :disabled="running" class="vidya-btn-primary shrink-0" @click="runBenchmark">
        <Loader2 v-if="running" class="w-4 h-4 animate-spin" />
        <span>{{ running ? 'Menjalankan Benchmark RAG...' : 'Jalankan Evaluasi RAG Baru' }}</span>
      </button>
    </header>

    <div v-if="loading" class="h-64 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="evalData">
      <!-- Technical RAG Metrics Cards & Chart -->
      <section class="vidya-card p-6 space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="text-base font-bold text-charcoal-900">1. Metrik Teknis Advanced RAG</h2>
          <span v-if="evalData.latest_rag_run" class="text-xs text-gray-500">
            Pengujian Terakhir: {{ evalData.latest_rag_run.run_name }} · Rata-rata Latensi {{ evalData.latest_rag_run.average_latency_ms }} ms
          </span>
        </div>

        <div v-if="!evalData.latest_rag_run" class="py-8 text-center text-xs text-gray-500">
          Belum ada riwayat eksekusi benchmark RAG. Klik tombol <strong>Jalankan Evaluasi RAG Baru</strong> di kanan atas untuk menguji pipeline terhadap korpus standar.
        </div>

        <template v-else>
          <!-- Visual Horizontal Metric Bars -->
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div
              v-for="m in ragMetricsList"
              :key="m.label"
              class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-2"
            >
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-charcoal-700">{{ m.label }}</span>
                <span class="text-base font-bold text-forest-800">{{ (m.value * 100).toFixed(1) }}%</span>
              </div>
              <div class="w-full h-2.5 rounded-full bg-gray-200 overflow-hidden">
                <div
                  class="h-full rounded-full bg-forest-700 transition-all duration-500"
                  :style="{ width: `${Math.max(4, m.value * 100)}%` }"
                />
              </div>
              <p class="text-[11px] text-gray-500">{{ m.desc }}</p>
            </div>
          </div>

          <!-- Per-Query Benchmark Table -->
          <div class="overflow-x-auto pt-3">
            <table class="w-full text-xs text-left">
              <thead class="text-gray-500 border-b border-gray-200">
                <tr>
                  <th class="py-2 pr-3">Pertanyaan Uji Benchmark</th>
                  <th class="py-2 px-2">Pilar</th>
                  <th class="py-2 px-2">Faithfulness</th>
                  <th class="py-2 px-2">Relevancy</th>
                  <th class="py-2 px-2">Precision</th>
                  <th class="py-2 px-2">Recall@K</th>
                  <th class="py-2 pl-2">Sitasi</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-gray-100">
                <tr v-for="(row, idx) in evalData.latest_rag_run.details" :key="idx">
                  <td class="py-2.5 pr-3 font-medium text-charcoal-900">{{ row.query }}</td>
                  <td class="py-2.5 px-2"><PillarBadge :pillar="row.detected_pillar" /></td>
                  <td class="py-2.5 px-2 font-mono">{{ (row.faithfulness * 100).toFixed(0) }}%</td>
                  <td class="py-2.5 px-2 font-mono">{{ (row.answer_relevancy * 100).toFixed(0) }}%</td>
                  <td class="py-2.5 px-2 font-mono">{{ (row.context_precision * 100).toFixed(0) }}%</td>
                  <td class="py-2.5 px-2 font-mono">{{ (row.retrieval_recall_at_k * 100).toFixed(0) }}%</td>
                  <td class="py-2.5 pl-2 font-mono text-forest-700 font-bold">{{ (row.citation_accuracy * 100).toFixed(0) }}%</td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <!-- Historical Runs Trend -->
        <div v-if="evalData.historical_runs?.length > 1" class="pt-4 border-t border-gray-100 space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-gray-500">
            Tren Historis Pengujian RAG ({{ evalData.historical_runs.length }} Eksekusi)
          </h3>
          <div class="flex items-end gap-4 h-32 pt-3 px-3 bg-gray-50 rounded-xl border border-gray-200">
            <div
              v-for="(hr, i) in evalData.historical_runs"
              :key="hr.id"
              class="flex-1 flex flex-col items-center justify-end h-full gap-1"
            >
              <span class="text-[10px] font-bold text-forest-800">{{ (hr.faithfulness * 100).toFixed(0) }}%</span>
              <div
                class="w-full max-w-[32px] bg-forest-700 rounded-t"
                :style="{ height: `${Math.max(10, hr.faithfulness * 100)}%` }"
              />
              <span class="text-[10px] text-gray-500">Run #{{ i + 1 }}</span>
            </div>
          </div>
        </div>
      </section>

      <!-- 2. Educational Impact Metrics -->
      <section v-if="evalData.educational_metrics" class="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div class="vidya-card p-6 space-y-4">
          <h2 class="text-base font-bold text-charcoal-900">
            2. Metrik Edukasi: Pre-Test vs Post-Test & Pemahaman Pilar
          </h2>
          <div class="grid grid-cols-3 gap-3 text-center">
            <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
              <p class="text-[11px] text-gray-500">Rata-rata Pre-Test</p>
              <p class="text-xl font-bold text-charcoal-900">{{ evalData.educational_metrics.pretest_average }}%</p>
            </div>
            <div class="p-3 rounded-xl bg-forest-50 border border-forest-200">
              <p class="text-[11px] text-forest-700">Rata-rata Post-Test</p>
              <p class="text-xl font-bold text-forest-800">{{ evalData.educational_metrics.posttest_average }}%</p>
            </div>
            <div class="p-3 rounded-xl bg-gold-50 border border-gold-400/30">
              <p class="text-[11px] text-gold-700">Peningkatan (Gain)</p>
              <p class="text-xl font-bold text-gold-700">+{{ evalData.educational_metrics.learning_gain }}%</p>
            </div>
          </div>

          <div class="space-y-2.5 pt-2">
            <div
              v-for="(val, pKey) in evalData.educational_metrics.pillar_understanding"
              :key="pKey"
              class="space-y-1"
            >
              <div class="flex justify-between text-xs">
                <span class="capitalize font-semibold text-charcoal-800">Pemahaman {{ pKey }}</span>
                <span class="font-bold text-forest-800">{{ val }}%</span>
              </div>
              <div class="w-full h-2 rounded-full bg-gray-100 overflow-hidden">
                <div class="h-full bg-forest-700 rounded-full" :style="{ width: `${Math.max(4, val)}%` }" />
              </div>
            </div>
          </div>
        </div>

        <div class="vidya-card p-6 space-y-4">
          <h2 class="text-base font-bold text-charcoal-900">
            Analisis Studi Kasus & Keterlibatan Pembelajar
          </h2>
          <div class="grid grid-cols-2 gap-3 text-xs">
            <div class="p-3.5 rounded-xl bg-gray-50 border border-gray-200">
              <p class="text-gray-500">Rata-rata Skor Analisis Kasus</p>
              <p class="text-xl font-bold text-charcoal-900 mt-1">
                {{ evalData.educational_metrics.case_analysis.average_comprehension_score }}/100
              </p>
            </div>
            <div class="p-3.5 rounded-xl bg-gray-50 border border-gray-200">
              <p class="text-gray-500">Akurasi Identifikasi Pilar Kasus</p>
              <p class="text-xl font-bold text-forest-800 mt-1">
                {{ evalData.educational_metrics.case_analysis.pillar_identification_accuracy }}%
              </p>
            </div>
            <div class="p-3.5 rounded-xl bg-gray-50 border border-gray-200">
              <p class="text-gray-500">Total Diskusi AI Tutor</p>
              <p class="text-xl font-bold text-charcoal-900 mt-1">
                {{ evalData.educational_metrics.engagement.ai_tutor_conversations }}
              </p>
            </div>
            <div class="p-3.5 rounded-xl bg-gray-50 border border-gray-200">
              <p class="text-gray-500">Refleksi Dharma Action</p>
              <p class="text-xl font-bold text-charcoal-900 mt-1">
                {{ evalData.educational_metrics.engagement.dharma_action_reflections }}
              </p>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { Loader2 } from 'lucide-vue-next'

const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const running = ref(false)
const evalData = ref<any>(null)

const ragMetricsList = computed(() => {
  const run = evalData.value?.latest_rag_run
  if (!run) return []
  return [
    { label: 'Faithfulness', value: run.faithfulness, desc: 'Kesesuaian klaim jawaban terhadap teks sumber' },
    { label: 'Answer Relevancy', value: run.answer_relevancy, desc: 'Keselarasan semantik BGE-M3 jawaban terhadap kueri' },
    { label: 'Context Precision', value: run.context_precision, desc: 'Ketepatan peringkat dokumen relevan teratas' },
    { label: 'Context Recall', value: run.context_recall, desc: 'Cakupan konsep kunci pada konteks terambil' },
    { label: 'Retrieval Recall@K', value: run.retrieval_recall_at_k, desc: 'Proporsi dokumen otoritatif berhasil ditemukan' },
    { label: 'Citation Accuracy', value: run.citation_accuracy, desc: 'Keabsahan rujukan sitasi [S1..Sn] ke sumber' }
  ]
})

const loadDashboard = async () => {
  loading.value = true
  try {
    evalData.value = await apiFetch('/admin/evaluation/dashboard')
  } catch (err: any) {
    notify(err.message || 'Gagal memuat dashboard evaluasi.', 'error')
  } finally {
    loading.value = false
  }
}

const runBenchmark = async () => {
  running.value = true
  try {
    await apiFetch('/admin/evaluation/run', { method: 'POST' })
    await loadDashboard()
    notify('Evaluasi benchmark Advanced RAG selesai dijalankan!', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal menjalankan evaluasi RAG.', 'error')
  } finally {
    running.value = false
  }
}

onMounted(loadDashboard)
</script>
