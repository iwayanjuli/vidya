<template>
  <div class="space-y-6">
    <div v-if="loading" class="h-72 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="topic">
      <!-- Breadcrumb & Actions -->
      <div class="flex flex-wrap items-center justify-between gap-3">
        <NuxtLink to="/learning" class="text-xs font-semibold text-forest-700 hover:underline inline-flex items-center gap-1">
          <ArrowLeft class="w-3.5 h-3.5" />
          Kembali ke Kurikulum Tri Hita Karana
        </NuxtLink>

        <div class="flex items-center gap-2">
          <button type="button" class="vidya-btn-secondary text-xs py-1.5 px-3" @click="toggleBookmark">
            <Bookmark class="w-3.5 h-3.5" :class="topic.is_saved ? 'fill-gold-500 text-gold-600' : ''" />
            {{ topic.is_saved ? 'Tersimpan' : 'Simpan Materi' }}
          </button>
          <span
            class="px-2.5 py-1 rounded-lg text-xs font-semibold"
            :class="topic.progress.status === 'completed' ? 'bg-forest-100 text-forest-800' : 'bg-gold-100 text-gold-700'"
          >
            {{ topic.progress.status === 'completed' ? 'Materi Selesai' : 'Sedang Dipelajari' }}
          </span>
        </div>
      </div>

      <!-- Main Lesson Content -->
      <article class="vidya-card p-6 lg:p-8 space-y-6">
        <header class="space-y-2 pb-5 border-b border-gray-100">
          <div class="flex flex-wrap items-center gap-2">
            <PillarBadge :pillar="topic.pillar" />
            <span class="text-xs text-gray-500 capitalize">Tingkat {{ topic.difficulty }} · {{ topic.estimated_minutes }} menit baca</span>
          </div>
          <h1 class="text-2xl font-bold text-charcoal-900">{{ topic.title }}</h1>
          <p class="text-sm text-gray-600">{{ topic.subtitle }}</p>
        </header>

        <!-- 1. Learning Introduction -->
        <section class="space-y-2">
          <h2 class="text-sm font-bold uppercase tracking-wider text-forest-800">1. Pengantar Pembelajaran</h2>
          <p class="text-sm text-charcoal-800 leading-relaxed whitespace-pre-line">
            {{ topic.introduction }}
          </p>
        </section>

        <!-- 2. Concept Explanation -->
        <section class="space-y-2">
          <h2 class="text-sm font-bold uppercase tracking-wider text-forest-800">2. Penjelasan Konsep & Makna</h2>
          <p class="text-sm text-charcoal-800 leading-relaxed whitespace-pre-line">
            {{ topic.concept_explanation }}
          </p>
        </section>

        <!-- 3. Philosophical References -->
        <section v-if="topic.philosophical_references?.length" class="space-y-3">
          <h2 class="text-sm font-bold uppercase tracking-wider text-forest-800">3. Referensi Filosofis & Pustaka</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div
              v-for="(refItem, idx) in topic.philosophical_references"
              :key="idx"
              class="p-4 rounded-xl bg-gold-50/50 border border-gold-400/30 space-y-1"
            >
              <div class="flex items-center justify-between gap-2">
                <span class="text-xs font-bold text-charcoal-900">{{ refItem.source }}</span>
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-white border border-gray-200 text-gray-600">
                  {{ refItem.type }}
                </span>
              </div>
              <p class="text-xs text-charcoal-700 leading-relaxed">{{ refItem.insight }}</p>
            </div>
          </div>
        </section>

        <!-- 4. Real-Life Examples -->
        <section v-if="topic.real_life_examples?.length" class="space-y-3">
          <h2 class="text-sm font-bold uppercase tracking-wider text-forest-800">4. Contoh Implementasi Kehidupan Nyata</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div
              v-for="(ex, idx) in topic.real_life_examples"
              :key="idx"
              class="p-4 rounded-xl bg-forest-50/50 border border-forest-200 space-y-1"
            >
              <p class="text-xs font-bold text-forest-800">{{ ex.title }}</p>
              <p class="text-xs text-charcoal-700 leading-relaxed">{{ ex.description }}</p>
            </div>
          </div>
        </section>

        <!-- 5. Interactive Learning Activity -->
        <section v-if="topic.interactive_activity?.prompt" class="p-5 rounded-xl bg-gray-50 border border-gray-200 space-y-3">
          <div class="flex items-center gap-2">
            <PenTool class="w-4 h-4 text-forest-700" />
            <h2 class="text-sm font-bold text-charcoal-900">5. Aktivitas Belajar Interaktif</h2>
          </div>
          <p class="text-xs text-charcoal-800 leading-relaxed">
            {{ topic.interactive_activity.prompt }}
          </p>
          <textarea
            v-model="activityText"
            rows="3"
            placeholder="Tuliskan refleksi atau analisis singkat Anda di sini..."
            class="vidya-input"
          />
          <div class="flex flex-wrap items-center justify-between gap-3">
            <span class="text-[11px] text-gray-500">
              Kata kunci panduan: {{ (topic.interactive_activity.guiding_keywords || []).join(', ') }}
            </span>
            <button
              type="button"
              :disabled="saving"
              class="vidya-btn-primary text-xs"
              @click="completeTopic"
            >
              <CheckCircle2 class="w-4 h-4" />
              {{ topic.progress.status === 'completed' ? 'Perbarui Refleksi & Selesai' : 'Simpan Aktivitas & Tandai Selesai' }}
            </button>
          </div>
        </section>

        <!-- 6. Related AI Tutor Questions -->
        <section v-if="topic.related_tutor_questions?.length" class="pt-4 border-t border-gray-100 space-y-2.5">
          <h2 class="text-xs font-bold uppercase tracking-wider text-gray-500">
            Diskusikan Lebih Dalam bersama VIDYA AI Tutor
          </h2>
          <div class="flex flex-wrap gap-2">
            <NuxtLink
              v-for="(q, idx) in topic.related_tutor_questions"
              :key="idx"
              :to="`/tutor?q=${encodeURIComponent(q)}`"
              class="text-xs px-3 py-2 rounded-lg bg-white border border-gray-200 hover:border-forest-600 hover:text-forest-800 transition"
            >
              {{ q }} →
            </NuxtLink>
          </div>
        </section>
      </article>

      <!-- Sibling Topics Navigation -->
      <div v-if="topic.sibling_topics?.length > 1" class="vidya-card p-4 flex flex-wrap items-center justify-between gap-2">
        <span class="text-xs font-semibold text-gray-500">Navigasi Topik Se-Pilar:</span>
        <div class="flex flex-wrap gap-2">
          <NuxtLink
            v-for="sib in topic.sibling_topics"
            :key="sib.id"
            :to="`/learning/${sib.slug}`"
            class="px-3 py-1.5 rounded-lg text-xs font-medium border transition"
            :class="sib.slug === topic.slug ? 'bg-forest-700 text-white border-forest-700' : 'bg-white border-gray-200 hover:border-forest-500'"
          >
            {{ sib.order_index }}. {{ sib.title }}
          </NuxtLink>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft, Bookmark, PenTool, CheckCircle2 } from 'lucide-vue-next'

