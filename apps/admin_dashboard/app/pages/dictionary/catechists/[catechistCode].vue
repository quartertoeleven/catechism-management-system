<script setup lang="ts">
import {
  deleteCatechistAvatar,
  getCatechistAvatar,
  getCatechistProfile,
  listContactTypes,
  updateCatechistAvatar,
  updateCatechistProfile,
  type GetCatechistProfileResponse,
  type UpdateCatechistProfileRequest
} from '~/generated-client'
import CatechistAvatarCropDialog from '~/components/catechists/CatechistAvatarCropDialog.vue'
import type {
  CatechistContactInfo,
  CatechistContactTypeOption,
  CatechistPersonalInfo,
  CatechistProfile,
  CatechistSacramentInfo,
  CatechistTitleCode
} from '~/types/catechist-profile'
import {
  catechistFullName,
  catechistPatronSaintDayKey,
  catechistPatronSaintDayParts
} from '~/utils/catechist'

const route = useRoute()
const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const AVATAR_TOO_LARGE_DETAIL = 'avatar_too_large'
const INVALID_AVATAR_IMAGE_DETAIL = 'invalid_avatar_image'

const catechistCode = computed(() => {
  const value = route.params.catechistCode
  return typeof value === 'string' ? value : ''
})

const profile = ref<CatechistProfile | null>(null)
const loading = ref(true)
const loadError = ref(false)
const saving = ref(false)
const avatarUrl = ref<string | null>(null)
const avatarLoading = ref(false)
const avatarUploading = ref(false)
const avatarDeleting = ref(false)
const avatarCropOpen = ref(false)
const avatarCropFile = ref<File | null>(null)

let loadRequestId = 0
let avatarLoadRequestId = 0
let avatarLoadController: AbortController | null = null

const { data: contactTypesData } = await useAsyncData(
  'contact-types',
  () => listContactTypes({}),
  { default: () => ({ items: [] }) }
)

const contactTypes = computed<CatechistContactTypeOption[]>(() => {
  return (contactTypesData.value?.items ?? []).map(contactType => ({
    id: contactType.id,
    code: contactType.code,
    name: contactType.name,
    iconName: contactType.icon_name ?? null,
    isActive: contactType.is_active
  }))
})

const fullName = computed(() => profile.value
  ? catechistFullName(profile.value.personal)
  : '')

const titleName = computed(() => profile.value
  ? t(`dictionary.catechists.profile.titles.${profile.value.personal.titleCode}`)
  : '')

const profileTitle = computed(() => {
  if (!profile.value) {
    return t('dictionary.catechists.detail.title', { code: catechistCode.value })
  }
  return [
    titleName.value,
    profile.value.personal.saintName.trim(),
    fullName.value
  ].filter(Boolean).join(' ')
})

function toProfile(value: GetCatechistProfileResponse): CatechistProfile {
  return {
    id: value.id,
    code: value.code,
    isActive: value.is_active,
    hasAvatar: value.has_avatar,
    personal: {
      titleCode: value.personal.title.code as CatechistTitleCode,
      saintName: value.personal.saint_name ?? '',
      lastName: value.personal.last_name,
      middleName: value.personal.middle_name ?? '',
      firstName: value.personal.first_name,
      gender: value.personal.gender,
      dateOfBirth: value.personal.date_of_birth ?? '',
      patronSaintDay: catechistPatronSaintDayKey(
        value.personal.patron_saint_day,
        value.personal.patron_saint_month
      )
    },
    contact: {
      address1: value.contact.address1 ?? '',
      address2: value.contact.address2 ?? '',
      contacts: value.contact.contacts.map(contact => ({
        key: contact.id,
        id: contact.id,
        contactTypeId: contact.contact_type.id,
        value: contact.value,
        isPrimary: contact.is_primary
      }))
    },
    sacraments: {
      baptismDate: value.sacraments.baptism_date ?? '',
      confirmationDate: value.sacraments.confirmation_date ?? '',
      catechismGraduationDate: value.sacraments.catechism_graduation_date ?? '',
      catechistPromiseDate: value.sacraments.catechist_promise_date ?? ''
    }
  }
}

