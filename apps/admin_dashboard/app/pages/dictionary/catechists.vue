<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <UDashboardPanel id="dictionary-catechists">
    <template #header>
      <UDashboardNavbar :title="t('dictionary.catechists.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-1 items-center justify-center">
        <div class="flex max-w-md flex-col items-center gap-2 text-center">
          <UIcon
            name="i-lucide-book-user"
            class="size-10 text-muted"
          />
          <p class="text-sm text-muted">
            {{ t('dictionary.catechists.empty') }}
          </p>
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
