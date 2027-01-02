<script setup lang="ts">
import type { TabsItem } from '@nuxt/ui'
import {
  getStudentProfile,
  listContactTypes,
  listParentGuardianRelations,
  updateStudentProfile,
  type StudentProfileResponse
} from '~/generated-client'
import StudentProfileHeader from '~/components/students/StudentProfileHeader.vue'
import {
  provideStudentProfileContext,
  type StudentProfileContext
} from '~/composables/useStudentProfileContext'
import type {
  ParentGuardianProfile,
  ParentGuardianRelation,
  StudentContactTypeOption,
  StudentProfile
} from '~/types/student-profile'
import {
  studentFullName,
  studentProfileFromResponse,
  studentUpdateRequestFromProfile
} from '~/utils/student'

const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const UNPROCESSABLE_STATUS = 422

const studentCode = computed(() => {
  const value = route.params.studentCode
  return typeof value === 'string' ? value : ''
})

const studentBasePath = computed(() => (
  `/dictionary/students/${encodeURIComponent(studentCode.value)}`
))

const profile = ref<StudentProfile | null>(null)
const loading = ref(true)
const loadError = ref(false)
const saving = ref(false)

let loadRequestId = 0

const {
  data: contactTypesData,
  status: contactTypesStatus
} = useAsyncData(
  'contact-types',
  () => listContactTypes({}),
  { default: () => ({ items: [] }) }
)

const {
  data: relationsData,
  status: relationsStatus
} = useAsyncData(
  'parent-guardian-relations',
  () => listParentGuardianRelations({}),
  { default: () => ({ items: [] }) }
)

const contactTypes = computed<StudentContactTypeOption[]>(() => {
  return (contactTypesData.value?.items ?? []).map(contactType => ({
    id: contactType.id,
    code: contactType.code,
    name: contactType.name,
    iconName: contactType.icon_name ?? null,
    isActive: contactType.is_active
  }))
})

const relations = computed<ParentGuardianRelation[]>(() => {
  return (relationsData.value?.items ?? []).map(relation => ({
    id: relation.id,
    code: relation.code,
    name: relation.name
  }))
})

const lookupsPending = computed(() => (
  contactTypesStatus.value === 'pending'
  || relationsStatus.value === 'pending'
))

const contentLoading = computed(() => loading.value || lookupsPending.value)

const fullName = computed(() => profile.value
  ? studentFullName(profile.value.personal)
  : '')

const profileTitle = computed(() => {
  if (!profile.value) {
    return t('dictionary.students.detail.title', { code: studentCode.value })
  }
  return [
    profile.value.personal.saintName.trim(),
    fullName.value
  ].filter(Boolean).join(' ')
})

const isParentsTab = computed(() => {
  const path = route.path.replace(/\/+$/, '')
  return path.endsWith('/parents')
})

const activeTab = computed<string | number>({
  get: () => isParentsTab.value ? 'parents' : 'general',
  set: (value) => {
    const tab = String(value)
    const target = tab === 'parents'
      ? `${studentBasePath.value}/parents`
      : studentBasePath.value
    if (route.path !== target) {
      void router.push(target)
    }
  }
})

const tabItems = computed<TabsItem[]>(() => [
  {
    label: t('dictionary.students.detail.tabs.general'),
    icon: 'i-lucide-user-round',
    value: 'general'
  },
  {
    label: t('dictionary.students.detail.tabs.parents'),
    icon: 'i-lucide-users-round',
    value: 'parents'
  }
])

function errorStatus(error: unknown): number | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const { statusCode, status } = error as {
    statusCode?: number
    status?: number
  }
  return statusCode ?? status
}

async function loadProfile(code: string): Promise<void> {
  if (!code) {
    profile.value = null
    loading.value = false
    loadError.value = true
    return
  }

  const requestId = ++loadRequestId
  loading.value = true
  loadError.value = false

  try {
    const result = await getStudentProfile({
      path: { student_code: code }
    })
    if (requestId !== loadRequestId) {
      return
    }
    profile.value = studentProfileFromResponse(result)
  } catch {
    if (requestId !== loadRequestId) {
      return
    }
    profile.value = null
    loadError.value = true
  } finally {
    if (requestId === loadRequestId) {
      loading.value = false
    }
  }
}

function retryLoad(): void {
  void loadProfile(studentCode.value)
}

watch(studentCode, (code) => {
  void loadProfile(code)
}, { immediate: true })

