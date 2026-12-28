<script setup lang="ts">
import {
  toggleStudyYearReadonly,
  type StudyYearResponse
} from '~/generated-client'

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

const locking = computed(() => !props.studyYear?.is_readonly)

const title = computed(() => locking.value
  ? t('studyYears.readonlyDialog.lockTitle')
  : t('studyYears.readonlyDialog.unlockTitle'))

const description = computed(() => locking.value
  ? t('studyYears.readonlyDialog.lockDescription')
  : t('studyYears.readonlyDialog.unlockDescription'))

const confirmLabel = computed(() => locking.value
  ? t('studyYears.readonlyDialog.lockConfirm')
  : t('studyYears.readonlyDialog.unlockConfirm'))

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
    const updated = await toggleStudyYearReadonly({
      path: { study_year_code: studyYear.code }
    })

    toast.add({
      title: updated.is_readonly
        ? t('studyYears.readonlyDialog.lockSuccessTitle')
        : t('studyYears.readonlyDialog.unlockSuccessTitle'),
      description: updated.is_readonly
        ? t('studyYears.readonlyDialog.lockSuccess', { name: updated.name })
        : t('studyYears.readonlyDialog.unlockSuccess', { name: updated.name }),
      color: 'success'
    })

    open.value = false
    emit('changed')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('studyYears.readonlyDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('changed')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: t('studyYears.readonlyDialog.current'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('studyYears.readonlyDialog.error'),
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
    :title="title"
    :dismissible="!submitting"
    :close="!submitting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ description }}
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
          :label="t('studyYears.readonlyDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="confirmLabel"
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
