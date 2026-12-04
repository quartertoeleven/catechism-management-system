<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <UDashboardPanel id="master-data">
    <template #header>
      <UDashboardNavbar :title="t('masterData.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UPageCard
        :title="t('masterData.title')"
        :description="t('masterData.placeholder')"
        variant="naked"
      />
    </template>
  </UDashboardPanel>
</template>
