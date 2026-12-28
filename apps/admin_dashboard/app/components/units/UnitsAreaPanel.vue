<script setup lang="ts">
const route = useRoute()
const { t } = useI18n()

const title = computed(() => {
  const titleKey = route.meta.titleKey
  return titleKey ? t(titleKey) : t('navigation.groups.classes')
})
</script>

<template>
  <UDashboardPanel id="units-area">
    <template #header>
      <UDashboardNavbar :title="title">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <slot />
    </template>
  </UDashboardPanel>
</template>
