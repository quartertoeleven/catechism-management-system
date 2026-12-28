<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <UDashboardPanel id="grade-area">
    <template #header>
      <UDashboardNavbar :title="t('gradeSchedules.title')">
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
