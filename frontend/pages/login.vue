<template>
  <div class="min-h-screen bg-white flex flex-col lg:flex-row">
    <!-- Left Editorial Philosophy Column -->
    <div class="lg:w-5/12 bg-forest-800 text-white p-8 lg:p-12 flex flex-col justify-between">
      <div>
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-white/10 border border-white/20 flex items-center justify-center font-serif font-bold text-xl text-gold-400">
            V
          </div>
          <div>
            <h1 class="text-xl font-bold tracking-tight">VIDYA</h1>
            <p class="text-xs text-forest-100/80">Virtual Hindu Learning Platform</p>
          </div>
        </div>

        <div class="mt-12 space-y-5">
          <span class="inline-block px-3 py-1 rounded-full text-xs font-medium bg-white/10 text-gold-400 border border-gold-400/25">
            Advanced RAG Educational Ecosystem
          </span>
          <h2 class="text-2xl lg:text-3xl font-bold leading-snug">
            Empowering Tri Hita Karana Through Intelligent Education.
          </h2>
          <p class="text-sm text-forest-100/85 leading-relaxed">
            Ekosistem pembelajaran digital Agama Hindu yang terintegrasi, kontekstual, dan berlandaskan sumber pustaka terverifikasi melalui tiga pilar keharmonisan hidup:
          </p>

          <div class="space-y-3 pt-2">
            <div class="p-3.5 rounded-xl bg-white/5 border border-white/10">
              <p class="text-xs font-semibold text-gold-400 uppercase tracking-wider">Parahyangan</p>
              <p class="text-xs text-forest-100/85 mt-1">Harmoni spiritual antara manusia dengan Tuhan Yang Maha Esa melalui Tattwa, Sraddha, dan Bhakti.</p>
            </div>
            <div class="p-3.5 rounded-xl bg-white/5 border border-white/10">
              <p class="text-xs font-semibold text-emerald-300 uppercase tracking-wider">Pawongan</p>
              <p class="text-xs text-forest-100/85 mt-1">Harmoni etis antarmanusia berlandaskan Tat Twam Asi, Ahimsa, Susila, dan gotong royong.</p>
            </div>
            <div class="p-3.5 rounded-xl bg-white/5 border border-white/10">
              <p class="text-xs font-semibold text-sage-200 uppercase tracking-wider">Palemahan</p>
              <p class="text-xs text-forest-100/85 mt-1">Harmoni ekologis manusia dengan alam melalui kearifan Subak, Tumpek Wariga, dan hidup berkelanjutan.</p>
            </div>
          </div>
        </div>
      </div>

      <p class="text-xs text-forest-200/70 mt-8 pt-6 border-t border-white/10">
        VIDYA adalah sarana pendukung pendidikan berbasis sumber terverifikasi, bukan pengganti guru agama, sulinggih, atau lembaga keagamaan berwenang.
      </p>
    </div>

    <!-- Right Authentication Form Column -->
    <div class="flex-1 flex items-center justify-center p-6 sm:p-12">
      <div class="max-w-md w-full space-y-6">
        <div>
          <h2 class="text-2xl font-bold text-charcoal-900">
            {{ mode === 'login' ? 'Masuk ke Ruang Belajar VIDYA' : 'Daftar Akun Pembelajar Baru' }}
          </h2>
          <p class="text-sm text-gray-500 mt-1">
            {{ mode === 'login'
              ? 'Lanjutkan perjalanan belajar, diskusi AI Tutor, dan refleksi Dharma Anda.'
              : 'Sesuaikan tingkat pemahaman awal Anda untuk pengalaman belajar yang adaptif.' }}
          </p>
        </div>

        <!-- Mode Tabs -->
        <div class="grid grid-cols-2 p-1 rounded-xl bg-gray-100 border border-gray-200 text-sm font-medium">
          <button
            type="button"
            class="py-2 rounded-lg transition-colors"
            :class="mode === 'login' ? 'bg-white text-forest-800 shadow-sm font-semibold' : 'text-gray-600'"
            @click="mode = 'login'"
          >
            Masuk
          </button>
          <button
            type="button"
            class="py-2 rounded-lg transition-colors"
            :class="mode === 'register' ? 'bg-white text-forest-800 shadow-sm font-semibold' : 'text-gray-600'"
            @click="mode = 'register'"
          >
            Daftar Baru
          </button>
        </div>

        <form class="space-y-4" @submit.prevent="handleSubmit">
          <div v-if="mode === 'register'">
            <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">Nama Lengkap</label>
            <input
              v-model="form.full_name"
              type="text"
              required
              placeholder="Contoh: I Putu Dharma Putra"
              class="vidya-input"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">Alamat Email</label>
            <input
              v-model="form.email"
              type="email"
              required
              placeholder="nama@institusi.edu"
              class="vidya-input"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">Kata Sandi</label>
            <input
              v-model="form.password"
              type="password"
              required
              minlength="8"
              placeholder="Minimal 8 karakter"
              class="vidya-input"
            />
          </div>

          <div v-if="mode === 'register'" class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">Tingkat Pemahaman Awal</label>
              <select v-model="form.knowledge_level" class="vidya-input">
                <option value="beginner">Pemula (Beginner)</option>
                <option value="intermediate">Menengah (Intermediate)</option>
                <option value="advanced">Lanjut (Advanced)</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-charcoal-700 mb-1.5">Institusi / Komunitas</label>
              <input
                v-model="form.institution"
                type="text"
                placeholder="Universitas / Sekolah"
                class="vidya-input"
              />
            </div>
          </div>

          <div v-if="errorMsg" class="p-3 rounded-lg bg-red-50 border border-red-200 text-xs text-red-700">
            {{ errorMsg }}
          </div>

          <button type="submit" :disabled="loading" class="vidya-btn-primary w-full py-2.5">
            <Loader2 v-if="loading" class="w-4 h-4 animate-spin" />
            <span>{{ mode === 'login' ? 'Masuk ke VIDYA' : 'Buat Akun & Mulai Belajar' }}</span>
          </button>
        </form>

        <!-- Quick Role Access for Evaluation -->
        <div v-if="mode === 'login'" class="pt-4 border-t border-gray-100">
          <p class="text-xs font-semibold text-gray-500 mb-2.5">
            Akses Cepat Akun Evaluasi Terkonfigurasi:
          </p>
          <div class="grid grid-cols-3 gap-2">
            <button
              type="button"
              class="px-2.5 py-2 rounded-lg border border-gray-200 hover:border-forest-500 hover:bg-forest-50 text-left transition"
              @click="fillDemo('siswa@vidya.edu', 'VidyaSiswa2026!')"
            >
              <p class="text-xs font-semibold text-charcoal-900">Pembelajar</p>
              <p class="text-[10px] text-gray-500 truncate">siswa@vidya.edu</p>
            </button>
            <button
              type="button"
              class="px-2.5 py-2 rounded-lg border border-gray-200 hover:border-forest-500 hover:bg-forest-50 text-left transition"
              @click="fillDemo('pakar@vidya.edu', 'VidyaPakar2026!')"
            >
              <p class="text-xs font-semibold text-charcoal-900">Pakar Peninjau</p>
              <p class="text-[10px] text-gray-500 truncate">pakar@vidya.edu</p>
            </button>
            <button
              type="button"
              class="px-2.5 py-2 rounded-lg border border-gray-200 hover:border-gold-500 hover:bg-gold-50 text-left transition"
              @click="fillDemo('admin@vidya.edu', 'VidyaAdmin2026!')"
            >
              <p class="text-xs font-semibold text-charcoal-900">Administrator</p>
              <p class="text-[10px] text-gray-500 truncate">admin@vidya.edu</p>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Loader2 } from 'lucide-vue-next'

