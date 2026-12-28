<script setup lang="ts">
import {
  deleteGradeSchedule,
  type GradeScheduleResponse
} from '~/generated-client'
import {
  formatScheduleDate,
  formatScheduleTimeRange
} from '~/utils/general-schedule'

const props = defineProps<{
  studyYearCode: string
  gradeCode: string
  schedule: GradeScheduleResponse | null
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

const canConfirm = computed(() => !deleting.value && props.schedule !== null)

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
  if (!canConfirm.value || props.schedule === null) {
    return
  }

  const schedule = props.schedule
  deleting.value = true

  try {
    await deleteGradeSchedule({
      path: {
        study_year_code: props.studyYearCode,
        grade_code: props.gradeCode,
        schedule_id: schedule.id
      }
    })

    toast.add({
      title: t('gradeSchedules.deleteDialog.successTitle'),
      description: t('gradeSchedules.deleteDialog.success', {
        name: schedule.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('gradeSchedules.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('gradeSchedules.deleteDialog.error'),
        description: t('gradeSchedules.deleteDialog.readonly'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('gradeSchedules.deleteDialog.error'),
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
    :title="t('gradeSchedules.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('gradeSchedules.deleteDialog.description') }}
        </p>

        <div
          v-if="schedule"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('gradeSchedules.deleteDialog.activityNameLabel') }}:
            </span>
            <span class="font-semibold">{{ schedule.name }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('gradeSchedules.deleteDialog.activityTypeLabel') }}:
            </span>
            <span class="font-semibold">{{ schedule.schedule_activity_type_name }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('gradeSchedules.deleteDialog.timeLabel') }}:
            </span>
            {{ formatScheduleDate(schedule.start_at) }}
            {{ formatScheduleTimeRange(schedule.start_at, schedule.end_at) }}
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('gradeSchedules.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('gradeSchedules.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || !canConfirm"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
