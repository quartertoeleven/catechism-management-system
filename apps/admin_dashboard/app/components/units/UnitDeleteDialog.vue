<script setup lang="ts">
import {
  deleteUnit,
  type UnitResponse
} from '~/generated-client'

const props = defineProps<{
  studyYearCode: string
  unit: UnitResponse | null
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
  if (deleting.value || props.unit === null) {
    return
  }

  const unit = props.unit
  deleting.value = true

  try {
    await deleteUnit({
      path: {
        study_year_code: props.studyYearCode,
        unit_code: unit.code
      }
    })

    toast.add({
      title: t('units.deleteDialog.successTitle'),
      description: t('units.deleteDialog.success', {
        name: unit.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('units.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('units.deleteDialog.error'),
        description: t('units.deleteDialog.readonly'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('units.deleteDialog.error'),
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
    :title="t('units.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('units.deleteDialog.description') }}
        </p>

        <div
          v-if="unit"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('units.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ unit.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('units.columns.name') }}:
            </span>
            <span class="font-semibold">{{ unit.name }}</span>
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('units.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('units.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || unit === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
