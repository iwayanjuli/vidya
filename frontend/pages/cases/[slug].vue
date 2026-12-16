<template>
  <div class="space-y-6">
    <NuxtLink to="/cases" class="text-xs font-semibold text-forest-700 hover:underline inline-flex items-center gap-1">
      <ArrowLeft class="w-3.5 h-3.5" />
      Kembali ke Daftar Studi Kasus
    </NuxtLink>

    <div v-if="loading" class="h-64 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="caseData">
      <!-- 1. Case Scenario Presentation -->
      <section class="vidya-card p-6 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-gold-50 text-gold-700 border border-gold-400/30">
            {{ caseData.category }}
          </span>
          <span class="text-xs text-gray-500">
            {{ caseData.context_location }} · Tingkat {{ caseData.difficulty }}
          </span>
        </div>

        <h1 class="text-2xl font-bold text-charcoal-900">{{ caseData.title }}</h1>

        <div class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-2">
          <p class="text-xs font-bold uppercase tracking-wider text-forest-800">Skenario Kasus</p>
          <p class="text-sm text-charcoal-800 leading-relaxed">
            {{ caseData.scenario_text }}
          </p>
        </div>

        <div v-if="caseData.analysis_prompts?.length" class="space-y-1.5">
          <p class="text-xs font-bold uppercase tracking-wider text-gray-500">Pertanyaan Pemandu Analisis:</p>
          <ul class="list-disc pl-5 text-xs text-charcoal-700 space-y-1">
            <li v-for="(pr, idx) in caseData.analysis_prompts" :key="idx">{{ pr }}</li>
          </ul>
        </div>
      </section>

      <!-- 2-4. User Analysis & Pillar Identification Form -->
      <form class="vidya-card p-6 space-y-4" @submit.prevent="submitAnalysis">
        <h2 class="text-base font-bold text-charcoal-900">Lembar Analisis Peserta Didik</h2>

        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-2">
            Identifikasi Pilar Utama Tri Hita Karana yang Menjadi Fokus Kasus Ini:
          </label>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            <button
              v-for="p in pillarChoices"
              :key="p.key"
              type="button"
              class="p-3 rounded-xl border text-left transition"
              :class="form.selected_pillar === p.key ? 'border-forest-700 bg-forest-50 ring-1 ring-forest-700' : 'border-gray-200 hover:border-gray-300'"
              @click="form.selected_pillar = p.key"
            >
              <p class="text-xs font-bold text-charcoal-900">{{ p.label }}</p>
              <p class="text-[11px] text-gray-500 mt-0.5">{{ p.desc }}</p>
            </button>
          </div>
        </div>

        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">
            Analisis Situasi & Prinsip Filosofis yang Terkait
          </label>
          <textarea
            v-model="form.user_analysis"
            rows="4"
            required
            minlength="20"
            placeholder="Jelaskan akar persoalan pada skenario di atas berdasarkan nilai filosofis Hindu dan Tri Hita Karana..."
            class="vidya-input"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">
            Rekomendasi Solusi Nyata & Edukatif
          </label>
          <textarea
            v-model="form.proposed_solution"
            rows="3"
            required
            minlength="15"
            placeholder="Tuliskan langkah solusi yang etis, damai, dan aplikatif..."
            class="vidya-input"
          />
        </div>

        <div class="flex justify-end">
          <button type="submit" :disabled="submitting" class="vidya-btn-primary">
            <Loader2 v-if="submitting" class="w-4 h-4 animate-spin" />
            <span>Kirim Analisis & Dapatkan Evaluasi AI</span>
          </button>
        </div>
      </form>

      <!-- 5-8. AI-Powered Feedback, Philosophical Principles, Solutions & References -->
      <section v-if="feedback" class="vidya-card p-6 border-l-4 border-l-forest-700 space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-gray-100">
          <div class="flex items-center gap-2">
            <h2 class="text-base font-bold text-forest-800">Umpan Balik Filosofis VIDYA AI</h2>
            <PillarBadge :pillar="feedback.expected_pillar" />
          </div>
          <span class="px-3 py-1 rounded-full text-xs font-bold bg-forest-50 text-forest-800 border border-forest-200">
            Indeks Pemahaman Kasus: {{ feedback.comprehension_score }}/100
          </span>
        </div>

        <div class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-gray-500">Evaluasi Identifikasi & Analisis</h3>
          <MarkdownRenderer :content="feedback.ai_feedback_summary" />
        </div>

        <div class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-gray-500">Penjelasan Prinsip Filosofis Hindu</h3>
          <MarkdownRenderer :content="feedback.philosophical_explanation" />
        </div>

        <div v-if="feedback.recommended_solutions?.length" class="p-4 rounded-xl bg-forest-50/60 border border-forest-200 space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-forest-800">Rekomendasi Solusi Kontekstual</h3>
          <ul class="list-disc pl-5 text-xs text-charcoal-800 space-y-1.5">
            <li v-for="(sol, idx) in feedback.recommended_solutions" :key="idx">{{ sol }}</li>
          </ul>
        </div>

        <div v-if="feedback.references?.length" class="space-y-2">
          <h3 class="text-xs font-bold uppercase tracking-wider text-gray-500">Referensi Pustaka Pendukung</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            <div
              v-for="cit in feedback.references"
              :key="cit.ref_id"
              class="p-3 rounded-lg bg-gray-50 border border-gray-200 text-xs"
            >
              <p class="font-bold text-charcoal-900">[{{ cit.ref_id }}] {{ cit.title }} (Hal. {{ cit.page_number }})</p>
              <p class="text-[11px] text-gray-500 mt-0.5">{{ cit.category }} · {{ cit.verification_status }}</p>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft, Loader2 } from 'lucide-vue-next'

const route = useRoute()
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const submitting = ref(false)
const caseData = ref<any>(null)
const feedback = ref<any>(null)

const form = reactive({
  selected_pillar: 'parahyangan',
  user_analysis: '',
  proposed_solution: ''
})

const pillarChoices = [
  { key: 'parahyangan', label: 'Parahyangan', desc: 'Harmoni Manusia & Tuhan' },
  { key: 'pawongan', label: 'Pawongan', desc: 'Harmoni Antarmanusia' },
  { key: 'palemahan', label: 'Palemahan', desc: 'Harmoni Manusia & Alam' }
]

onMounted(async () => {
  try {
    const res = await apiFetch(`/cases/${route.params.slug}`)
    caseData.value = res
    if (res.past_submissions?.length) {
      const latest = res.past_submissions[0]
      feedback.value = {
        ...latest,
        expected_pillar: latest.pillar_is_correct ? latest.selected_pillar : latest.selected_pillar
      }
    }
  } catch (err: any) {
    notify(err.message || 'Gagal memuat studi kasus.', 'error')
  } finally {
    loading.value = false
  }
})

const submitAnalysis = async () => {
  if (!caseData.value) return
  submitting.value = true
  try {
    feedback.value = await apiFetch(`/cases/${caseData.value.id}/submit`, {
      method: 'POST',
      bodyObj: form
    })
    notify('Evaluasi filosofis berhasil dibuat!', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal mengirim analisis studi kasus.', 'error')
  } finally {
    submitting.value = false
  }
}
</script>
