<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <NuxtLink to="/library" class="text-xs font-semibold text-forest-700 hover:underline inline-flex items-center gap-1">
        <ArrowLeft class="w-3.5 h-3.5" />
        Kembali ke Hindu Knowledge Library
      </NuxtLink>

      <div v-if="doc" class="flex items-center gap-2">
        <button type="button" class="vidya-btn-secondary text-xs py-1.5 px-3" @click="toggleSave">
          <Bookmark class="w-3.5 h-3.5" :class="doc.is_saved ? 'fill-gold-500 text-gold-600' : ''" />
          {{ doc.is_saved ? 'Tersimpan' : 'Simpan Pustaka' }}
        </button>
        <NuxtLink
          :to="`/tutor?q=${encodeURIComponent('Jelaskan pokok ajaran dari dokumen ' + doc.title)}`"
          class="vidya-btn-primary text-xs py-1.5 px-3"
        >
          Diskusikan di AI Tutor
        </NuxtLink>
      </div>
    </div>

    <div v-if="loading" class="h-72 rounded-xl bg-gray-100 animate-pulse" />

    <template v-else-if="doc">
      <!-- Metadata & Religious Governance Card -->
      <section class="vidya-card p-6 space-y-4">
        <div class="flex flex-wrap items-center gap-2">
          <PillarBadge :pillar="doc.primary_pillar" />
          <span class="text-xs px-2.5 py-0.5 rounded-full bg-gray-100 text-charcoal-700 font-medium">
            {{ doc.category }}
          </span>
          <span class="text-xs px-2.5 py-0.5 rounded-full bg-forest-50 text-forest-800 border border-forest-200 font-semibold">
            Status: {{ doc.verification_status }} {{ doc.verified_by ? `oleh ${doc.verified_by}` : '' }}
          </span>
        </div>

        <h1 class="text-2xl font-bold text-charcoal-900">{{ doc.title }}</h1>
        <p v-if="doc.summary" class="text-sm text-gray-600 leading-relaxed">{{ doc.summary }}</p>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-2 text-xs">
          <div class="p-3 rounded-lg bg-gray-50 border border-gray-200">
            <span class="text-gray-500 block">Penulis / Penyusun</span>
            <strong class="text-charcoal-900">{{ doc.author || '-' }}</strong>
          </div>
          <div class="p-3 rounded-lg bg-gray-50 border border-gray-200">
            <span class="text-gray-500 block">Penerbit & Tahun</span>
            <strong class="text-charcoal-900">{{ doc.publisher || '-' }} ({{ doc.publication_year || '-' }})</strong>
          </div>
          <div class="p-3 rounded-lg bg-gray-50 border border-gray-200">
            <span class="text-gray-500 block">Klasifikasi Tata Kelola</span>
            <strong class="text-charcoal-900">{{ sourceTypeLabel(doc.source_type) }}</strong>
          </div>
          <div class="p-3 rounded-lg bg-gray-50 border border-gray-200">
            <span class="text-gray-500 block">Referensi Halaman</span>
            <strong class="text-charcoal-900">{{ doc.page_count }} Halaman ({{ doc.chunk_count }} Segmen RAG)</strong>
          </div>
        </div>

        <!-- Provenance Governance Notice -->
        <div v-if="doc.provenance_notes || doc.is_local_customary" class="p-3.5 rounded-xl bg-gold-50/60 border border-gold-400/30 text-xs text-charcoal-800 leading-relaxed">
          <strong>Catatan Asal-Usul & Tata Kelola Pengetahuan:</strong>
          {{ doc.provenance_notes }}
          <span v-if="doc.is_local_customary" class="block mt-1 text-gold-700 font-medium">
            * Dokumen ini memuat praktik kearifan adat/budaya lokal kontekstual (desa-kala-patra) yang dibedakan secara proporsional dari pustaka suci primer universal.
          </span>
        </div>
      </section>

      <!-- Page-Referenced Document Reader -->
      <section class="space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="text-sm font-bold uppercase tracking-wider text-charcoal-700">
            Pratinjau Isi Dokumen & Referensi Halaman
          </h2>
          <div class="flex flex-wrap gap-1.5">
            <button
              type="button"
              class="px-2.5 py-1 rounded text-xs font-medium border"
              :class="activePage === 0 ? 'bg-forest-700 text-white border-forest-700' : 'bg-white border-gray-200'"
              @click="activePage = 0"
            >
              Semua Halaman
            </button>
            <button
              v-for="pg in doc.pages"
              :key="pg.page_number"
              type="button"
              class="px-2.5 py-1 rounded text-xs font-medium border"
              :class="activePage === pg.page_number ? 'bg-forest-700 text-white border-forest-700' : 'bg-white border-gray-200'"
              @click="activePage = pg.page_number"
            >
              Hal. {{ pg.page_number }}
            </button>
          </div>
        </div>

        <div
          v-for="pg in filteredPages"
          :key="pg.page_number"
          class="vidya-card p-6 space-y-4"
        >
          <div class="flex items-center justify-between pb-2.5 border-b border-gray-100">
            <span class="text-xs font-bold text-forest-800 uppercase tracking-wider">
              Halaman {{ pg.page_number }}
            </span>
            <span class="text-[11px] text-gray-400">{{ doc.title }}</span>
          </div>

          <div v-for="psg in pg.passages" :key="psg.chunk_id" class="space-y-1.5">
            <p class="text-sm text-charcoal-800 leading-relaxed whitespace-pre-line">
              {{ psg.content }}
            </p>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ArrowLeft, Bookmark } from 'lucide-vue-next'

const route = useRoute()
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const doc = ref<any>(null)
const activePage = ref(0)

const filteredPages = computed(() => {
  if (!doc.value?.pages) return []
  if (activePage.value === 0) return doc.value.pages
  return doc.value.pages.filter((p: any) => p.page_number === activePage.value)
})

const sourceTypeLabel = (t: string) => {
  const m: Record<string, string> = {
    primary_scripture: 'Pustaka Suci Primer',
    academic_interpretation: 'Kajian Akademik',
    traditional_lontar: 'Naskah Lontar Tradisional',
    customary_guideline: 'Pedoman & Adat Kontekstual'
  }
  return m[t] || t
}

const toggleSave = async () => {
  if (!doc.value) return
  try {
    if (doc.value.is_saved) {
      await apiFetch(`/learning/bookmarks/document/${doc.value.id}`, { method: 'DELETE' })
      doc.value.is_saved = false
      notify('Dokumen dihapus dari simpanan.', 'info')
    } else {
      await apiFetch('/learning/bookmarks', {
        method: 'POST',
        bodyObj: { item_type: 'document', item_id: doc.value.id }
      })
      doc.value.is_saved = true
      notify('Dokumen disimpan ke daftar bacaan.', 'success')
    }
  } catch (err: any) {
    notify(err.message || 'Gagal memperbarui simpanan.', 'error')
  }
}

onMounted(async () => {
  try {
    doc.value = await apiFetch(`/library/documents/${route.params.slug}`)
  } catch (err: any) {
    notify(err.message || 'Gagal memuat pratinjau dokumen.', 'error')
  } finally {
    loading.value = false
  }
})
</script>
