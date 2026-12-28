<script setup lang="ts">
import type { NavigationMenuItem } from '@nuxt/ui'

const { t } = useI18n()

const links = computed<NavigationMenuItem[][]>(() => [[{
  label: t('systemConfiguration.tabs.display'),
  icon: 'i-lucide-palette',
  to: '/admin/system-configuration',
  exact: true
}]])
</script>

<template>
  <UDashboardPanel id="system-configuration" :ui="{ body: 'lg:py-12' }">
    <template #header>
      <UDashboardNavbar :title="t('navigation.items.systemConfiguration')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>
      </UDashboardNavbar>

      <UDashboardToolbar>
        <UNavigationMenu :items="links" highlight class="-mx-1 flex-1" />
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="mx-auto flex w-full flex-col gap-4 sm:gap-6 lg:max-w-2xl lg:gap-12">
        <NuxtPage />
      </div>
    </template>
  </UDashboardPanel>
</template>
