<script setup lang="ts">
import { setStudyYearCurrent, type StudyYearResponse } from '~/generated-client'

const props = defineProps<{
  studyYear: StudyYearResponse | null
}>()

const emit = defineEmits<{
  changed: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409

const submitting = ref(false)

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
  if (submitting.value || props.studyYear === null) {
    return
  }

  const studyYear = props.studyYear
  submitting.value = true

  try {
    const updated = await setStudyYearCurrent({
      path: { study_year_code: studyYear.code }
    })

    toast.add({
      title: t('studyYears.currentDialog.successTitle'),
      description: t('studyYears.currentDialog.success', {
        name: updated.name
      }),
      color: 'success'
    })

    open.value = false
    emit('changed')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('studyYears.currentDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('changed')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('studyYears.currentDialog.readonly'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('studyYears.currentDialog.error'),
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
    :title="t('studyYears.currentDialog.title')"
    :dismissible="!submitting"
    :close="!submitting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('studyYears.currentDialog.description') }}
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
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('studyYears.currentDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('studyYears.currentDialog.confirm')"
          color="primary"
          variant="solid"
          :loading="submitting"
          :disabled="submitting || studyYear === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
