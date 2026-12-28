<script setup lang="ts">
const props = defineProps<{
  icon: string
}>()

const { t } = useI18n()
</script>

<template>
  <div class="flex flex-1 items-center justify-center">
    <div class="flex max-w-md flex-col items-center gap-2 text-center">
      <UIcon
        :name="props.icon"
        class="size-10 text-muted"
      />
      <h2 class="text-base font-semibold text-highlighted">
        {{ t('common.placeholder.title') }}
      </h2>
      <p class="text-sm text-muted">
        {{ t('common.placeholder.description') }}
      </p>
    </div>
  </div>
</template>
