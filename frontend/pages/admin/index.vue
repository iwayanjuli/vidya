<template>
  <div class="space-y-6">
    <!-- Admin Header & Overview Telemetry -->
    <header class="vidya-card p-6 space-y-4">
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-gold-700">
            Tata Kelola Pengetahuan & Infrastruktur RAG
          </span>
          <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Administrator Dashboard</h1>
          <p class="text-sm text-gray-600 mt-0.5">
            Kelola basis pengetahuan (PDF/DOCX/TXT), verifikasi pakar, pengujian Hybrid Retrieval, konfigurasi RAG, pengguna, dan kurikulum.
          </p>
        </div>
        <NuxtLink to="/admin/evaluation" class="vidya-btn-gold text-xs">
          Buka Dashboard Evaluasi RAGAS →
        </NuxtLink>
      </div>

      <div v-if="overview" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 pt-2">
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Dokumen Terindeks</p>
          <p class="text-lg font-bold text-forest-800">{{ overview.counts.documents_indexed }}/{{ overview.counts.documents_total }}</p>
        </div>
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Vektor Qdrant (384-dim)</p>
          <p class="text-lg font-bold text-charcoal-900">{{ overview.index_telemetry.dense_vectors_count }}</p>
        </div>
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Segmen Sparse BM25</p>
          <p class="text-lg font-bold text-charcoal-900">{{ overview.index_telemetry.sparse_bm25_chunks_count }}</p>
        </div>
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Dokumen Terverifikasi</p>
          <p class="text-lg font-bold text-forest-700">{{ overview.counts.documents_verified }}</p>
        </div>
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Pengguna Terdaftar</p>
          <p class="text-lg font-bold text-charcoal-900">{{ overview.counts.users_total }}</p>
        </div>
        <div class="p-3 rounded-xl bg-gray-50 border border-gray-200">
          <p class="text-[11px] text-gray-500">Memori & Mode LLM</p>
          <p class="text-xs font-bold text-charcoal-900 mt-1 truncate">
            RAM {{ overview.system_health.memory_used_percent }}% · {{ overview.active_llm_mode }}
          </p>
        </div>
      </div>
    </header>

    <!-- Admin Section Tabs -->
    <div class="flex flex-wrap gap-2 border-b border-gray-200 pb-2">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        type="button"
        class="px-3.5 py-2 rounded-lg text-xs font-semibold transition"
        :class="activeTab === tab.key ? 'bg-forest-700 text-white' : 'bg-white border border-gray-200 text-charcoal-700 hover:bg-gray-50'"
        @click="activeTab = tab.key"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- TAB 1: Document Ingestion & Knowledge Governance -->
    <section v-if="activeTab === 'knowledge'" class="space-y-6">
      <!-- Upload Form (PDF / DOCX / TXT) -->
      <form class="vidya-card p-6 space-y-4" @submit.prevent="handleDocumentUpload">
        <h2 class="text-base font-bold text-charcoal-900">
          Unggah & Indeks Dokumen Pengetahuan Baru (PDF, DOCX, TXT)
        </h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Berkas Dokumen (Maks. 25 MB)</label>
            <input type="file" accept=".pdf,.docx,.txt" required class="vidya-input py-1.5 text-xs" @change="onFileSelected" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Judul Pustaka</label>
            <input v-model="uploadForm.title" type="text" required placeholder="Judul resmi dokumen..." class="vidya-input" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Kategori Pustaka</label>
            <select v-model="uploadForm.category" class="vidya-input">
              <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Pilar Tri Hita Karana</label>
            <select v-model="uploadForm.primary_pillar" class="vidya-input">
              <option value="auto">Klasifikasi Otomatis</option>
              <option value="parahyangan">Parahyangan</option>
              <option value="pawongan">Pawongan</option>
              <option value="palemahan">Palemahan</option>
              <option value="general">Umum / Integratif</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Tipe Tata Kelola Sumber</label>
            <select v-model="uploadForm.source_type" class="vidya-input">
              <option value="primary_scripture">Pustaka Suci Primer (Sruti/Smrti)</option>
              <option value="academic_interpretation">Kajian Akademik</option>
              <option value="traditional_lontar">Naskah Lontar Tradisional</option>
              <option value="customary_guideline">Pedoman & Adat Kontekstual</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Penulis / Penyusun</label>
            <input v-model="uploadForm.author" type="text" placeholder="Nama penulis/institusi" class="vidya-input" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Tahun Publikasi</label>
            <input v-model.number="uploadForm.publication_year" type="number" placeholder="2025" class="vidya-input" />
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Ringkasan Dokumen</label>
            <input v-model="uploadForm.summary" type="text" placeholder="Deskripsi singkat isi..." class="vidya-input" />
          </div>
          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1">Catatan Provenance / Asal-Usul</label>
            <input v-model="uploadForm.provenance_notes" type="text" placeholder="Keterangan edisi / terjemahan..." class="vidya-input" />
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
          <label class="flex items-center gap-2 text-xs cursor-pointer">
            <input v-model="uploadForm.is_local_customary" type="checkbox" class="accent-forest-700" />
            <span>Tandai sebagai praktik kearifan adat lokal kontekstual (<em>Desa-Kala-Patra</em>)</span>
          </label>
          <button type="submit" :disabled="uploading" class="vidya-btn-primary text-xs">
            <Loader2 v-if="uploading" class="w-4 h-4 animate-spin" />
            <span>{{ uploading ? 'Mengekstrak, Chunking & Mengindeks BGE-M3...' : 'Unggah & Proses ke Basis Pengetahuan' }}</span>
          </button>
        </div>
      </form>

      <!-- Indexed Documents Table -->
      <div class="vidya-card p-6 space-y-4">
        <h2 class="text-base font-bold text-charcoal-900">Daftar Dokumen & Status Indeks Pengetahuan</h2>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left">
            <thead class="text-gray-500 border-b border-gray-200">
              <tr>
                <th class="py-2 pr-3">Judul & Kategori</th>
                <th class="py-2 px-2">Pilar</th>
                <th class="py-2 px-2">Indeks & Segmen</th>
                <th class="py-2 px-2">Status Verifikasi</th>
                <th class="py-2 pl-2 text-right">Tindakan</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100">
              <tr v-for="d in documents" :key="d.id">
                <td class="py-3 pr-3">
                  <p class="font-bold text-charcoal-900">{{ d.title }}</p>
                  <p class="text-[11px] text-gray-500">{{ d.category }} · {{ d.file_type.toUpperCase() }} ({{ d.page_count }} Hal.)</p>
                </td>
                <td class="py-3 px-2"><PillarBadge :pillar="d.primary_pillar" /></td>
                <td class="py-3 px-2">
                  <span
                    class="px-2 py-0.5 rounded-full text-[10px] font-semibold"
                    :class="d.indexing_status === 'indexed' ? 'bg-forest-100 text-forest-800' : 'bg-red-100 text-red-700'"
                  >
                    {{ d.indexing_status }} ({{ d.indexing_progress }}%) · {{ d.chunk_count }} chunk
                  </span>
                </td>
                <td class="py-3 px-2">
                  <select
                    :value="d.verification_status"
                    class="border border-gray-200 rounded px-2 py-1 text-[11px] bg-white"
                    @change="changeVerification(d.id, ($event.target as HTMLSelectElement).value)"
                  >
                    <option value="pending">Pending</option>
                    <option value="verified">Verified</option>
                    <option value="expert_reviewed">Expert Reviewed</option>
                    <option value="flagged">Flagged</option>
                  </select>
                </td>
                <td class="py-3 pl-2 text-right space-x-1.5">
                  <button
                    v-if="isAdmin"
                    type="button"
                    class="px-2 py-1 rounded border border-gray-200 hover:bg-gray-50 text-[11px]"
                    @click="reindexDoc(d.id)"
                  >
                    Re-Index
                  </button>
                  <button
                    v-if="isAdmin"
                    type="button"
                    class="px-2 py-1 rounded border border-red-200 text-red-600 hover:bg-red-50 text-[11px]"
                    @click="deleteDoc(d.id)"
                  >
                    Hapus
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 2: Live Retrieval Tester & RAG Configuration -->
    <section v-if="activeTab === 'rag'" class="grid grid-cols-1 lg:grid-cols-12 gap-5">
      <!-- Live Hybrid Retrieval Tester -->
      <div class="lg:col-span-7 vidya-card p-6 space-y-4">
        <h2 class="text-base font-bold text-charcoal-900">
          Pengujian Langsung Hybrid Retrieval (Dense BGE-M3 + Sparse BM25 + Cross-Encoder)
        </h2>
        <form class="flex gap-2" @submit.prevent="runRetrievalTest">
          <input
            v-model="testQuery"
            type="text"
            required
            placeholder="Masukkan kueri uji, misal: Apa makna Tat Twam Asi dalam Chandogya Upanishad?"
            class="vidya-input flex-1"
          />
          <button type="submit" :disabled="testingRetrieval" class="vidya-btn-primary text-xs">
            Uji Retrieval
          </button>
        </form>

        <div v-if="retrievalResult" class="space-y-3 pt-2">
          <div class="p-3 rounded-xl bg-gray-50 border border-gray-200 text-xs space-y-1">
            <p><strong>Intent:</strong> {{ retrievalResult.query_analysis.intent }} · <strong>Pilar:</strong> {{ retrievalResult.query_analysis.pillar }} · <strong>Topik:</strong> {{ retrievalResult.query_analysis.topic }}</p>
            <p v-if="retrievalResult.query_analysis.expanded_terms?.length">
              <strong>Ekspansi Kueri:</strong> {{ retrievalResult.query_analysis.expanded_terms.join(' | ') }}
            </p>
            <p>
              <strong>Kandidat:</strong> Dense={{ retrievalResult.diagnostics.dense_hits_count }}, BM25={{ retrievalResult.diagnostics.sparse_hits_count }}, RRF Fused={{ retrievalResult.diagnostics.fused_candidates_count }}
            </p>
          </div>

          <div
            v-for="(hit, idx) in retrievalResult.results"
            :key="hit.chunk_id"
            class="p-3.5 rounded-xl border border-gray-200 space-y-1.5 text-xs"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="font-bold text-forest-800">#{{ idx + 1 }} {{ hit.title }} (Hal. {{ hit.page_number }})</span>
              <span class="font-mono text-[11px] px-2 py-0.5 rounded bg-forest-50 text-forest-800">
                Rerank={{ hit.rerank_score }} | Dense={{ hit.dense_score }} | RRF={{ hit.rrf_score }}
              </span>
            </div>
            <p class="text-charcoal-700 leading-relaxed">{{ hit.compressed_content }}</p>
          </div>
        </div>
      </div>

      <!-- RAG Pipeline Configuration Editor -->
      <form v-if="ragConfig" class="lg:col-span-5 vidya-card p-6 space-y-3.5" @submit.prevent="saveRagConfig">
        <h2 class="text-base font-bold text-charcoal-900">Konfigurasi Pipeline Advanced RAG</h2>
        <div class="grid grid-cols-2 gap-3 text-xs">
          <div>
            <label class="block font-semibold mb-1">Top-K Dense (BGE-M3)</label>
            <input v-model.number="ragConfig.top_k_dense" type="number" min="2" max="30" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Top-K Sparse (BM25)</label>
            <input v-model.number="ragConfig.top_k_sparse" type="number" min="2" max="30" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Top-K Reranker</label>
            <input v-model.number="ragConfig.top_k_rerank" type="number" min="1" max="15" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Ambang Relevansi</label>
            <input v-model.number="ragConfig.relevance_threshold" type="number" step="0.02" min="0" max="0.9" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Ukuran Chunk (Char)</label>
            <input v-model.number="ragConfig.chunk_size" type="number" min="250" max="2000" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Overlap Chunk</label>
            <input v-model.number="ragConfig.chunk_overlap" type="number" min="30" max="400" class="vidya-input py-1.5" />
          </div>
          <div>
            <label class="block font-semibold mb-1">Provider LLM</label>
            <select v-model="ragConfig.llm_provider" class="vidya-input py-1.5 text-xs">
              <option value="auto">Auto-Detect</option>
              <option value="openai">OpenAI / Compatible</option>
              <option value="groq">Groq</option>
              <option value="anthropic">Anthropic</option>
              <option value="ollama">Ollama Lokal</option>
              <option value="extractive">Extractive Grounded</option>
            </select>
          </div>
          <div>
            <label class="block font-semibold mb-1">Temperatur Generasi</label>
            <input v-model.number="ragConfig.temperature" type="number" step="0.05" min="0" max="1" class="vidya-input py-1.5" />
          </div>
        </div>

        <div class="space-y-1.5 text-xs pt-1">
          <label class="flex items-center gap-2">
            <input v-model="ragConfig.enable_query_expansion" type="checkbox" class="accent-forest-700" />
            <span>Aktifkan Ekspansi Terminologi Filosofis Hindu</span>
          </label>
          <label class="flex items-center gap-2">
            <input v-model="ragConfig.enable_reranking" type="checkbox" class="accent-forest-700" />
            <span>Aktifkan Cross-Encoder Reranking</span>
          </label>
          <label class="flex items-center gap-2">
            <input v-model="ragConfig.enable_contextual_compression" type="checkbox" class="accent-forest-700" />
            <span>Aktifkan Kompresi Kontekstual</span>
          </label>
          <label class="flex items-center gap-2">
            <input v-model="ragConfig.enable_answer_validation" type="checkbox" class="accent-forest-700" />
            <span>Aktifkan Validasi Klaim & Sitasi Pasca-Generasi</span>
          </label>
          <label class="flex items-center gap-2">
            <input v-model="ragConfig.strict_verified_only" type="checkbox" class="accent-forest-700" />
            <span>Hanya Gunakan Dokumen Berstatus Terverifikasi / Pakar</span>
          </label>
        </div>

        <button v-if="isAdmin" type="submit" class="vidya-btn-primary w-full text-xs">
          Simpan Konfigurasi RAG
        </button>
      </form>
    </section>

    <!-- TAB 3: Educational Content & Assessment Management -->
    <section v-if="activeTab === 'content'" class="grid grid-cols-1 lg:grid-cols-2 gap-5">
      <form class="vidya-card p-6 space-y-3" @submit.prevent="createNewTopic">
        <h2 class="text-base font-bold text-charcoal-900">Tambah Topik Pembelajaran Tri Hita Karana</h2>
        <div class="grid grid-cols-2 gap-3">
          <select v-model="topicForm.pillar" class="vidya-input text-xs">
            <option value="parahyangan">Parahyangan</option>
            <option value="pawongan">Pawongan</option>
            <option value="palemahan">Palemahan</option>
          </select>
          <select v-model="topicForm.difficulty" class="vidya-input text-xs">
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </div>
        <input v-model="topicForm.title" type="text" required placeholder="Judul Topik..." class="vidya-input text-xs" />
        <input v-model="topicForm.subtitle" type="text" required placeholder="Subjudul Ringkas..." class="vidya-input text-xs" />
        <textarea v-model="topicForm.introduction" rows="2" required placeholder="Pengantar Pembelajaran..." class="vidya-input text-xs" />
        <textarea v-model="topicForm.concept_explanation" rows="3" required placeholder="Penjelasan Konsep Lengkap..." class="vidya-input text-xs" />
        <button type="submit" class="vidya-btn-primary text-xs">Publikasikan Topik Baru</button>
      </form>

      <!-- Privacy-Controlled Conversation Monitoring -->
      <div v-if="isAdmin" class="vidya-card p-6 space-y-3">
        <h2 class="text-base font-bold text-charcoal-900">Monitoring Topik Percakapan (Kontrol Privasi)</h2>
        <p class="text-[11px] text-gray-500 bg-gray-50 p-2.5 rounded-lg border border-gray-200">
          {{ convMonitor.privacy_policy }} (Dikecualikan opt-out: {{ convMonitor.opted_out_excluded_count }})
        </p>
        <div class="space-y-2 max-h-80 overflow-y-auto">
          <div
            v-for="cm in convMonitor.conversations"
            :key="cm.id"
            class="p-3 rounded-xl border border-gray-200 text-xs flex items-center justify-between gap-2"
          >
            <div class="min-w-0">
              <p class="font-bold text-charcoal-900 truncate">{{ cm.topic_summary }}</p>
              <p class="text-[11px] text-gray-500">
                {{ cm.anonymized_learner_id }} · {{ cm.turn_count }} pesan · {{ cm.last_latency_ms || '-' }} ms
              </p>
            </div>
            <PillarBadge :pillar="cm.primary_pillar" />
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 4: User & Role Management -->
    <section v-if="activeTab === 'users' && isAdmin" class="vidya-card p-6 space-y-4">
      <h2 class="text-base font-bold text-charcoal-900">Manajemen Pengguna & Otorisasi Peran (RBAC)</h2>
      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left">
          <thead class="text-gray-500 border-b border-gray-200">
            <tr>
              <th class="py-2">Nama & Email</th>
              <th class="py-2">Tingkat</th>
              <th class="py-2">Peran</th>
              <th class="py-2">Status</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="u in users" :key="u.id">
              <td class="py-2.5">
                <p class="font-bold text-charcoal-900">{{ u.full_name }}</p>
                <p class="text-[11px] text-gray-500">{{ u.email }}</p>
              </td>
              <td class="py-2.5 capitalize">{{ u.knowledge_level }}</td>
              <td class="py-2.5">
                <select
                  :value="u.role"
                  class="border border-gray-200 rounded px-2 py-1 bg-white"
                  @change="updateUserRole(u, ($event.target as HTMLSelectElement).value, u.is_active)"
                >
                  <option value="learner">learner</option>
                  <option value="educator">educator</option>
                  <option value="expert_reviewer">expert_reviewer</option>
                  <option value="admin">admin</option>
                </select>
              </td>
              <td class="py-2.5">
                <button
                  type="button"
                  class="px-2.5 py-1 rounded text-[11px] font-semibold"
                  :class="u.is_active ? 'bg-forest-100 text-forest-800' : 'bg-red-100 text-red-700'"
                  @click="updateUserRole(u, u.role, !u.is_active)"
                >
                  {{ u.is_active ? 'Aktif' : 'Nonaktif' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { Loader2 } from 'lucide-vue-next'

const { isAdmin, token } = useAuth()
const { apiBase, apiFetch } = useApi()
const { notify } = useToast()

const activeTab = ref('knowledge')
const tabs = computed(() => {
  const base = [
    { key: 'knowledge', label: 'Basis Pengetahuan & Ingesti' },
    { key: 'rag', label: 'Uji Retrieval & Konfigurasi RAG' },
    { key: 'content', label: 'Kurikulum & Monitoring' }
  ]
  if (isAdmin.value) base.push({ key: 'users', label: 'Manajemen Pengguna' })
  return base
})

const categories = [
  'Hindu scriptures',
  'Bhagavad Gita',
  'Upanishads',
  'Hindu philosophy',
  'Tri Hita Karana literature',
  'Balinese cultural knowledge',
  'Traditional wisdom and Lontar',
  'Religious and customary guidelines',
  'Academic journals and research'
]

const overview = ref<any>(null)
const documents = ref<any[]>([])
const ragConfig = ref<any>(null)
const users = ref<any[]>([])
const convMonitor = ref<any>({ privacy_policy: '', opted_out_excluded_count: 0, conversations: [] })

const selectedFile = ref<File | null>(null)
const uploading = ref(false)
const uploadForm = reactive({
  title: '',
  category: 'Tri Hita Karana literature',
  primary_pillar: 'auto',
  source_type: 'academic_interpretation',
  author: '',
  publication_year: 2025,
  summary: '',
  provenance_notes: '',
  is_local_customary: false
})

const testQuery = ref('Bagaimana penerapan ketiga pilar Tri Hita Karana pada sistem Subak?')
const testingRetrieval = ref(false)
const retrievalResult = ref<any>(null)

const topicForm = reactive({
  pillar: 'parahyangan',
  difficulty: 'beginner',
  title: '',
  subtitle: '',
  introduction: '',
  concept_explanation: ''
})

const onFileSelected = (e: Event) => {
  const files = (e.target as HTMLInputElement).files
  if (files && files[0]) {
    selectedFile.value = files[0]
    if (!uploadForm.title) {
      uploadForm.title = files[0].name.replace(/\.[^/.]+$/, '').replace(/[_-]+/g, ' ')
    }
  }
}

const loadAdminData = async () => {
  try {
    const [ov, docs, cfg] = await Promise.all([
      apiFetch('/admin/overview'),
      apiFetch('/admin/documents'),
      apiFetch('/admin/rag/config')
    ])
    overview.value = ov
    documents.value = docs
    ragConfig.value = cfg

    if (isAdmin.value) {
      const [uList, cMon] = await Promise.all([
        apiFetch('/admin/users'),
        apiFetch('/admin/conversations')
      ])
      users.value = uList
      convMonitor.value = cMon
    }
  } catch (err: any) {
    notify(err.message || 'Gagal memuat data administrator.', 'error')
  }
}

const handleDocumentUpload = async () => {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    fd.append('title', uploadForm.title)
    fd.append('category', uploadForm.category)
    fd.append('primary_pillar', uploadForm.primary_pillar)
    fd.append('source_type', uploadForm.source_type)
    fd.append('is_local_customary', String(uploadForm.is_local_customary))
    if (uploadForm.author) fd.append('author', uploadForm.author)
    if (uploadForm.publication_year) fd.append('publication_year', String(uploadForm.publication_year))
    if (uploadForm.summary) fd.append('summary', uploadForm.summary)
    if (uploadForm.provenance_notes) fd.append('provenance_notes', uploadForm.provenance_notes)

    const res = await fetch(`${apiBase}/admin/documents/upload`, {
      method: 'POST',
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
      body: fd
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || 'Gagal mengunggah dokumen.')

    notify(data.message, 'success')
    uploadForm.title = ''
    uploadForm.summary = ''
    await loadAdminData()
  } catch (err: any) {
    notify(err.message || 'Gagal memproses dokumen.', 'error')
  } finally {
    uploading.value = false
  }
}

const changeVerification = async (docId: string, statusVal: string) => {
  try {
    await apiFetch(`/admin/documents/${docId}/verify`, {
      method: 'PATCH',
      bodyObj: { verification_status: statusVal }
    })
    notify('Status verifikasi dokumen diperbarui.', 'success')
    await loadAdminData()
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

const reindexDoc = async (docId: string) => {
  try {
    await apiFetch(`/admin/documents/${docId}/reindex`, { method: 'POST' })
    notify('Dokumen berhasil diindeks ulang.', 'success')
    await loadAdminData()
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

const deleteDoc = async (docId: string) => {
  try {
    const res = await apiFetch(`/admin/documents/${docId}`, { method: 'DELETE' })
    notify(res.message, 'info')
    await loadAdminData()
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

const runRetrievalTest = async () => {
  testingRetrieval.value = true
  try {
    retrievalResult.value = await apiFetch('/admin/rag/test-retrieval', {
      method: 'POST',
      bodyObj: { query: testQuery.value, top_k: 5 }
    })
  } catch (err: any) {
    notify(err.message, 'error')
  } finally {
    testingRetrieval.value = false
  }
}

const saveRagConfig = async () => {
  try {
    await apiFetch('/admin/rag/config', {
      method: 'PATCH',
      bodyObj: ragConfig.value
    })
    notify('Konfigurasi Advanced RAG disimpan.', 'success')
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

const createNewTopic = async () => {
  try {
    await apiFetch('/admin/content/topics', {
      method: 'POST',
      bodyObj: topicForm
    })
    topicForm.title = ''
    topicForm.subtitle = ''
    topicForm.introduction = ''
    topicForm.concept_explanation = ''
    notify('Topik pembelajaran baru berhasil ditambahkan!', 'success')
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

const updateUserRole = async (u: any, role: string, is_active: boolean) => {
  try {
    await apiFetch(`/admin/users/${u.id}`, {
      method: 'PATCH',
      bodyObj: { role, is_active }
    })
    notify('Hak akses pengguna diperbarui.', 'success')
    await loadAdminData()
  } catch (err: any) {
    notify(err.message, 'error')
  }
}

onMounted(loadAdminData)
</script>
