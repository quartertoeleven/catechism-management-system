<script setup lang="ts">
import {
  deleteStudyYear,
  type StudyYearResponse
} from '~/generated-client'

const props = defineProps<{
  studyYear: StudyYearResponse | null
}>()

const emit = defineEmits<{
  deleted: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409

const deleting = ref(false)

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
  if (deleting.value || props.studyYear === null) {
    return
  }

  const studyYear = props.studyYear
  deleting.value = true

  try {
    await deleteStudyYear({
      path: { study_year_code: studyYear.code }
    })

    toast.add({
      title: t('studyYears.deleteDialog.successTitle'),
      description: t('studyYears.deleteDialog.success', {
        name: studyYear.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('studyYears.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('studyYears.deleteDialog.blocked'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('studyYears.deleteDialog.error'),
      color: 'error'
    })
  } finally {
    deleting.value = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="t('studyYears.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('studyYears.deleteDialog.description') }}
        </p>

        <div
          v-if="studyYear"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('studyYears.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ studyYear.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('studyYears.columns.name') }}:
            </span>
            <span class="font-semibold">{{ studyYear.name }}</span>
          </p>
          <div class="flex flex-wrap gap-2 pt-2">
            <UBadge
              :color="studyYear.is_current ? 'success' : 'neutral'"
              variant="subtle"
            >
              {{ studyYear.is_current
                ? t('studyYears.status.current')
                : t('studyYears.status.notCurrent') }}
            </UBadge>
            <UBadge
              :color="studyYear.is_readonly ? 'warning' : 'neutral'"
              variant="subtle"
            >
              {{ studyYear.is_readonly
                ? t('studyYears.status.readonly')
                : t('studyYears.status.editable') }}
            </UBadge>
          </div>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('studyYears.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('studyYears.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || studyYear === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
