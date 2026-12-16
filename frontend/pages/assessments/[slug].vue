<template>
  <div class="space-y-6">
    <NuxtLink to="/assessments" class="text-xs font-semibold text-forest-700 hover:underline inline-flex items-center gap-1">
      <ArrowLeft class="w-3.5 h-3.5" />
      Kembali ke Daftar Evaluasi
    </NuxtLink>

    <div v-if="loading" class="h-64 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="session">
      <!-- Assessment Header -->
      <header class="vidya-card p-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div class="flex items-center gap-2">
            <PillarBadge :pillar="session.pillar" />
            <span class="text-xs text-gray-500">Progresif Adaptif (Easy → Medium → Hard)</span>
          </div>
          <h1 class="text-xl font-bold text-charcoal-900 mt-1.5">{{ session.title }}</h1>
          <p class="text-xs text-gray-600 mt-0.5">{{ session.description }}</p>
        </div>

        <div v-if="!result" class="shrink-0">
          <label class="block text-[11px] font-semibold text-gray-500 mb-1">Mode Pengukuran</label>
          <select v-model="selectedStage" class="vidya-input py-1.5 text-xs">
            <option value="pretest">Pre-Test (Pemahaman Awal)</option>
            <option value="practice">Latihan Evaluasi</option>
            <option value="posttest">Post-Test (Evaluasi Akhir)</option>
          </select>
        </div>
      </header>

      <!-- Interactive Questions Form -->
      <form v-if="!result" class="space-y-4" @submit.prevent="submitQuiz">
        <div
          v-for="q in session.questions"
          :key="q.id"
          class="vidya-card p-5 space-y-3"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-xs font-bold text-forest-800">Soal {{ q.order_index }} dari {{ session.questions.length }}</span>
            <div class="flex items-center gap-2">
              <PillarBadge :pillar="q.pillar" />
              <span class="text-[10px] uppercase font-semibold px-2 py-0.5 rounded bg-gray-100 text-gray-600">
                {{ q.question_type.replace('_', ' ') }} · {{ q.difficulty }}
              </span>
            </div>
          </div>

          <div v-if="q.scenario_context" class="p-3.5 rounded-xl bg-gold-50/50 border border-gold-400/30 text-xs text-charcoal-800 leading-relaxed">
            <strong>Konteks Skenario:</strong> {{ q.scenario_context }}
          </div>

          <p class="text-sm font-semibold text-charcoal-900 leading-relaxed">
            {{ q.question_text }}
          </p>

          <div class="space-y-2 pt-1">
            <label
              v-for="opt in q.options"
              :key="opt.id"
              class="flex items-start gap-3 p-3 rounded-xl border cursor-pointer text-xs transition"
              :class="answers[q.id] === opt.id ? 'border-forest-700 bg-forest-50/70 font-medium' : 'border-gray-200 hover:bg-gray-50'"
            >
              <input
                v-model="answers[q.id]"
                type="radio"
                :name="`q-${q.id}`"
                :value="opt.id"
                required
                class="mt-0.5 accent-forest-700"
              />
              <span><strong>{{ opt.id }}.</strong> {{ opt.text }}</span>
            </label>
          </div>
        </div>

        <div class="flex justify-end">
          <button type="submit" :disabled="submitting" class="vidya-btn-primary px-6">
            <span>Selesaikan & Lihat Penjelasan Sumber</span>
          </button>
        </div>
      </form>

      <!-- Instant Source-Grounded Results & Pillar Visualization -->
      <section v-else class="space-y-5">
        <div class="vidya-card p-6 border-l-4 border-l-forest-700 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
                Hasil Evaluasi ({{ result.stage.toUpperCase() }})
              </span>
              <h2 class="text-2xl font-bold text-charcoal-900 mt-1">
                Skor Pemahaman: {{ result.score_percent }}%
              </h2>
              <p class="text-xs text-gray-600 mt-0.5">
                Menjawab benar {{ result.correct_count }} dari {{ result.total_questions }} soal · Tingkat kesulitan tertinggi tercapai: <strong class="capitalize">{{ result.highest_difficulty_reached }}</strong>
              </p>
            </div>
            <button type="button" class="vidya-btn-secondary text-xs" @click="resetQuiz">
              Ulangi Evaluasi
            </button>
          </div>

          <!-- Pillar Breakdown Bars -->
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
            <div
              v-for="(stat, pKey) in result.pillar_breakdown"
              :key="pKey"
              class="p-3 rounded-xl bg-gray-50 border border-gray-200"
            >
              <div class="flex items-center justify-between text-xs">
                <span class="font-semibold capitalize text-charcoal-900">{{ pKey }}</span>
                <span class="font-bold text-forest-800">{{ stat.correct }}/{{ stat.total }}</span>
              </div>
              <div class="w-full h-1.5 rounded-full bg-gray-200 mt-2 overflow-hidden">
                <div
                  class="h-full bg-forest-700 rounded-full"
                  :style="{ width: `${stat.total > 0 ? (stat.correct / stat.total) * 100 : 0}%` }"
                />
              </div>
            </div>
          </div>

          <p class="text-[11px] text-gray-500 italic">
            {{ result.governance_note }}
          </p>
        </div>

        <!-- Detailed Item Feedback with Knowledge Sources -->
        <div class="space-y-3">
          <div
            v-for="(fb, idx) in result.feedback_items"
            :key="fb.question_id"
            class="vidya-card p-5 space-y-2"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="text-xs font-bold text-charcoal-800">Soal {{ idx + 1 }}</span>
              <span
                class="text-xs font-semibold px-2.5 py-0.5 rounded-full"
                :class="fb.is_correct ? 'bg-forest-100 text-forest-800' : 'bg-red-50 text-red-700'"
              >
                {{ fb.is_correct ? 'Jawaban Tepat' : `Jawaban Anda: ${fb.selected_option_id} (Kunci: ${fb.correct_option_id})` }}
              </span>
            </div>
            <p class="text-sm font-semibold text-charcoal-900">{{ fb.question_text }}</p>
            <p class="text-xs text-charcoal-700 leading-relaxed bg-gray-50 p-3 rounded-lg border border-gray-200">
              <strong>Penjelasan:</strong> {{ fb.explanation }}
              <br />
              <span class="text-forest-700 font-medium mt-1 inline-block">Rujukan Sumber: {{ fb.source_reference }}</span>
            </p>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft } from 'lucide-vue-next'

const route = useRoute()
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const submitting = ref(false)
const session = ref<any>(null)
const selectedStage = ref('practice')
const answers = reactive<Record<string, string>>({})
const result = ref<any>(null)

onMounted(async () => {
  try {
    const res = await apiFetch(`/assessments/${route.params.slug}`)
    session.value = res
    selectedStage.value = res.recommended_stage || 'practice'
  } catch (err: any) {
    notify(err.message || 'Gagal memuat sesi asesmen.', 'error')
  } finally {
    loading.value = false
  }
})

const submitQuiz = async () => {
  if (!session.value) return
  submitting.value = true
  try {
    const formattedAnswers = Object.entries(answers).map(([question_id, selected_option_id]) => ({
      question_id,
      selected_option_id
    }))
    result.value = await apiFetch(`/assessments/${session.value.id}/submit`, {
      method: 'POST',
      bodyObj: {
        assessment_stage: selectedStage.value,
        answers: formattedAnswers
      }
    })
    notify('Asesmen berhasil dinilai!', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal mengirim jawaban asesmen.', 'error')
  } finally {
    submitting.value = false
  }
}

const resetQuiz = () => {
  result.value = null
  Object.keys(answers).forEach((k) => delete answers[k])
}
</script>
