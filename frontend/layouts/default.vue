<template>
  <div v-if="isLoginRoute" class="min-h-screen bg-white">
    <slot />
  </div>

  <div v-else class="min-h-screen bg-gray-50/40 flex">
    <!-- Mobile Backdrop -->
    <div
      v-if="mobileMenuOpen"
      class="fixed inset-0 bg-black/25 z-30 lg:hidden"
      @click="mobileMenuOpen = false"
    />

    <!-- Main Sidebar -->
    <aside
      class="fixed lg:sticky top-0 left-0 z-40 h-screen w-68 bg-white border-r border-gray-200 flex flex-col transition-transform duration-200"
      :class="mobileMenuOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'"
      style="width: 268px"
    >
      <!-- Brand Header -->
      <div class="px-5 pt-5 pb-4 border-b border-gray-100">
        <NuxtLink to="/" class="flex items-center gap-3" @click="mobileMenuOpen = false">
          <div class="w-9 h-9 rounded-lg bg-forest-700 flex items-center justify-center text-white font-serif font-bold text-lg shadow-sm">
            V
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span class="font-bold tracking-tight text-charcoal-900 text-base">VIDYA</span>
              <span class="text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded bg-gold-50 text-gold-700 border border-gold-400/30">
                THK Edu
              </span>
            </div>
            <p class="text-[11px] text-gray-500 leading-tight mt-0.5">
              Virtual Hindu Learning Platform
            </p>
          </div>
        </NuxtLink>
        <div class="balinese-hairline mt-3.5 rounded-full" />
      </div>

      <!-- Navigation Links -->
      <nav class="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        <div class="px-2.5 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-gray-400">
          Pembelajaran Utama
        </div>
        <NuxtLink
          v-for="item in learnerNav"
          :key="item.to"
          :to="item.to"
          class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors"
          :class="isActive(item.to)
            ? 'bg-forest-700 text-white shadow-sm'
            : 'text-charcoal-700 hover:bg-forest-50 hover:text-forest-800'"
          @click="mobileMenuOpen = false"
        >
          <component :is="item.icon" class="w-4 h-4 shrink-0" />
          <span class="truncate">{{ item.label }}</span>
        </NuxtLink>

        <!-- Administrator & Governance Navigation -->
        <template v-if="isReviewerOrAdmin">
          <div class="pt-4 pb-1.5 px-2.5 text-[11px] font-semibold uppercase tracking-wider text-gold-700">
            Tata Kelola & Admin
          </div>
          <NuxtLink
            v-for="adm in adminNav"
            :key="adm.to"
            :to="adm.to"
            class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors"
            :class="isActive(adm.to, true)
              ? 'bg-forest-800 text-white shadow-sm'
              : 'text-charcoal-700 hover:bg-gold-50 hover:text-gold-700'"
            @click="mobileMenuOpen = false"
          >
            <component :is="adm.icon" class="w-4 h-4 shrink-0" />
            <span class="truncate">{{ adm.label }}</span>
          </NuxtLink>
        </template>
      </nav>

      <!-- User Profile Footer -->
      <div class="p-3.5 border-t border-gray-100 bg-gray-50/60">
        <div class="flex items-center justify-between gap-2">
          <div class="min-w-0">
            <p class="text-xs font-semibold text-charcoal-900 truncate">
              {{ user?.full_name || 'Pembelajar VIDYA' }}
            </p>
            <p class="text-[11px] text-gray-500 capitalize truncate">
              {{ roleLabel }} · {{ levelLabel }}
            </p>
          </div>
          <button
            type="button"
            class="p-2 rounded-lg text-gray-500 hover:text-red-600 hover:bg-red-50 transition-colors"
            title="Keluar dari Sesi"
            @click="handleLogout"
          >
            <LogOut class="w-4 h-4" />
          </button>
        </div>
      </div>
    </aside>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col min-w-0">
      <!-- Top Header -->
      <header class="sticky top-0 z-20 bg-white/95 backdrop-blur border-b border-gray-200 px-4 lg:px-8 h-14 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <button
            type="button"
            class="lg:hidden p-2 rounded-lg border border-gray-200 text-charcoal-700 hover:bg-gray-50"
            aria-label="Buka menu navigasi"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            <Menu class="w-4 h-4" />
          </button>
          <p class="text-xs sm:text-sm font-medium text-gray-500 hidden sm:block">
            Empowering <span class="text-forest-700 font-semibold">Tri Hita Karana</span> Through Intelligent Education
          </p>
        </div>

        <div class="flex items-center gap-2.5">
          <NuxtLink
            to="/tutor"
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-forest-50 text-forest-700 border border-forest-200 hover:bg-forest-100 transition-colors"
          >
            <Sparkles class="w-3.5 h-3.5 text-gold-600" />
            Tanya AI Tutor
          </NuxtLink>
          <NuxtLink
            to="/settings"
            class="p-2 rounded-lg text-gray-500 hover:text-charcoal-900 hover:bg-gray-100 transition-colors"
            title="Pengaturan Profil & Preferensi"
          >
            <Settings class="w-4 h-4" />
          </NuxtLink>
        </div>
      </header>

      <main class="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-7xl w-full mx-auto">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  LayoutDashboard,
  MessageSquareText,
  Compass,
  Briefcase,
  ClipboardCheck,
  Library,
  HeartHandshake,
  TrendingUp,
  Settings,
  ShieldCheck,
  BarChart3,
  LogOut,
  Menu,
  Sparkles
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const { user, isReviewerOrAdmin, clearSession } = useAuth()
const { notify } = useToast()

const mobileMenuOpen = ref(false)
const isLoginRoute = computed(() => route.path === '/login')

const learnerNav = [
  { label: 'Dashboard', to: '/', icon: LayoutDashboard },
  { label: 'VIDYA AI Tutor', to: '/tutor', icon: MessageSquareText },
  { label: 'Tri Hita Karana Learning', to: '/learning', icon: Compass },
  { label: 'Case-Based Learning', to: '/cases', icon: Briefcase },
  { label: 'Knowledge Assessment', to: '/assessments', icon: ClipboardCheck },
  { label: 'Hindu Knowledge Library', to: '/library', icon: Library },
  { label: 'Dharma Action', to: '/dharma-action', icon: HeartHandshake },
  { label: 'Learning Progress', to: '/progress', icon: TrendingUp },
  { label: 'Settings', to: '/settings', icon: Settings }
]

const adminNav = [
  { label: 'Administrator Dashboard', to: '/admin', icon: ShieldCheck },
  { label: 'RAG & Edu Evaluation', to: '/admin/evaluation', icon: BarChart3 }
]

const isActive = (target: string, exactOnly = false) => {
  if (target === '/' || exactOnly) return route.path === target
  return route.path === target || route.path.startsWith(`${target}/`)
}

const roleLabel = computed(() => {
  const map: Record<string, string> = {
    learner: 'Pembelajar',
    educator: 'Pendidik',
    expert_reviewer: 'Pakar Peninjau',
    admin: 'Administrator'
  }
  return map[user.value?.role || 'learner'] || 'Pembelajar'
})

const levelLabel = computed(() => {
  const map: Record<string, string> = {
    beginner: 'Pemula',
    intermediate: 'Menengah',
    advanced: 'Lanjut'
  }
  return map[user.value?.knowledge_level || 'beginner'] || 'Pemula'
})

const handleLogout = () => {
  clearSession()
  notify('Anda telah keluar dari sesi VIDYA.', 'info')
  router.push('/login')
}
</script>