async function saveProfile(
  nextProfile: StudentProfile,
  successKey: string
): Promise<boolean> {
  if (saving.value) {
    return false
  }

  saving.value = true
  try {
    const result = await updateStudentProfile({
      path: { student_code: nextProfile.code },
      body: studentUpdateRequestFromProfile(nextProfile)
    })
    if (studentCode.value === nextProfile.code) {
      profile.value = studentProfileFromResponse(result)
    }
    toast.add({
      title: t(`${successKey}Title`),
      description: t(successKey),
      color: 'success'
    })
    return true
  } catch (error) {
    const status = errorStatus(error)
    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = t('dictionary.students.profile.notFound')
    } else if (status === UNPROCESSABLE_STATUS) {
      description = t('dictionary.students.profile.saveInvalid')
    }
    toast.add({
      title: t('dictionary.students.profile.saveError'),
      description,
      color: 'error'
    })
    return false
  } finally {
    saving.value = false
  }
}

function onProfileUpdated(result: StudentProfileResponse): void {
  if (result.code === studentCode.value) {
    profile.value = studentProfileFromResponse(result)
  }
}

function onGuardianUpdated(guardian: ParentGuardianProfile): void {
  const current = profile.value
  if (!current) {
    return
  }
  profile.value = {
    ...current,
    parentGuardians: current.parentGuardians.map(link => (
      link.parentGuardian.id === guardian.id
        ? {
            ...link,
            parentGuardian: {
              ...guardian,
              contacts: guardian.contacts.map(contact => ({ ...contact }))
            }
          }
        : link
    ))
  }
}

const context: StudentProfileContext = {
  studentCode,
  profile,
  contactTypes,
  relations,
  saveProfile,
  onProfileUpdated,
  onGuardianUpdated
}

provideStudentProfileContext(context)
</script>

<template>
  <UDashboardPanel
    id="dictionary-student-detail"
  >
    <template #header>
      <UDashboardNavbar>
        <template #title>
          <span class="truncate">
            {{ profileTitle }}
            <span class="font-normal text-muted">
              - {{ t('dictionary.students.detail.profileTitleSuffix') }}
            </span>
          </span>
        </template>

        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('dictionary.students.detail.back')"
            icon="i-lucide-arrow-left"
            color="neutral"
            variant="subtle"
            to="/dictionary/students"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div
        v-if="contentLoading"
        class="flex w-full flex-1 flex-col gap-6 md:flex-row md:items-start"
        :aria-label="t('dictionary.students.profile.loading')"
      >
        <div class="flex w-full shrink-0 flex-col gap-4 md:w-72">
          <div class="space-y-4 rounded-lg border border-default p-4">
            <USkeleton class="mx-auto size-32 rounded-full" />
            <USkeleton class="mx-auto h-5 w-28" />
            <USkeleton class="mx-auto h-4 w-20" />
          </div>
          <div class="space-y-2 rounded-lg border border-default p-2">
            <USkeleton class="h-8 w-full" />
            <USkeleton class="h-8 w-full" />
          </div>
        </div>
        <div class="flex min-w-0 flex-1 flex-col gap-6">
          <div
            v-for="section in 4"
            :key="section"
            class="space-y-4 rounded-lg border border-default p-4"
          >
            <USkeleton class="h-5 w-40" />
            <div class="grid gap-4 md:grid-cols-2">
              <USkeleton class="h-8 w-full" />
              <USkeleton class="h-8 w-full" />
              <USkeleton class="h-8 w-full" />
              <USkeleton class="h-8 w-full" />
            </div>
          </div>
        </div>
      </div>

      <UAlert
        v-else-if="loadError || !profile"
        color="error"
        variant="subtle"
        :title="t('dictionary.students.profile.loadError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('dictionary.students.profile.retry')"
            @click="retryLoad"
          />
        </template>
      </UAlert>

      <div
        v-else
        class="flex w-full flex-1 flex-col gap-6 md:flex-row md:items-start"
      >
        <div class="flex w-full shrink-0 flex-col gap-4 md:sticky md:top-0 md:z-10 md:w-72 md:self-start">
          <StudentProfileHeader
            :code="profile.code"
            :full-name="fullName"
            :saint-name="profile.personal.saintName"
            :is-active="profile.isActive"
          />

          <UTabs
            v-model="activeTab"
            orientation="vertical"
            :content="false"
            :items="tabItems"
            class="w-full"
            :ui="{
              root: 'w-full',
              list: 'w-full items-stretch',
              trigger: 'w-full justify-start'
            }"
          />
        </div>

        <div class="flex min-w-0 flex-1 flex-col gap-6">
          <NuxtPage />
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