function toUpdateRequest(value: CatechistProfile): UpdateCatechistProfileRequest {
  const { day, month } = catechistPatronSaintDayParts(
    value.personal.patronSaintDay
  )

  return {
    personal: {
      title_code: value.personal.titleCode,
      saint_name: value.personal.saintName.trim() || null,
      last_name: value.personal.lastName.trim(),
      middle_name: value.personal.middleName.trim() || null,
      first_name: value.personal.firstName.trim(),
      gender: value.personal.gender,
      date_of_birth: value.personal.dateOfBirth.trim() || null,
      patron_saint_day: day,
      patron_saint_month: month
    },
    contact: {
      address1: value.contact.address1.trim() || null,
      address2: value.contact.address2.trim() || null,
      contacts: value.contact.contacts.map(contact => ({
        id: contact.id,
        contact_type_id: contact.contactTypeId,
        value: contact.value.trim(),
        is_primary: contact.isPrimary
      }))
    },
    sacraments: {
      baptism_date: value.sacraments.baptismDate.trim() || null,
      confirmation_date: value.sacraments.confirmationDate.trim() || null,
      catechism_graduation_date: (
        value.sacraments.catechismGraduationDate.trim() || null
      ),
      catechist_promise_date: (
        value.sacraments.catechistPromiseDate.trim() || null
      )
    }
  }
}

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

function errorDetail(error: unknown): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const record = error as {
    detail?: unknown
    data?: { detail?: unknown }
  }
  if (typeof record.detail === 'string') {
    return record.detail
  }
  if (typeof record.data?.detail === 'string') {
    return record.data.detail
  }
  return undefined
}

function revokeAvatarUrl(value: string | null): void {
  if (value?.startsWith('blob:')) {
    URL.revokeObjectURL(value)
  }
}

function setAvatarUrl(value: string | null): void {
  if (avatarUrl.value === value) {
    return
  }
  revokeAvatarUrl(avatarUrl.value)
  avatarUrl.value = value
}

function cancelAvatarLoad(): void {
  avatarLoadRequestId += 1
  avatarLoadController?.abort()
  avatarLoadController = null
  avatarLoading.value = false
}

async function loadAvatar(code: string): Promise<void> {
  cancelAvatarLoad()
  setAvatarUrl(null)

  if (!code) {
    avatarLoading.value = false
    return
  }

  const requestId = avatarLoadRequestId
  const controller = new AbortController()
  avatarLoadController = controller
  avatarLoading.value = true

  try {
    const result = await getCatechistAvatar({
      path: { catechist_code: code },
      responseType: 'blob',
      signal: controller.signal
    })
    if (requestId !== avatarLoadRequestId) {
      return
    }
    setAvatarUrl(URL.createObjectURL(result as Blob))
  } catch (error) {
    if (requestId !== avatarLoadRequestId) {
      return
    }
    if (errorStatus(error) === NOT_FOUND_STATUS) {
      if (profile.value?.code === code) {
        profile.value = { ...profile.value, hasAvatar: false }
      }
    } else {
      toast.add({
        title: t('dictionary.catechists.profile.avatar.loadError'),
        color: 'error'
      })
    }
  } finally {
    if (requestId === avatarLoadRequestId) {
      avatarLoading.value = false
      if (avatarLoadController === controller) {
        avatarLoadController = null
      }
    }
  }
}

async function loadProfile(code: string): Promise<void> {
  cancelAvatarLoad()
  setAvatarUrl(null)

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
    const result = await getCatechistProfile({
      path: { catechist_code: code }
    })
    if (requestId !== loadRequestId) {
      return
    }
    const nextProfile = toProfile(result)
    profile.value = nextProfile
    if (nextProfile.hasAvatar) {
      void loadAvatar(code)
    }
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
  void loadProfile(catechistCode.value)
}

