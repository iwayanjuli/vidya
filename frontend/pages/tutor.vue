<template>
  <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
    <!-- Left Sidebar: Conversation History & Settings -->
    <aside class="lg:col-span-3 vidya-card p-4 space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-sm font-bold text-charcoal-900">Riwayat Diskusi</h2>
        <button type="button" class="vidya-btn-primary px-2.5 py-1.5 text-xs" @click="startNewConversation">
          <Plus class="w-3.5 h-3.5" />
          Baru
        </button>
      </div>

      <!-- Knowledge Level & Pillar Filter -->
      <div class="space-y-2.5 pt-1 border-t border-gray-100">
        <div>
          <label class="block text-[11px] font-semibold text-gray-500 mb-1">Adaptasi Tingkat Penjelasan</label>
          <select v-model="selectedLevel" class="vidya-input py-1.5 text-xs">
            <option value="beginner">Pemula (Bahasa Pengantar)</option>
            <option value="intermediate">Menengah (Konseptual)</option>
            <option value="advanced">Lanjut (Filosofis & Tekstual)</option>
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-semibold text-gray-500 mb-1">Fokus Pilar (Opsional)</label>
          <select v-model="pillarFilter" class="vidya-input py-1.5 text-xs">
            <option value="">Otomatis (Klasifikasi AI)</option>
            <option value="parahyangan">Parahyangan</option>
            <option value="pawongan">Pawongan</option>
            <option value="palemahan">Palemahan</option>
          </select>
        </div>
      </div>

      <!-- Conversation List -->
      <div class="space-y-1.5 max-h-96 overflow-y-auto pt-2 border-t border-gray-100">
        <div v-if="conversations.length === 0" class="text-xs text-gray-400 py-6 text-center">
          Belum ada percakapan tersimpan.
        </div>
        <div
          v-for="c in conversations"
          :key="c.id"
          class="group flex items-start justify-between gap-2 p-2.5 rounded-lg cursor-pointer text-xs transition"
          :class="activeConversationId === c.id ? 'bg-forest-50 border border-forest-200' : 'hover:bg-gray-50 border border-transparent'"
          @click="selectConversation(c.id)"
        >
          <div class="min-w-0">
            <p class="font-semibold text-charcoal-900 truncate">{{ c.title }}</p>
            <p class="text-[10px] text-gray-500 capitalize mt-0.5">{{ c.primary_pillar }}</p>
          </div>
          <button
            type="button"
            class="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-600 p-1"
            title="Hapus percakapan"
            @click.stop="removeConversation(c.id)"
          >
            <Trash2 class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </aside>

    <!-- Main Conversational RAG Studio -->
    <section class="lg:col-span-9 vidya-card flex flex-col min-h-[76vh]">
      <!-- Studio Header -->
      <div class="px-5 py-4 border-b border-gray-100 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div class="flex items-center gap-2">
            <h1 class="text-base font-bold text-charcoal-900">VIDYA AI Tutor</h1>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-forest-50 text-forest-700 border border-forest-200">
              12-Stage Advanced RAG
            </span>
          </div>
          <p class="text-xs text-gray-500 mt-0.5">
            Jawaban terstruktur berbasis sumber pustaka terverifikasi (Multilingual MiniLM + BM25 Hybrid Retrieval + Cross-Encoder Reranker).
          </p>
        </div>

        <button
          v-if="messages.length >= 2 && !streaming"
          type="button"
          class="vidya-btn-secondary text-xs py-1.5 px-3"
          @click="handleRegenerate"
        >
          <RefreshCw class="w-3.5 h-3.5" />
          Regenerasi Jawaban
        </button>
      </div>

      <!-- Messages Stream -->
      <div ref="chatScrollEl" class="flex-1 p-5 space-y-5 overflow-y-auto max-h-[60vh]">
        <!-- Empty State Starter Prompts -->
        <div v-if="messages.length === 0" class="py-6 space-y-5">
          <div class="max-w-xl mx-auto text-center space-y-2">
            <div class="w-11 h-11 rounded-xl bg-forest-50 border border-forest-200 text-forest-700 flex items-center justify-center mx-auto">
              <Sparkles class="w-5 h-5" />
            </div>
            <h2 class="text-lg font-bold text-charcoal-900">Apa yang ingin Anda pelajari hari ini?</h2>
            <p class="text-xs text-gray-500 leading-relaxed">
              Tanyakan konsep filosofis Hindu, keterkaitan Tri Hita Karana, makna sloka pustaka suci, maupun solusi etis bagi persoalan sosial dan lingkungan. VIDYA tidak pernah mengarang kutipan kitab suci di luar basis pengetahuan terverifikasi.
            </p>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div
              v-for="(qList, pKey) in starterByPillar"
              :key="pKey"
              class="p-3.5 rounded-xl border border-gray-200 bg-gray-50/40 space-y-2"
            >
              <PillarBadge :pillar="pKey" />
              <button
                v-for="(q, idx) in qList"
                :key="idx"
                type="button"
                class="block w-full text-left text-xs p-2.5 rounded-lg bg-white border border-gray-200 hover:border-forest-600 hover:text-forest-800 transition"
                @click="submitPrompt(q)"
              >
                {{ q }}
              </button>
            </div>
          </div>
        </div>

        <!-- Conversation Turns -->
        <div v-for="msg in messages" :key="msg.id" class="space-y-2">
          <!-- User Bubble -->
          <div v-if="msg.role === 'user'" class="flex justify-end">
            <div class="max-w-2xl px-4 py-3 rounded-2xl rounded-tr-sm bg-forest-700 text-white text-sm leading-relaxed shadow-sm">
              {{ msg.content }}
            </div>
          </div>

          <!-- Assistant Grounded Response Card -->
          <div v-else class="border border-gray-200 rounded-2xl p-5 bg-white space-y-4 shadow-sm">
            <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-gray-100">
              <div class="flex flex-wrap items-center gap-2">
                <span class="text-xs font-bold text-forest-800">VIDYA Tutor</span>
                <PillarBadge v-if="msg.pillar" :pillar="msg.pillar" />
                <span v-if="msg.topic" class="text-[11px] px-2 py-0.5 rounded bg-gray-100 text-gray-600">
                  {{ msg.topic }}
                </span>
              </div>

              <div class="flex items-center gap-1.5">
                <button
                  type="button"
                  class="p-1.5 rounded-lg text-gray-500 hover:text-forest-700 hover:bg-gray-100 text-xs inline-flex items-center gap-1"
                  title="Salin jawaban"
                  @click="copyText(msg.content)"
                >
                  <Copy class="w-3.5 h-3.5" />
                  <span class="text-[11px]">Salin</span>
                </button>
                <button
                  v-if="msg.rag_trace"
                  type="button"
                  class="p-1.5 rounded-lg text-gray-500 hover:text-forest-700 hover:bg-gray-100 text-xs inline-flex items-center gap-1"
                  @click="msg.showTrace = !msg.showTrace"
                >
                  <Activity class="w-3.5 h-3.5" />
                  <span class="text-[11px]">{{ msg.showTrace ? 'Tutup Trace' : 'Trace RAG' }}</span>
                </button>
              </div>
            </div>

            <!-- Markdown Educational Content -->
            <MarkdownRenderer :content="msg.content" />

            <!-- Verified Source Citations Accordion -->
            <div v-if="msg.citations && msg.citations.length" class="pt-3 border-t border-gray-100">
              <p class="text-xs font-semibold text-charcoal-800 mb-2 flex items-center gap-1.5">
                <BookMarked class="w-3.5 h-3.5 text-forest-700" />
                Sitasi Dokumen & Referensi Halaman ({{ msg.citations.length }})
              </p>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                <div
                  v-for="cit in msg.citations"
                  :key="cit.ref_id"
                  class="p-3 rounded-xl bg-gray-50 border border-gray-200 text-xs space-y-1"
                >
                  <div class="flex items-center justify-between gap-2">
                    <span class="font-bold text-forest-800">[{{ cit.ref_id }}] {{ cit.title }}</span>
                    <span class="text-[10px] px-1.5 py-0.5 rounded bg-white border border-gray-200 shrink-0">
                      Hal. {{ cit.page_number }} · Skor {{ cit.relevance_score }}
                    </span>
                  </div>
                  <p class="text-[11px] text-gray-500">
                    {{ cit.category }} · Status: <span class="font-medium text-forest-700">{{ cit.verification_status }}</span>
                    <span v-if="cit.is_local_customary" class="text-gold-700"> · Kearifan Adat Lokal</span>
                  </p>
                  <p class="text-[11px] text-charcoal-700 line-clamp-2 italic">"{{ cit.excerpt }}"</p>
                </div>
              </div>
            </div>

            <!-- Inspectable 12-Stage RAG Pipeline Trace -->
            <div v-if="msg.showTrace && msg.rag_trace" class="p-3.5 rounded-xl bg-charcoal-900 text-gray-100 text-[11px] font-mono space-y-1.5 overflow-x-auto">
              <p class="text-gold-400 font-semibold">Telemetry Pipeline Advanced RAG ({{ msg.rag_trace.latency_ms }} ms · Mode: {{ msg.rag_trace.provider_mode }})</p>
              <p>Query Terkontekstualisasi: {{ msg.rag_trace.resolved_query }}</p>
              <p v-if="msg.rag_trace.expanded_terms?.length">Ekspansi Terminologi: {{ msg.rag_trace.expanded_terms.join(' | ') }}</p>
              <p v-if="msg.rag_trace.retrieval">
                Hybrid Retrieval: Dense={{ msg.rag_trace.retrieval.dense_hits_count }}, Sparse BM25={{ msg.rag_trace.retrieval.sparse_hits_count }}, RRF={{ msg.rag_trace.retrieval.fused_candidates_count }}, Reranked Top-K={{ msg.rag_trace.retrieval.reranked_kept_count }} (Top Score={{ msg.rag_trace.retrieval.top_rerank_score }})
              </p>
              <p v-if="msg.rag_trace.validation">
                Validasi Klaim & Sitasi: {{ msg.rag_trace.validation.reason }} (Grounding Ratio: {{ msg.rag_trace.validation.grounding_ratio }})
              </p>
            </div>

            <!-- Follow-up Suggested Questions -->
            <div v-if="msg.suggested_questions && msg.suggested_questions.length" class="pt-2 flex flex-wrap gap-2">
              <button
                v-for="(sq, sIdx) in msg.suggested_questions"
                :key="sIdx"
                type="button"
                :disabled="streaming"
                class="text-xs px-3 py-1.5 rounded-full bg-forest-50 text-forest-800 border border-forest-200 hover:bg-forest-100 transition text-left"
                @click="submitPrompt(sq)"
              >
                + {{ sq }}
              </button>
            </div>
          </div>
        </div>

        <!-- Streaming Indicator -->
        <div v-if="streaming" class="flex items-center gap-2 text-xs text-forest-700 font-medium px-2">
          <Loader2 class="w-4 h-4 animate-spin" />
          <span>Menjalankan Hybrid Retrieval (BGE-M3 + BM25), Cross-Encoder Reranking & Validasi Sitasi...</span>
        </div>
      </div>

      <!-- Input Composer -->
      <form class="p-4 border-t border-gray-100 bg-gray-50/50 rounded-b-xl" @submit.prevent="handleFormSubmit">
        <div class="flex gap-2.5">
          <input
            v-model="queryInput"
            type="text"
            :disabled="streaming"
            placeholder="Ajukan pertanyaan tentang Tri Hita Karana, pustaka suci Hindu, etika sosial, atau pelestarian alam..."
            class="vidya-input flex-1"
          />
          <button type="submit" :disabled="streaming || !queryInput.trim()" class="vidya-btn-primary px-5">
            <Send class="w-4 h-4" />
            <span class="hidden sm:inline">Kirim</span>
          </button>
        </div>
      </form>
    </section>
  </div>