const route = useRoute()
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const saving = ref(false)
const topic = ref<any>(null)
const activityText = ref('')

const loadTopic = async () => {
  loading.value = true
  try {
    const slug = String(route.params.slug)
    const res = await apiFetch(`/learning/topics/${slug}`)
    topic.value = res
    activityText.value = res.progress?.activity_response || ''
  } catch (err: any) {
    notify(err.message || 'Gagal memuat materi.', 'error')
  } finally {
    loading.value = false
  }
}

const completeTopic = async () => {
  if (!topic.value) return
  saving.value = true
  try {
    const res = await apiFetch(`/learning/topics/${topic.value.id}/progress`, {
      method: 'POST',
      bodyObj: {
        status: 'completed',
        activity_response: activityText.value,
        activity_completed: Boolean(activityText.value.trim())
      }
    })
    topic.value.progress.status = res.status
    notify('Materi berhasil ditandai selesai!', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal menyimpan kemajuan.', 'error')
  } finally {
    saving.value = false
  }
}

const toggleBookmark = async () => {
  if (!topic.value) return
  try {
    if (topic.value.is_saved) {
      await apiFetch(`/learning/bookmarks/topic/${topic.value.id}`, { method: 'DELETE' })
      topic.value.is_saved = false
      notify('Dihapus dari materi tersimpan.', 'info')
    } else {
      await apiFetch('/learning/bookmarks', {
        method: 'POST',
        bodyObj: { item_type: 'topic', item_id: topic.value.id }
      })
      topic.value.is_saved = true
      notify('Materi disimpan ke daftar bacaan.', 'success')
    }
  } catch (err: any) {
    notify(err.message || 'Gagal memperbarui simpanan.', 'error')
  }
}

onMounted(loadTopic)
</script>