watch(catechistCode, (code) => {
  avatarCropOpen.value = false
  avatarCropFile.value = null
  void loadProfile(code)
}, { immediate: true })

watch(avatarCropOpen, (isOpen) => {
  if (!isOpen && !avatarUploading.value) {
    avatarCropFile.value = null
  }
})

onScopeDispose(() => {
  cancelAvatarLoad()
  revokeAvatarUrl(avatarUrl.value)
  avatarUrl.value = null
})

function onAvatarFileSelected(file: File): void {
  if (avatarUploading.value || avatarDeleting.value) {
    return
  }
  avatarCropFile.value = file
  avatarCropOpen.value = true
}

async function onAvatarCropConfirm(blob: Blob): Promise<void> {
  const current = profile.value
  if (!current || avatarUploading.value) {
    return
  }

  const code = current.code
  avatarUploading.value = true
  try {
    await updateCatechistAvatar({
      path: { catechist_code: code },
      body: { file: blob }
    })
    if (catechistCode.value !== code) {
      return
    }
    setAvatarUrl(URL.createObjectURL(blob))
    if (profile.value?.code === code) {
      profile.value = { ...profile.value, hasAvatar: true }
    }
    avatarCropOpen.value = false
    avatarCropFile.value = null
    toast.add({
      title: t('dictionary.catechists.profile.avatar.uploadSuccessTitle'),
      description: t('dictionary.catechists.profile.avatar.uploadSuccess'),
      color: 'success'
    })
  } catch (error) {
    if (catechistCode.value !== code) {
      return
    }
    const status = errorStatus(error)
    const detail = errorDetail(error)
    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = t('dictionary.catechists.profile.avatar.notFound')
    } else if (detail === AVATAR_TOO_LARGE_DETAIL) {
      description = t('dictionary.catechists.profile.avatar.tooLarge')
    } else if (detail === INVALID_AVATAR_IMAGE_DETAIL) {
      description = t('dictionary.catechists.profile.avatar.invalidImage')
    }
    toast.add({
      title: t('dictionary.catechists.profile.avatar.uploadErrorTitle'),
      description,
      color: 'error'
    })
  } finally {
    avatarUploading.value = false
  }
}

async function onAvatarRemove(): Promise<void> {
  const current = profile.value
  if (!current || avatarDeleting.value || avatarUploading.value) {
    return
  }

  const code = current.code
  avatarDeleting.value = true
  try {
    await deleteCatechistAvatar({
      path: { catechist_code: code }
    })
    if (catechistCode.value !== code) {
      return
    }
    setAvatarUrl(null)
    if (profile.value?.code === code) {
      profile.value = { ...profile.value, hasAvatar: false }
    }
    toast.add({
      title: t('dictionary.catechists.profile.avatar.removeSuccessTitle'),
      description: t('dictionary.catechists.profile.avatar.removeSuccess'),
      color: 'success'
    })
  } catch (error) {
    if (catechistCode.value !== code) {
      return
    }
    const status = errorStatus(error)
    toast.add({
      title: t('dictionary.catechists.profile.avatar.removeErrorTitle'),
      description: status === NOT_FOUND_STATUS
        ? t('dictionary.catechists.profile.avatar.notFound')
        : undefined,
      color: 'error'
    })
  } finally {
    avatarDeleting.value = false
  }
}

async function saveProfile(
  nextProfile: CatechistProfile,
  successKey: string
): Promise<boolean> {
  if (saving.value) {
    return false
  }

  saving.value = true
  try {
    const result = await updateCatechistProfile({
      path: { catechist_code: nextProfile.code },
      body: toUpdateRequest(nextProfile)
    })
    if (catechistCode.value === nextProfile.code) {
      profile.value = toProfile(result)
    }
    toast.add({
      title: t(`${successKey}Title`),
      description: t(successKey),
      color: 'success'
    })
    return true
  } catch (error) {
    const status = errorStatus(error)
    toast.add({
      title: t('dictionary.catechists.profile.saveError'),
      description: status === NOT_FOUND_STATUS
        ? t('dictionary.catechists.profile.notFound')
        : undefined,
      color: 'error'
    })
    return false
  } finally {
    saving.value = false
  }
}

