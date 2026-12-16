<template>
  <div class="space-y-6">
    <header class="vidya-card p-6 space-y-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
          Repositori Digital Terverifikasi
        </span>
        <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Hindu Knowledge Library</h1>
        <p class="text-sm text-gray-600 mt-1 max-w-3xl">
          Jelajahi pustaka suci Hindu, Bhagavad Gita, Upanishad, literatur Tri Hita Karana, naskah Lontar, kearifan budaya Bali, serta jurnal akademik lengkap dengan status verifikasi dan asal-usul sumber.
        </p>
      </div>

      <!-- Search & Filter Bar -->
      <div class="grid grid-cols-1 md:grid-cols-12 gap-3 pt-1">
        <div class="md:col-span-5 relative">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Cari judul, konsep filosofis, sloka, atau penulis..."
            class="vidya-input"
            @keyup.enter="loadDocuments"
          />
        </div>
        <div class="md:col-span-4">
          <select v-model="selectedCategory" class="vidya-input" @change="loadDocuments">
            <option value="all">Semua Kategori Pustaka (9 Kategori)</option>
            <option v-for="c in categories" :key="c.category" :value="c.category">
              {{ c.category }} ({{ c.count }})
            </option>
          </select>
        </div>
        <div class="md:col-span-3 flex gap-2">
          <select v-model="selectedPillar" class="vidya-input" @change="loadDocuments">
            <option value="all">Semua Pilar</option>
            <option value="parahyangan">Parahyangan</option>
            <option value="pawongan">Pawongan</option>
            <option value="palemahan">Palemahan</option>
            <option value="general">Umum / Integratif</option>
          </select>
          <button type="button" class="vidya-btn-primary px-3.5" @click="loadDocuments">
            Cari
          </button>
        </div>
      </div>
    </header>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="i in 6" :key="i" class="h-52 rounded-xl bg-gray-100 animate-pulse" />
    </div>

    <div v-else-if="documents.length === 0" class="vidya-card p-10 text-center space-y-2">
      <p class="text-sm font-semibold text-charcoal-800">Tidak ada dokumen yang cocok dengan pencarian.</p>
      <p class="text-xs text-gray-500">Coba ubah kata kunci atau reset filter kategori.</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <NuxtLink
        v-for="doc in documents"
        :key="doc.id"
        :to="`/library/${doc.slug}`"
        class="vidya-card p-5 flex flex-col justify-between hover:border-forest-600 group"
      >
        <div class="space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-1.5">
            <PillarBadge :pillar="doc.primary_pillar" />
            <span
              class="text-[10px] font-semibold px-2 py-0.5 rounded-full border"
              :class="doc.verification_status === 'expert_reviewed'
                ? 'bg-forest-50 text-forest-800 border-forest-200'
                : 'bg-gold-50 text-gold-700 border-gold-400/30'"
            >
              {{ doc.verification_status === 'expert_reviewed' ? 'Ditinjau Pakar' : 'Terverifikasi' }}
            </span>
          </div>

          <span class="inline-block text-[11px] font-medium text-gray-500">
            {{ doc.category }}
          </span>
          <h2 class="text-base font-bold text-charcoal-900 group-hover:text-forest-800 leading-snug">
            {{ doc.title }}
          </h2>
          <p class="text-xs text-gray-600 line-clamp-3 leading-relaxed">
            {{ doc.summary || doc.provenance_notes }}
          </p>
        </div>

        <div class="mt-4 pt-3 border-t border-gray-100 space-y-1 text-[11px] text-gray-500">
          <p class="truncate">Penulis/Sumber: <strong class="text-charcoal-800">{{ doc.author || '-' }}</strong></p>
          <div class="flex items-center justify-between">
            <span>{{ doc.publication_year || '-' }} · {{ doc.page_count }} Hal. ({{ doc.chunk_count }} segmen)</span>
            <span class="font-semibold text-forest-700">Baca →</span>
          </div>
        </div>
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
const { apiFetch } = useApi()
const { notify } = useToast()

const loading = ref(true)
const categories = ref<any[]>([])
const documents = ref<any[]>([])

const searchQuery = ref('')
const selectedCategory = ref('all')
const selectedPillar = ref('all')

const loadDocuments = async () => {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (searchQuery.value.trim()) params.set('search', searchQuery.value.trim())
    if (selectedCategory.value !== 'all') params.set('category', selectedCategory.value)
    if (selectedPillar.value !== 'all') params.set('pillar', selectedPillar.value)
    documents.value = await apiFetch(`/library/documents?${params.toString()}`)
  } catch (err: any) {
    notify(err.message || 'Gagal memuat dokumen pustaka.', 'error')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    categories.value = await apiFetch('/library/categories')
    await loadDocuments()
  } catch (err: any) {
    notify(err.message || 'Gagal menginisialisasi pustaka.', 'error')
  }
})
</script>