const mode = ref<'login' | 'register'>('login')
const loading = ref(false)
const errorMsg = ref('')

const form = reactive({
  full_name: '',
  email: '',
  password: '',
  knowledge_level: 'beginner',
  institution: ''
})

const { apiFetch } = useApi()
const { setSession } = useAuth()
const { notify } = useToast()
const router = useRouter()

const fillDemo = (email: string, pw: string) => {
  form.email = email
  form.password = pw
  errorMsg.value = ''
}

const handleSubmit = async () => {
  loading.value = true
  errorMsg.value = ''
  try {
    const endpoint = mode.value === 'login' ? '/auth/login' : '/auth/register'
    const payload =
      mode.value === 'login'
        ? { email: form.email, password: form.password }
        : {
            email: form.email,
            full_name: form.full_name,
            password: form.password,
            knowledge_level: form.knowledge_level,
            institution: form.institution || undefined
          }

    const res = await apiFetch<{ access_token: string; user: any }>(endpoint, {
      method: 'POST',
      bodyObj: payload
    })
    setSession(res.access_token, res.user)
    notify(`Om Swastyastu, selamat datang ${res.user.full_name}!`, 'success')
    router.push('/')
  } catch (err: any) {
    errorMsg.value = err.message || 'Autentikasi gagal.'
  } finally {
    loading.value = false
  }
}
</script>
