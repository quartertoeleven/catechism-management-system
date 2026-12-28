<script setup lang="ts">
import {
  deleteGrade,
  type GradeResponse
} from '~/generated-client'

const props = defineProps<{
  studyYearCode: string
  grade: GradeResponse | null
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
  if (deleting.value || props.grade === null) {
    return
  }

  const grade = props.grade
  deleting.value = true

  try {
    await deleteGrade({
      path: {
        study_year_code: props.studyYearCode,
        grade_code: grade.code
      }
    })

    toast.add({
      title: t('grades.deleteDialog.successTitle'),
      description: t('grades.deleteDialog.success', {
        name: grade.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('grades.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('grades.deleteDialog.error'),
        description: t('grades.deleteDialog.readonly'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('grades.deleteDialog.error'),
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
    :title="t('grades.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('grades.deleteDialog.description') }}
        </p>

        <div
          v-if="grade"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('grades.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ grade.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('grades.columns.name') }}:
            </span>
            <span class="font-semibold">{{ grade.name }}</span>
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('grades.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('grades.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || grade === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
