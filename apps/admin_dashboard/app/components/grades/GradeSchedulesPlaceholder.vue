<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <div class="flex flex-1 items-center justify-center">
    <div class="flex max-w-md flex-col items-center gap-2 text-center">
      <UIcon
        name="i-lucide-calendar-range"
        class="size-10 text-muted"
      />
      <h2 class="text-base font-semibold text-highlighted">
        {{ t('gradeSchedules.selectGradeTitle') }}
      </h2>
      <p class="text-sm text-muted">
        {{ t('gradeSchedules.selectGradeDescription') }}
      </p>
    </div>
  </div>
</template>