</template>

<script setup lang="ts">
import {
  Plus,
  Trash2,
  RefreshCw,
  Sparkles,
  Copy,
  Activity,
  BookMarked,
  Loader2,
  Send
} from 'lucide-vue-next'

const route = useRoute()
const { user } = useAuth()
const { apiFetch, apiStreamTutor } = useApi()
const { notify } = useToast()

const conversations = ref<any[]>([])
const activeConversationId = ref<string | null>(null)
const messages = ref<any[]>([])
const queryInput = ref('')
const streaming = ref(false)
const selectedLevel = ref(user.value?.knowledge_level || 'intermediate')
const pillarFilter = ref('')
const starterByPillar = ref<Record<string, string[]>>({})
const chatScrollEl = ref<HTMLElement | null>(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (chatScrollEl.value) {
      chatScrollEl.value.scrollTop = chatScrollEl.value.scrollHeight
    }
  })
}

const loadConversations = async () => {
  conversations.value = await apiFetch('/tutor/conversations')
}

const selectConversation = async (cid: string) => {
  activeConversationId.value = cid
  const detail = await apiFetch(`/tutor/conversations/${cid}`)
  selectedLevel.value = detail.knowledge_level || selectedLevel.value
  messages.value = detail.messages.map((m: any) => ({ ...m, showTrace: false }))
  scrollToBottom()
}

