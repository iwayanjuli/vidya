<template>
  <div class="space-y-6">
    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-4">
      <div class="h-28 rounded-xl bg-gray-100 animate-pulse" />
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div v-for="i in 3" :key="i" class="h-36 rounded-xl bg-gray-100 animate-pulse" />
      </div>
    </div>

    <template v-else-if="data">
      <!-- Personalized Welcome Header -->
      <section class="vidya-card p-6 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-5">
        <div class="space-y-1.5">
          <div class="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-forest-700">
            <span>Om Swastyastu</span>
            <span>·</span>
            <span class="capitalize">Tingkat {{ levelLabel }}</span>
          </div>
          <h1 class="text-2xl font-bold text-charcoal-900">
            Selamat Datang, {{ data.welcome.full_name }}
          </h1>
          <p class="text-sm text-gray-600 max-w-2xl">
            {{ data.welcome.tagline }} Pantau keseimbangan pemahaman dan implementasi nilai Parahyangan, Pawongan, serta Palemahan Anda.
          </p>
        </div>

        <div class="flex flex-wrap items-center gap-3 shrink-0">
          <div class="px-4 py-2.5 rounded-xl bg-forest-50 border border-forest-200 text-right">
            <p class="text-[11px] font-medium text-forest-700">Kemajuan Belajar Keseluruhan</p>
            <p class="text-xl font-bold text-forest-800">{{ data.overall_progress_percent }}%</p>
          </div>
          <NuxtLink to="/tutor" class="vidya-btn-primary">
            <MessageSquareText class="w-4 h-4" />
            Diskusi AI Tutor
          </NuxtLink>
        </div>
      </section>

      <!-- Three Visual Tri Hita Karana Progress Indicators -->
      <section>
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-sm font-semibold uppercase tracking-wider text-charcoal-700">
            Kemajuan Tiga Pilar Tri Hita Karana
          </h2>
          <NuxtLink to="/learning" class="text-xs font-semibold text-forest-700 hover:underline">
            Buka Pusat Pembelajaran →
          </NuxtLink>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div
            v-for="p in pillarCards"
            :key="p.key"
            class="vidya-card p-5 flex flex-col justify-between hover:border-forest-500/50"
          >
            <div>
              <div class="flex items-center justify-between">
                <PillarBadge :pillar="p.key" />
                <span class="text-lg font-bold text-charcoal-900">{{ p.stats.progress_percent }}%</span>
              </div>
              <h3 class="text-base font-bold text-charcoal-900 mt-3">{{ p.title }}</h3>
              <p class="text-xs text-gray-500 mt-0.5">{{ p.subtitle }}</p>
            </div>

            <div class="mt-4 space-y-2">
              <div class="w-full h-2 rounded-full bg-gray-100 overflow-hidden">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :class="p.barClass"
                  :style="{ width: `${Math.max(4, p.stats.progress_percent)}%` }"
                />
              </div>
              <div class="flex items-center justify-between text-[11px] text-gray-500">
                <span>{{ p.stats.completed_topics }}/{{ p.stats.total_topics }} Topik Selesai</span>
                <span>Asesmen: {{ p.stats.assessment_mastery_percent }}%</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Daily Dharma Reflection + Quick Module Access -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <!-- Daily Dharma Reflection -->
        <div v-if="data.daily_reflection" class="lg:col-span-7 vidya-card p-6 border-l-4 border-l-gold-500 flex flex-col justify-between">
          <div class="space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-semibold uppercase tracking-wider text-gold-700 flex items-center gap-1.5">
                <BookOpen class="w-3.5 h-3.5" />
                Refleksi Dharma Hari Ini
              </span>
              <PillarBadge :pillar="data.daily_reflection.pillar" />
            </div>

            <blockquote class="font-serif italic text-base text-charcoal-900 leading-relaxed pt-1">
              "{{ data.daily_reflection.sanskrit_quote }}"
            </blockquote>
            <p class="text-xs text-gray-600 leading-relaxed">
              <span class="font-semibold text-charcoal-800">Terjemahan:</span>
              {{ data.daily_reflection.translation_id }}
              <span class="font-medium text-forest-700">({{ data.daily_reflection.source_citation }})</span>
            </p>
            <p class="text-sm text-charcoal-800 leading-relaxed pt-1">
              {{ data.daily_reflection.reflection_message }}
            </p>
          </div>

          <div class="mt-4 pt-3.5 border-t border-gray-100 flex items-start gap-2.5 text-xs text-forest-800 bg-forest-50/70 p-3 rounded-lg">
            <Sparkles class="w-4 h-4 text-gold-600 shrink-0 mt-0.5" />
            <div>
              <span class="font-semibold">Praktik Harian:</span> {{ data.daily_reflection.daily_practice_tip }}
            </div>
          </div>
        </div>

        <!-- Quick Access Ecosystem Grid -->
        <div class="lg:col-span-5 vidya-card p-5 flex flex-col justify-between">
          <div>
            <h2 class="text-sm font-semibold uppercase tracking-wider text-charcoal-700 mb-3">
              Akses Cepat Modul Ekosistem
            </h2>
            <div class="grid grid-cols-2 gap-2.5">
              <NuxtLink
                v-for="mod in quickModules"
                :key="mod.to"
                :to="mod.to"
                class="p-3 rounded-xl border border-gray-200 hover:border-forest-600 hover:bg-forest-50/50 transition group"
              >
                <component :is="mod.icon" class="w-4 h-4 text-forest-700 mb-1.5" />
                <p class="text-xs font-semibold text-charcoal-900 group-hover:text-forest-800">{{ mod.title }}</p>
                <p class="text-[11px] text-gray-500 mt-0.5">{{ mod.caption }}</p>
              </NuxtLink>
            </div>
          </div>

          <div class="mt-4 pt-3 border-t border-gray-100 grid grid-cols-3 gap-2 text-center">
            <div>
              <p class="text-base font-bold text-charcoal-900">{{ data.quick_stats.knowledge_documents }}</p>
              <p class="text-[11px] text-gray-500">Dokumen Pustaka</p>
            </div>
            <div>
              <p class="text-base font-bold text-charcoal-900">{{ data.quick_stats.assessments_taken }}</p>
              <p class="text-[11px] text-gray-500">Asesmen Selesai</p>
            </div>
            <div>
              <p class="text-base font-bold text-charcoal-900">{{ data.quick_stats.dharma_reflections }}</p>
              <p class="text-[11px] text-gray-500">Refleksi Aksi</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Recommended Topics + Recent AI Conversations & Recent Materials -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <!-- Recommended Learning Topics -->
        <div class="lg:col-span-7 vidya-card p-5">
          <div class="flex items-center justify-between mb-3.5">
            <h2 class="text-sm font-semibold text-charcoal-900">Rekomendasi Topik Pembelajaran</h2>
            <NuxtLink to="/learning" class="text-xs text-forest-700 font-medium hover:underline">Lihat Semua</NuxtLink>
          </div>

          <div v-if="data.recommended_topics.length" class="space-y-2.5">
            <NuxtLink
              v-for="top in data.recommended_topics"
              :key="top.id"
              :to="`/learning/${top.slug}`"
              class="block p-3.5 rounded-xl border border-gray-200 hover:border-forest-600 transition"
            >
              <div class="flex items-center justify-between gap-2">
                <PillarBadge :pillar="top.pillar" />
                <span class="text-[11px] text-gray-400">{{ top.estimated_minutes }} menit · {{ top.difficulty }}</span>
              </div>
              <p class="text-sm font-semibold text-charcoal-900 mt-1.5">{{ top.title }}</p>
              <p class="text-xs text-gray-500 mt-0.5 line-clamp-1">{{ top.subtitle }}</p>
            </NuxtLink>
          </div>
          <p v-else class="text-xs text-gray-500 py-6 text-center">
            Selamat! Anda telah menyelesaikan seluruh topik pembelajaran utama yang tersedia saat ini.
          </p>

          <!-- Recently Accessed Materials -->
          <div v-if="data.recently_accessed.length" class="mt-5 pt-4 border-t border-gray-100">
            <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2.5">
              Materi Terakhir Diakses
            </h3>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <NuxtLink
                v-for="rec in data.recently_accessed"
                :key="rec.id"
                :to="`/learning/${rec.slug}`"
                class="flex items-center justify-between p-2.5 rounded-lg bg-gray-50 hover:bg-forest-50 text-xs transition"
              >
                <span class="font-medium text-charcoal-800 truncate pr-2">{{ rec.title }}</span>
                <span
                  class="text-[10px] px-1.5 py-0.5 rounded font-medium shrink-0"
                  :class="rec.status === 'completed' ? 'bg-forest-100 text-forest-800' : 'bg-gold-100 text-gold-700'"
                >
                  {{ rec.status === 'completed' ? 'Selesai' : 'Berjalan' }}
                </span>
              </NuxtLink>
            </div>
          </div>
        </div>

        <!-- Recent AI Tutor Conversations -->
        <div class="lg:col-span-5 vidya-card p-5 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between mb-3.5">
              <h2 class="text-sm font-semibold text-charcoal-900">Percakapan Terakhir AI Tutor</h2>
              <NuxtLink to="/tutor" class="text-xs text-forest-700 font-medium hover:underline">Buka Tutor</NuxtLink>
            </div>

            <div v-if="data.recent_conversations.length" class="space-y-2.5">
              <NuxtLink
                v-for="conv in data.recent_conversations"
                :key="conv.id"
                :to="`/tutor?cid=${conv.id}`"
                class="block p-3 rounded-xl border border-gray-200 hover:border-forest-600 transition"
              >
                <div class="flex items-center justify-between gap-2 mb-1">
                  <PillarBadge :pillar="conv.primary_pillar" />
                  <span class="text-[11px] text-gray-400">{{ formatDate(conv.updated_at) }}</span>
                </div>
                <p class="text-xs font-semibold text-charcoal-900 line-clamp-1">{{ conv.title }}</p>
                <p v-if="conv.detected_topic" class="text-[11px] text-gray-500 mt-0.5 truncate">
                  Topik: {{ conv.detected_topic }}
                </p>
              </NuxtLink>
            </div>
            <div v-else class="py-8 text-center space-y-2">
              <p class="text-xs text-gray-500">Belum ada riwayat diskusi dengan VIDYA AI Tutor.</p>
              <NuxtLink to="/tutor" class="vidya-btn-secondary text-xs">
                Mulai Pertanyaan Pertama
              </NuxtLink>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import {
  MessageSquareText,
  BookOpen,
  Sparkles,
  Briefcase,
  ClipboardCheck,
  Library,
  HeartHandshake
} from 'lucide-vue-next'

