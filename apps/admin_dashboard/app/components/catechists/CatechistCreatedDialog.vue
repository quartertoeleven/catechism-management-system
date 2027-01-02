<script setup lang="ts">
defineProps<{
  code: string | null
}>()

const emit = defineEmits<{
  view: [code: string]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()

function stay(): void {
  open.value = false
}

function viewProfile(code: string | null): void {
  if (code === null) {
    return
  }
  open.value = false
  emit('view', code)
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="t('dictionary.catechists.createSuccessDialog.title')"
  >
    <template #body>
      <p class="text-sm text-muted">
        {{ t('dictionary.catechists.createSuccessDialog.description', {
          code: code ?? ''
        }) }}
      </p>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.catechists.createSuccessDialog.stay')"
          color="neutral"
          variant="subtle"
          @click="stay"
        />
        <UButton
          :label="t('dictionary.catechists.createSuccessDialog.viewProfile')"
          color="primary"
          variant="solid"
          :disabled="code === null"
          @click="viewProfile(code)"
        />
      </div>
    </template>
  </UModal>
</template>
