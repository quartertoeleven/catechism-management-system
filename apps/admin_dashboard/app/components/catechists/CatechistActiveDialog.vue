<script setup lang="ts">
import {
  setCatechistActive,
  type ApplicationDirectoryCatechistResponsesCatechistResponse
} from '~/generated-client'
import { catechistLabel } from '~/utils/catechist'

const props = defineProps<{
  catechist: ApplicationDirectoryCatechistResponsesCatechistResponse | null
}>()

const emit = defineEmits<{
  changed: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404

const submitting = ref(false)

const activating = computed(() => props.catechist?.is_active === false)

const title = computed(() => activating.value
  ? t('dictionary.catechists.activeDialog.activateTitle')
  : t('dictionary.catechists.activeDialog.deactivateTitle'))

const description = computed(() => activating.value
  ? t('dictionary.catechists.activeDialog.activateDescription')
  : t('dictionary.catechists.activeDialog.deactivateDescription'))

const confirmLabel = computed(() => activating.value
  ? t('dictionary.catechists.activeDialog.activateConfirm')
  : t('dictionary.catechists.activeDialog.deactivateConfirm'))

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
  if (submitting.value || props.catechist === null) {
    return
  }

  const catechist = props.catechist
  const nextActive = !catechist.is_active
  submitting.value = true

  try {
    await setCatechistActive({
      path: { catechist_id: catechist.id },
      body: { is_active: nextActive }
    })

    toast.add({
      title: nextActive
        ? t('dictionary.catechists.activeDialog.activateSuccessTitle')
        : t('dictionary.catechists.activeDialog.deactivateSuccessTitle'),
      description: nextActive
        ? t('dictionary.catechists.activeDialog.activateSuccess', {
            name: catechistLabel(catechist)
          })
        : t('dictionary.catechists.activeDialog.deactivateSuccess', {
            name: catechistLabel(catechist)
          }),
      color: 'success'
    })

    open.value = false
    emit('changed')
  } catch (error) {
    if (errorStatus(error) === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.catechists.activeDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('changed')
      return
    }

    toast.add({
      title: t('dictionary.catechists.activeDialog.error'),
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
          v-if="catechist"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('dictionary.catechists.columns.code') }}:
            </span>
            <span class="font-mono font-semibold">{{ catechist.code }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('dictionary.catechists.columns.fullName') }}:
            </span>
            <span class="font-semibold">{{ catechistLabel(catechist) }}</span>
          </p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.catechists.activeDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="confirmLabel"
          :color="activating ? 'primary' : 'error'"
          variant="solid"
          :loading="submitting"
          :disabled="submitting || catechist === null"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>
