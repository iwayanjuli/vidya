<template>
  <div class="space-y-6">
    <header class="vidya-card p-6 space-y-3">
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
            Implementasi Nilai dalam Kehidupan Nyata
          </span>
          <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Dharma Action</h1>
          <p class="text-sm text-gray-600 mt-1 max-w-3xl">
            Hubungkan pemahaman filosofis Tri Hita Karana dengan tindakan nyata, dokumentasi kegiatan, dan refleksi diri (Svadhyaya).
          </p>
        </div>

        <div class="flex flex-wrap gap-1.5">
          <button
            v-for="f in filters"
            :key="f.value"
            type="button"
            class="px-3 py-1.5 rounded-lg text-xs font-medium border transition"
            :class="selectedPillar === f.value ? 'bg-forest-700 text-white border-forest-700' : 'bg-white border-gray-200 hover:border-forest-500'"
            @click="selectedPillar = f.value"
          >
            {{ f.label }}
          </button>
        </div>
      </div>

      <!-- Mandatory Non-Scoring Ethical Governance Notice -->
      <div v-if="governanceNotice" class="p-3.5 rounded-xl bg-gold-50/70 border border-gold-400/35 text-xs text-charcoal-800">
        <strong>Prinsip Pedagogis & Etika Spiritual:</strong> {{ governanceNotice }}
      </div>
    </header>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div v-for="i in 6" :key="i" class="h-52 rounded-xl bg-gray-100 animate-pulse" />
    </div>

    <template v-else>
      <!-- Activity Cards -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div
          v-for="act in filteredActivities"
          :key="act.id"
          class="vidya-card p-5 flex flex-col justify-between hover:border-forest-600"
        >
          <div class="space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <PillarBadge :pillar="act.pillar" />
              <span class="text-[11px] text-gray-500">{{ act.estimated_duration }}</span>
            </div>
            <span class="text-[11px] font-medium text-forest-700 block">{{ act.category }}</span>
            <h2 class="text-base font-bold text-charcoal-900 leading-snug">{{ act.title }}</h2>
            <p class="text-xs text-gray-600 leading-relaxed">{{ act.description }}</p>
            <p class="text-[11px] text-charcoal-700 bg-gray-50 p-2.5 rounded-lg border border-gray-100">
              <strong>Landasan Filosofis:</strong> {{ act.philosophical_basis }}
            </p>
          </div>

          <div class="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between">
            <span class="text-xs text-gray-500">
              {{ act.user_reflection_count > 0 ? `${act.user_reflection_count}x direfleksikan` : 'Belum dicatat' }}
            </span>
            <button
              type="button"
              class="vidya-btn-primary text-xs py-1.5 px-3"
              @click="openReflectionModal(act)"
            >
              Catat Refleksi
            </button>
          </div>
        </div>
      </div>

      <!-- Reflection Modal / Inline Form -->
      <section v-if="selectedActivity" ref="formSectionEl" class="vidya-card p-6 border-2 border-forest-700 space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <PillarBadge :pillar="selectedActivity.pillar" />
            <h2 class="text-lg font-bold text-charcoal-900 mt-1">
              Jurnal Refleksi & Dokumentasi: {{ selectedActivity.title }}
            </h2>
          </div>
          <button type="button" class="text-xs text-gray-500 hover:text-charcoal-900" @click="selectedActivity = null">
            Tutup ✕
          </button>
        </div>

        <div v-if="selectedActivity.practical_steps?.length" class="p-3.5 rounded-xl bg-forest-50/50 border border-forest-200 text-xs space-y-1">
          <p class="font-bold text-forest-800">Panduan Langkah Pelaksanaan:</p>
          <ol class="list-decimal pl-5 space-y-1 text-charcoal-800">
            <li v-for="(st, idx) in selectedActivity.practical_steps" :key="idx">{{ st }}</li>
          </ol>
        </div>

        <form class="space-y-3.5" @submit.prevent="submitReflection">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-semibold text-charcoal-700 mb-1">Tanggal Pelaksanaan</label>
              <input v-model="logForm.action_date" type="date" required class="vidya-input" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-charcoal-700 mb-1">Lokasi / Konteks Kegiatan</label>
              <input
                v-model="logForm.location_context"
                type="text"
                placeholder="Contoh: Lingkungan Rumah / Kampus / Pura"
                class="vidya-input"
              />
            </div>
          </div>

          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">
              Refleksi Pribadi — {{ selectedActivity.reflection_prompt }}
            </label>
            <textarea
              v-model="logForm.personal_reflection"
              rows="3"
              required
              minlength="15"
              placeholder="Tuliskan pengalaman batin, makna yang dipetik, dan pembelajaran nyata..."
              class="vidya-input"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">
              Catatan Dokumentasi Kegiatan (Opsional)
            </label>
            <textarea
              v-model="logForm.documentation_notes"
              rows="2"
              placeholder="Contoh: Menanam 2 bibit pohon cempaka bersama keluarga; memilah 3 kg sampah organik untuk kompos..."
              class="vidya-input"
            />
          </div>

          <div class="flex justify-end gap-2">
            <button type="button" class="vidya-btn-secondary text-xs" @click="selectedActivity = null">
              Batal
            </button>
            <button type="submit" :disabled="submitting" class="vidya-btn-primary text-xs">
              Simpan Refleksi Dharma
            </button>
          </div>
        </form>
      </section>

      <!-- Participation & Reflection History -->
      <section class="vidya-card p-6 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="text-base font-bold text-charcoal-900">Riwayat Partisipasi & Refleksi Anda</h2>
          <span class="text-xs text-gray-500">Total Catatan Refleksi: {{ myLogs.length }}</span>
        </div>

        <div v-if="myLogs.length === 0" class="py-6 text-center text-xs text-gray-500">
          Belum ada catatan refleksi kegiatan. Pilih salah satu aktivitas di atas untuk mulai mendokumentasikan praktik Tri Hita Karana Anda.
        </div>

        <div v-else class="space-y-3">
          <div
            v-for="lg in myLogs"
            :key="lg.id"
            class="p-4 rounded-xl bg-gray-50 border border-gray-200 space-y-1.5"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex items-center gap-2">
                <PillarBadge :pillar="lg.pillar" />
                <span class="text-xs font-bold text-charcoal-900">{{ lg.activity_title }}</span>
              </div>
              <span class="text-xs text-gray-500">{{ lg.action_date }} {{ lg.location_context ? `· ${lg.location_context}` : '' }}</span>
            </div>
            <p class="text-xs text-charcoal-800 leading-relaxed">{{ lg.personal_reflection }}</p>
            <p v-if="lg.documentation_notes" class="text-[11px] text-forest-700">
              <strong>Dokumentasi:</strong> {{ lg.documentation_notes }}
            </p>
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
const submitting = ref(false)
const activities = ref<any[]>([])
const governanceNotice = ref('')
const myLogs = ref<any[]>([])
const selectedPillar = ref('')
const selectedActivity = ref<any>(null)
const formSectionEl = ref<HTMLElement | null>(null)

