<script setup lang="ts">
const props = defineProps<{
  title?: string
}>()

const { t } = useI18n()

const resolvedTitle = computed(() => props.title ?? t('gradeSchedules.title'))
</script>

<template>
  <UDashboardPanel id="grade-area">
    <template #header>
      <UDashboardNavbar :title="resolvedTitle">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <GradePicker />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <slot />
    </template>
  </UDashboardPanel>
</template>
