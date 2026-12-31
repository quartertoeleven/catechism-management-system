<script setup lang="ts">
import {
  deleteContactType,
  type ContactTypeResponse
} from '~/generated-client'

const props = defineProps<{
  contactType: ContactTypeResponse | null
}>()

const emit = defineEmits<{
  deleted: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409
const CONTACT_TYPE_SYSTEM_DETAIL = 'contact_type_system'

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

async function onSubmit(): Promise<void> {
  if (deleting.value || props.contactType === null) {
    return
  }

  const contactType = props.contactType
  deleting.value = true

  try {
    await deleteContactType({
      path: { contact_type_code: contactType.code }
    })

    toast.add({
      title: t('contactTypes.deleteDialog.successTitle'),
      description: t('contactTypes.deleteDialog.success', {
        name: contactType.name
      }),
      color: 'success'
    })

    open.value = false
    emit('deleted')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('contactTypes.deleteDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('deleted')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: errorDetail(error) === CONTACT_TYPE_SYSTEM_DETAIL
          ? t('contactTypes.deleteDialog.system')
          : t('contactTypes.deleteDialog.error'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('contactTypes.deleteDialog.error'),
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
    :title="t('contactTypes.deleteDialog.title')"
    :dismissible="!deleting"
    :close="!deleting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('contactTypes.deleteDialog.description') }}
        </p>

        <div
          v-if="contactType"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('contactTypes.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ contactType.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('contactTypes.columns.name') }}:
            </span>
            <span class="font-semibold">{{ contactType.name }}</span>
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('contactTypes.deleteDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="deleting"
          @click="open = false"
        />
        <UButton
          :label="t('contactTypes.deleteDialog.confirm')"
          color="error"
          variant="solid"
          :loading="deleting"
          :disabled="deleting || contactType === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