function onPersonalSave(
  value: CatechistPersonalInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    { ...current, personal: { ...value } },
    'dictionary.catechists.profile.personal.success'
  ).then(done)
}

function onContactSave(
  value: CatechistContactInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    {
      ...current,
      contact: {
        address1: value.address1,
        address2: value.address2,
        contacts: value.contacts.map(contact => ({ ...contact }))
      }
    },
    'dictionary.catechists.profile.contact.success'
  ).then(done)
}

function onSacramentSave(
  value: CatechistSacramentInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    { ...current, sacraments: { ...value } },
    'dictionary.catechists.profile.sacraments.success'
  ).then(done)
}
</script>

<template>
  <UDashboardPanel
    id="dictionary-catechist-detail"
  >
    <template #header>
      <UDashboardNavbar>
        <template #title>
          <span class="truncate">
            {{ profileTitle }}
            <span class="font-normal text-muted">
              - {{ t('dictionary.catechists.detail.profileTitleSuffix') }}
            </span>
          </span>
        </template>

        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('dictionary.catechists.detail.back')"
            icon="i-lucide-arrow-left"
            color="neutral"
            variant="subtle"
            to="/dictionary/catechists"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div
        v-if="loading"
        class="flex w-full flex-1 flex-col gap-6 md:flex-row md:items-start"
        :aria-label="t('dictionary.catechists.profile.loading')"
      >
        <div class="w-full shrink-0 space-y-4 rounded-lg border border-default p-4 md:w-72">
          <USkeleton class="mx-auto size-32 rounded-full" />
          <USkeleton class="mx-auto h-5 w-28" />
          <USkeleton class="mx-auto h-4 w-20" />
          <USkeleton class="h-8 w-full" />
        </div>
        <div class="flex min-w-0 flex-1 flex-col gap-6">
          <div
            v-for="section in 3"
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
        :title="t('dictionary.catechists.profile.loadError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('dictionary.catechists.profile.retry')"
            @click="retryLoad"
          />
        </template>
      </UAlert>

      <div
        v-else
        class="flex w-full flex-1 flex-col gap-6 md:flex-row md:items-start"
      >
        <div class="w-full shrink-0 md:sticky md:top-0 md:z-10 md:w-fit md:self-start">
          <CatechistsProfileHeader
            :avatar-url="avatarUrl"
            :avatar-loading="avatarLoading"
            :avatar-uploading="avatarUploading"
            :avatar-deleting="avatarDeleting"
            :code="profile.code"
            :full-name="fullName"
            :title-name="titleName"
            :saint-name="profile.personal.saintName"
            :is-active="profile.isActive"
            @select-file="onAvatarFileSelected"
            @remove="onAvatarRemove"
          />
        </div>

        <div class="flex min-w-0 flex-1 flex-col gap-6">
          <CatechistsPersonalInfoSection
            :code="profile.code"
            :personal="profile.personal"
            @save="onPersonalSave"
          />

          <CatechistsContactInfoSection
            :contact-info="profile.contact"
            :contact-types="contactTypes"
            @save="onContactSave"
          />

          <CatechistsSacramentInfoSection
            :sacraments="profile.sacraments"
            @save="onSacramentSave"
          />
        </div>
      </div>
    </template>
  </UDashboardPanel>

  <CatechistAvatarCropDialog
    v-model:open="avatarCropOpen"
    :file="avatarCropFile"
    :uploading="avatarUploading"
    @confirm="onAvatarCropConfirm"
  />
</template>
