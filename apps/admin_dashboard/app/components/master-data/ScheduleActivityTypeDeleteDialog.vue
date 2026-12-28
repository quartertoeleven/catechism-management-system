<script setup lang="ts">
import {
  deleteScheduleActivityType,
  type ScheduleActivityTypeResponse
} from '~/generated-client'

const props = defineProps<{
  activityType: ScheduleActivityTypeResponse | null
}>()

const emit = defineEmits<{
  deleted: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404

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
  if (deleting.value || props.activityType === null) {
    return
  }

  const activityType = props.activityType
  deleting.value = true

  try {
    await deleteScheduleActivityType({
      path: { activity_type_code: activityType.code }
    })

    toast.add({
      title: t('scheduleActivityTypes.deleteDialog.successTitle'),
      description: t('scheduleActivityTypes.deleteDialog.success', {
        name: activityType.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    if (errorStatus(error) === NOT_FOUND_STATUS) {
      toast.add({
        title: t('scheduleActivityTypes.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    toast.add({
      title: t('scheduleActivityTypes.deleteDialog.error'),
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
    :title="t('scheduleActivityTypes.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('scheduleActivityTypes.deleteDialog.description') }}
        </p>

        <div
          v-if="activityType"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('scheduleActivityTypes.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ activityType.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('scheduleActivityTypes.columns.name') }}:
            </span>
            <span class="font-semibold">{{ activityType.name }}</span>
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('scheduleActivityTypes.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('scheduleActivityTypes.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || activityType === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