const startNewConversation = () => {
  activeConversationId.value = null
  messages.value = []
}

const removeConversation = async (cid: string) => {
  await apiFetch(`/tutor/conversations/${cid}`, { method: 'DELETE' })
  if (activeConversationId.value === cid) {
    startNewConversation()
  }
  await loadConversations()
  notify('Percakapan dihapus.', 'info')
}

const submitPrompt = async (promptText: string) => {
  const q = promptText.trim()
  if (!q || streaming.value) return
  queryInput.value = ''
  streaming.value = true

  const tempUserMsg = {
    id: `u-${Date.now()}`,
    role: 'user',
    content: q
  }
  const tempAssistantMsg = reactive({
    id: `a-${Date.now()}`,
    role: 'assistant',
    content: '',
    pillar: pillarFilter.value || 'general',
    topic: '',
    citations: [] as any[],
    suggested_questions: [] as string[],
    rag_trace: null as any,
    showTrace: false
  })

  messages.value.push(tempUserMsg, tempAssistantMsg)
  scrollToBottom()

  try {
    await apiStreamTutor(
      {
        query: q,
        conversation_id: activeConversationId.value,
        knowledge_level: selectedLevel.value,
        pillar_filter: pillarFilter.value || null
      },
      {
        onMeta: (meta) => {
          activeConversationId.value = meta.conversation_id
          tempAssistantMsg.id = meta.message_id
          tempAssistantMsg.pillar = meta.detected_pillar
          tempAssistantMsg.topic = meta.detected_topic
        },
        onToken: (delta) => {
          tempAssistantMsg.content += delta
          scrollToBottom()
        },
        onDone: (done) => {
          tempAssistantMsg.content = done.answer_markdown
          tempAssistantMsg.citations = done.citations || []
          tempAssistantMsg.suggested_questions = done.suggested_questions || []
          tempAssistantMsg.rag_trace = done.rag_trace
        }
      }
    )
    await loadConversations()
  } catch (err: any) {
    notify(err.message || 'Gagal memproses pertanyaan AI Tutor.', 'error')
  } finally {
    streaming.value = false
    scrollToBottom()
  }
}