const filters = [
  { label: 'Semua Pilar', value: '' },
  { label: 'Parahyangan', value: 'parahyangan' },
  { label: 'Pawongan', value: 'pawongan' },
  { label: 'Palemahan', value: 'palemahan' }
]

const logForm = reactive({
  action_date: new Date().toISOString().slice(0, 10),
  location_context: '',
  personal_reflection: '',
  documentation_notes: ''
})

const filteredActivities = computed(() => {
  if (!selectedPillar.value) return activities.value
  return activities.value.filter((a) => a.pillar === selectedPillar.value)
})

const loadAll = async () => {
  loading.value = true
  try {
    const [actRes, logRes] = await Promise.all([
      apiFetch('/dharma-action/activities'),
      apiFetch('/dharma-action/logs/me')
    ])
    activities.value = actRes.activities || []
    governanceNotice.value = actRes.governance_notice || ''
    myLogs.value = logRes.logs || []
  } catch (err: any) {
    notify(err.message || 'Gagal memuat modul Dharma Action.', 'error')
  } finally {
    loading.value = false
  }
}

const openReflectionModal = (act: any) => {
  selectedActivity.value = act
  logForm.personal_reflection = ''
  logForm.documentation_notes = ''
  nextTick(() => {
    formSectionEl.value?.scrollIntoView({ behavior: 'smooth' })
  })
}

const submitReflection = async () => {
  if (!selectedActivity.value) return
  submitting.value = true
  try {
    await apiFetch('/dharma-action/logs', {
      method: 'POST',
      bodyObj: {
        activity_id: selectedActivity.value.id,
        ...logForm
      }
    })
    selectedActivity.value = null
    await loadAll()
    notify('Refleksi Dharma Action berhasil disimpan.', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal menyimpan catatan refleksi.', 'error')
  } finally {
    submitting.value = false
  }
}

onMounted(loadAll)
</script>
