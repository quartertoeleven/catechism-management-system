<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <UDashboardPanel id="dictionary-students">
    <template #header>
      <UDashboardNavbar :title="t('dictionary.students.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-1 items-center justify-center">
        <div class="flex max-w-md flex-col items-center gap-2 text-center">
          <UIcon
            name="i-lucide-graduation-cap"
            class="size-10 text-muted"
          />
          <p class="text-sm text-muted">
            {{ t('dictionary.students.empty') }}
          </p>
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
