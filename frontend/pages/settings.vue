<template>
  <div class="max-w-3xl space-y-6">
    <header class="vidya-card p-6">
      <span class="text-xs font-semibold uppercase tracking-wider text-forest-700">
        Profil & Preferensi Pembelajaran
      </span>
      <h1 class="text-2xl font-bold text-charcoal-900 mt-1">Settings</h1>
      <p class="text-sm text-gray-600 mt-1">
        Kelola identitas akun, tingkat adaptasi penjelasan AI Tutor, kontrol privasi percakapan, dan keamanan kata sandi.
      </p>
    </header>

    <!-- Profile & Learning Preferences -->
    <form class="vidya-card p-6 space-y-4" @submit.prevent="saveProfile">
      <h2 class="text-base font-bold text-charcoal-900">Profil & Adaptasi Pembelajaran</h2>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Nama Lengkap</label>
          <input v-model="profileForm.full_name" type="text" required class="vidya-input" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Institusi / Komunitas</label>
          <input v-model="profileForm.institution" type="text" class="vidya-input" />
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Tingkat Pengetahuan Default (AI Tutor)</label>
          <select v-model="profileForm.knowledge_level" class="vidya-input">
            <option value="beginner">Pemula (Beginner)</option>
            <option value="intermediate">Menengah (Intermediate)</option>
            <option value="advanced">Lanjut (Advanced)</option>
          </select>
        </div>
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Fokus Prioritas Pilar</label>
          <select v-model="profileForm.focus_pillar" class="vidya-input">
            <option value="balanced">Seimbang (Ketiga Pilar)</option>
            <option value="parahyangan">Parahyangan</option>
            <option value="pawongan">Pawongan</option>
            <option value="palemahan">Palemahan</option>
          </select>
        </div>
      </div>

      <div>
        <label class="block text-xs font-semibold text-charcoal-700 mb-1">Bio / Tujuan Belajar</label>
        <textarea v-model="profileForm.bio" rows="2" class="vidya-input" placeholder="Tuliskan minat kajian Anda..." />
      </div>

      <div class="p-3.5 rounded-xl bg-gray-50 border border-gray-200 space-y-2">
        <label class="flex items-start gap-2.5 cursor-pointer text-xs">
          <input v-model="profileForm.privacy_share_analytics" type="checkbox" class="mt-0.5 accent-forest-700" />
          <span>
            <strong>Kontrol Privasi Evaluasi AI:</strong> Izinkan statistik topik percakapan secara anonim (tanpa nama/email) digunakan untuk pemantauan kualitas jawaban RAG oleh Administrator.
          </span>
        </label>
      </div>

      <div class="flex justify-end">
        <button type="submit" :disabled="savingProfile" class="vidya-btn-primary text-xs">
          Simpan Perubahan Profil
        </button>
      </div>
    </form>

    <!-- Password Update -->
    <form class="vidya-card p-6 space-y-4" @submit.prevent="updatePassword">
      <h2 class="text-base font-bold text-charcoal-900">Keamanan Kata Sandi</h2>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Kata Sandi Saat Ini</label>
          <input v-model="pwForm.current_password" type="password" required class="vidya-input" />
        </div>
        <div>
          <label class="block text-xs font-semibold text-charcoal-700 mb-1">Kata Sandi Baru (Min. 8 Karakter)</label>
          <input v-model="pwForm.new_password" type="password" required minlength="8" class="vidya-input" />
        </div>
      </div>
      <div class="flex justify-end">
        <button type="submit" :disabled="savingPw" class="vidya-btn-secondary text-xs">
          Perbarui Kata Sandi
        </button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
const { user, updateStoredUser } = useAuth()
const { apiFetch } = useApi()
const { notify } = useToast()

const savingProfile = ref(false)
const savingPw = ref(false)

const profileForm = reactive({
  full_name: user.value?.full_name || '',
  institution: user.value?.institution || '',
  knowledge_level: user.value?.knowledge_level || 'intermediate',
  bio: user.value?.bio || '',
  focus_pillar: user.value?.preferences?.focus_pillar || 'balanced',
  privacy_share_analytics: user.value?.preferences?.privacy_share_analytics ?? true
})

const pwForm = reactive({
  current_password: '',
  new_password: ''
})

const saveProfile = async () => {
  savingProfile.value = true
  try {
    const updated = await apiFetch('/auth/profile', {
      method: 'PATCH',
      bodyObj: {
        full_name: profileForm.full_name,
        institution: profileForm.institution,
        knowledge_level: profileForm.knowledge_level,
        bio: profileForm.bio,
        preferences: {
          focus_pillar: profileForm.focus_pillar,
          privacy_share_analytics: profileForm.privacy_share_analytics
        }
      }
    })
    updateStoredUser(updated)
    notify('Profil dan preferensi berhasil diperbarui.', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal memperbarui profil.', 'error')
  } finally {
    savingProfile.value = false
  }
}

const updatePassword = async () => {
  savingPw.value = true
  try {
    await apiFetch('/auth/change-password', {
      method: 'POST',
      bodyObj: pwForm
    })
    pwForm.current_password = ''
    pwForm.new_password = ''
    notify('Kata sandi berhasil diperbarui.', 'success')
  } catch (err: any) {
    notify(err.message || 'Gagal mengubah kata sandi.', 'error')
  } finally {
    savingPw.value = false
  }
}
</script>
