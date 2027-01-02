<script setup lang="ts">
import {
  removeStudentParentGuardian,
  type StudentProfileResponse
} from '~/generated-client'
import type { ParentGuardianLink } from '~/types/student-profile'
import { parentGuardianLabel } from '~/utils/parent-guardian'

const props = defineProps<{
  studentCode: string
  link: ParentGuardianLink | null
}>()

const emit = defineEmits<{
  updated: [profile: StudentProfileResponse]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404

const submitting = ref(false)

const guardianLabel = computed(() => props.link
  ? parentGuardianLabel(props.link.parentGuardian)
  : '')

const canSubmit = computed(() => !submitting.value && props.link !== null)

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

async function onSubmit(): Promise<void> {
  const link = props.link
  if (!canSubmit.value || !link) {
    return
  }

  submitting.value = true
  try {
    const result = await removeStudentParentGuardian({
      path: {
        student_code: props.studentCode,
        link_id: link.id
      }
    })

    toast.add({
      title: t('dictionary.parentGuardians.removeDialog.successTitle'),
      description: t('dictionary.parentGuardians.removeDialog.success', {
        name: guardianLabel.value
      }),
      color: 'success'
    })

    open.value = false
    emit('updated', result)
  } catch (error) {
    if (errorStatus(error) === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.parentGuardians.removeDialog.notFound'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.parentGuardians.removeDialog.error'),
      color: 'error'
    })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="t('dictionary.parentGuardians.removeDialog.title')"
    :dismissible="!submitting"
    :close="!submitting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('dictionary.parentGuardians.removeDialog.description', {
            name: guardianLabel
          }) }}
        </p>
        <UAlert
          color="info"
          variant="subtle"
          icon="i-lucide-info"
          :description="t('dictionary.parentGuardians.removeDialog.sharedNote')"
        />
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.parentGuardians.removeDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.parentGuardians.removeDialog.confirm')"
          color="error"
          variant="solid"
          :loading="submitting"
          :disabled="!canSubmit"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