const handleFormSubmit = () => {
  submitPrompt(queryInput.value)
}

const handleRegenerate = async () => {
  if (!activeConversationId.value || streaming.value) return
  streaming.value = true
  try {
    const res = await apiFetch('/tutor/regenerate', {
      method: 'POST',
      bodyObj: {
        conversation_id: activeConversationId.value,
        knowledge_level: selectedLevel.value
      }
    })
    await selectConversation(res.conversation_id)
    notify('Jawaban berhasil diregenerasi.', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal meregenerasi jawaban.', 'error')
  } finally {
    streaming.value = false
  }
}

const copyText = async (txt: string) => {
  if (import.meta.client && navigator.clipboard) {
    await navigator.clipboard.writeText(txt)
    notify('Jawaban disalin ke papan klip.', 'success')
  }
}

onMounted(async () => {
  try {
    const [, starters] = await Promise.all([
      loadConversations(),
      apiFetch('/tutor/suggested-questions')
    ])
    starterByPillar.value = starters.featured_by_pillar || {}

    if (route.query.cid) {
      await selectConversation(String(route.query.cid))
    } else if (route.query.q) {
      await submitPrompt(String(route.query.q))
    }
  } catch (err: any) {
    notify(err.message || 'Gagal memuat modul AI Tutor.', 'error')
  }
})
</script>
