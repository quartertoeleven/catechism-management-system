<script setup lang="ts">
import { catechistInitials } from '~/utils/catechist'
import { validateCatechistAvatarFile } from '~/utils/catechist-avatar'

const props = withDefaults(defineProps<{
  code: string
  fullName: string
  titleName: string
  saintName: string
  isActive: boolean
  avatarUrl: string | null
  avatarLoading?: boolean
  avatarUploading?: boolean
  avatarDeleting?: boolean
}>(), {
  avatarLoading: false,
  avatarUploading: false,
  avatarDeleting: false
})

const emit = defineEmits<{
  selectFile: [file: File]
  remove: []
}>()

const { t } = useI18n()
const toast = useToast()

const fileInput = ref<HTMLInputElement | null>(null)

const honorific = computed(() => [
  props.titleName,
  props.saintName
]
  .map(value => value.trim())
  .filter(Boolean)
  .join(' '))

const initials = computed(() => catechistInitials(props.fullName))

const avatarAlt = computed(() => t('dictionary.catechists.profile.avatar.imageAlt', {
  name: props.fullName
}))

const busy = computed(() => (
  props.avatarLoading || props.avatarUploading || props.avatarDeleting
))

function openFilePicker(): void {
  if (busy.value) {
    return
  }
  fileInput.value?.click()
}

function onFileChange(event: Event): void {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''

  if (!file) {
    return
  }

  const validationError = validateCatechistAvatarFile(file)
  if (validationError !== null) {
    toast.add({
      title: t('dictionary.catechists.profile.avatar.uploadErrorTitle'),
      description: validationError === 'type'
        ? t('dictionary.catechists.profile.avatar.invalidType')
        : t('dictionary.catechists.profile.avatar.invalidSize'),
      color: 'error'
    })
    return
  }

  emit('selectFile', file)
}

function removeAvatar(): void {
  if (busy.value) {
    return
  }
  emit('remove')
}
</script>

<template>
  <UCard
    variant="soft"
    :ui="{ root: 'bg-transparent' }"
  >
    <div class="flex flex-col items-center gap-4 text-center">
      <div class="relative">
        <UAvatar
          :src="avatarUrl ?? undefined"
          :alt="avatarAlt"
          :text="initials"
          size="3xl"
          class="size-32 shrink-0 text-4xl"
        />
        <div
          v-if="avatarLoading"
          class="absolute inset-0 flex items-center justify-center rounded-full bg-default/60"
        >
          <UIcon
            name="i-lucide-loader-circle"
            class="size-6 animate-spin text-muted"
          />
        </div>
      </div>

      <div class="min-w-0 space-y-1">
        <p
          v-if="honorific"
          class="text-sm font-medium break-words text-muted"
        >
          {{ honorific }}
        </p>
        <h2 class="text-xl font-semibold break-words text-highlighted">
          {{ fullName }}
        </h2>
        <div class="flex flex-col items-center gap-1 text-sm text-muted">
          <span class="font-mono">{{ code }}</span>
          <UBadge
            :color="isActive ? 'success' : 'error'"
            variant="subtle"
            size="sm"
          >
            {{
              isActive
                ? t('dictionary.catechists.status.active')
                : t('dictionary.catechists.status.inactive')
            }}
          </UBadge>
        </div>
      </div>

      <div class="flex w-full flex-col gap-2">
        <UButton
          :label="t('dictionary.catechists.profile.avatar.change')"
          icon="i-lucide-camera"
          color="neutral"
          variant="subtle"
          class="w-full justify-center"
          :loading="avatarUploading"
          :disabled="busy"
          @click="openFilePicker"
        />
        <UButton
          v-if="avatarUrl"
          :label="t('dictionary.catechists.profile.avatar.remove')"
          icon="i-lucide-trash-2"
          color="error"
          variant="subtle"
          class="w-full justify-center"
          :loading="avatarDeleting"
          :disabled="busy"
          @click="removeAvatar"
        />
        <input
          ref="fileInput"
          type="file"
          accept="image/png,image/jpeg,.png,.jpg,.jpeg"
          class="hidden"
          :disabled="busy"
          @change="onFileChange"
        >
      </div>
    </div>
  </UCard>
</template>