const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const data = ref<any>(null)

const levelLabel = computed(() => {
  const m: Record<string, string> = {
    beginner: 'Pemula',
    intermediate: 'Menengah',
    advanced: 'Lanjut'
  }
  return m[data.value?.welcome?.knowledge_level || 'beginner'] || 'Pemula'
})

const pillarCards = computed(() => {
  if (!data.value) return []
  return [
    {
      key: 'parahyangan',
      title: 'Parahyangan',
      subtitle: 'Harmoni Manusia dengan Tuhan (Tattwa, Sraddha & Bhakti)',
      barClass: 'bg-gold-500',
      stats: data.value.pillar_progress.parahyangan
    },
    {
      key: 'pawongan',
      title: 'Pawongan',
      subtitle: 'Harmoni Antarmanusia (Tat Twam Asi, Ahimsa & Susila)',
      barClass: 'bg-forest-700',
      stats: data.value.pillar_progress.pawongan
    },
    {
      key: 'palemahan',
      title: 'Palemahan',
      subtitle: 'Harmoni Manusia dengan Alam (Subak, Ekologi & Konservasi)',
      barClass: 'bg-sage-600',
      stats: data.value.pillar_progress.palemahan
    }
  ]
})

const quickModules = [
  {
    title: 'Studi Kasus',
    caption: 'Analisis dilema nyata',
    to: '/cases',
    icon: Briefcase
  },
  {
    title: 'Asesmen Adaptif',
    caption: 'Uji pemahaman THK',
    to: '/assessments',
    icon: ClipboardCheck
  },
  {
    title: 'Pustaka Hindu',
    caption: 'Sumber terverifikasi',
    to: '/library',
    icon: Library
  },
  {
    title: 'Dharma Action',
    caption: 'Refleksi aksi nyata',
    to: '/dharma-action',
    icon: HeartHandshake
  }
]

const formatDate = (iso: string) => {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })
}

onMounted(async () => {
  try {
    data.value = await apiFetch('/dashboard/overview')
  } catch (err: any) {
    notify(err.message || 'Gagal memuat dashboard.', 'error')
  } finally {
    loading.value = false
  }
})
</script>
