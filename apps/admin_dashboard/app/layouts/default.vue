<script setup lang="ts">
import type { NavigationMenuItem } from '@nuxt/ui'

const route = useRoute()
const toast = useToast()
const { t } = useI18n()
const { selectedGradeCode } = useSelectedGrade()

const open = ref(false)

const gradeSchedulesPath = computed(() => selectedGradeCode.value
  ? `/grades/${selectedGradeCode.value}/schedules`
  : '/grades/schedules')

const gradeExamsPath = computed(() => selectedGradeCode.value
  ? `/grades/${selectedGradeCode.value}/exams`
  : '/grades/exams')

const gradeConfigurationPath = computed(() => selectedGradeCode.value
  ? `/grades/${selectedGradeCode.value}/configuration`
  : '/grades/configuration')

const links = computed<NavigationMenuItem[][]>(() => [[{
  label: t('navigation.groups.deprecated'),
  type: 'label'
}, {
  label: 'Home',
  icon: 'i-lucide-house',
  to: '/',
  onSelect: () => {
    open.value = false
  }
}, {
  label: 'Inbox',
  icon: 'i-lucide-inbox',
  to: '/inbox',
  badge: '4',
  onSelect: () => {
    open.value = false
  }
}, {
  label: 'Customers',
  icon: 'i-lucide-users',
  to: '/customers',
  onSelect: () => {
    open.value = false
  }
}, {
  label: 'Settings',
  to: '/settings',
  icon: 'i-lucide-settings',
  defaultOpen: true,
  type: 'trigger',
  children: [{
    label: 'General',
    to: '/settings',
    exact: true,
    onSelect: () => {
      open.value = false
    }
  }, {
    label: 'Members',
    to: '/settings/members',
    onSelect: () => {
      open.value = false
    }
  }, {
    label: 'Notifications',
    to: '/settings/notifications',
    onSelect: () => {
      open.value = false
    }
  }, {
    label: 'Security',
    to: '/settings/security',
    onSelect: () => {
      open.value = false
    }
  }]
}], [{
  label: t('navigation.groups.studyYear'),
  type: 'label'
}, {
  label: t('navigation.items.generalSchedules'),
  icon: 'i-lucide-calendar-days',
  to: '/study-year/general-schedules',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.gradesList'),
  icon: 'i-lucide-layers',
  to: '/study-year/grades',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.groups.grade'),
  type: 'label'
}, {
  label: t('navigation.items.gradeConfiguration'),
  icon: 'i-lucide-settings-2',
  to: gradeConfigurationPath.value,
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.gradeSchedules'),
  icon: 'i-lucide-calendar-range',
  to: gradeSchedulesPath.value,
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.gradeExams'),
  icon: 'i-lucide-clipboard-check',
  to: gradeExamsPath.value,
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.groups.classes'),
  type: 'label'
}, {
  label: t('navigation.items.classOverview'),
  icon: 'i-lucide-layout-dashboard',
  to: '/units/overview',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.classList'),
  icon: 'i-lucide-users',
  to: '/units',
  exact: true,
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.classAttendance'),
  icon: 'i-lucide-user-check',
  to: '/units/attendance',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.classExams'),
  icon: 'i-lucide-clipboard-list',
  to: '/units/exams',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.groups.dictionary'),
  type: 'label'
}, {
  label: t('navigation.items.catechists'),
  icon: 'i-lucide-book-user',
  to: '/dictionary/catechists',
  onSelect: () => {
    open.value = false
  }
}, {
  label: t('navigation.items.students'),
  icon: 'i-lucide-graduation-cap',
  to: '/dictionary/students',
  onSelect: () => {
    open.value = false
  }
}], [{
  label: t('navigation.groups.admin'),
  type: 'label'
}, {
  label: t('navigation.items.manageMasterData'),
  icon: 'i-lucide-database',
  type: 'trigger',
  defaultOpen: true,
  children: [{
    label: t('navigation.items.scheduleActivityTypes'),
    to: '/admin/master-data/schedule-activity-types',
    onSelect: () => {
      open.value = false
    }
  }, {
    label: t('navigation.items.contactTypes'),
    to: '/admin/master-data/contact-types',
    onSelect: () => {
      open.value = false
    }
  }, {
    label: t('navigation.items.studyYears'),
    to: '/admin/master-data/study-years',
    onSelect: () => {
      open.value = false
    }
  }]
}, {
  label: t('navigation.items.systemConfiguration'),
  icon: 'i-lucide-settings',
  to: '/admin/system-configuration',
  onSelect: () => {
    open.value = false
  }
}], [{
  label: 'Feedback',
  icon: 'i-lucide-message-circle',
  to: 'https://github.com/nuxt-ui-templates/dashboard',
  target: '_blank'
}, {
  label: 'Help & Support',
  icon: 'i-lucide-info',
  to: 'https://github.com/nuxt-ui-templates/dashboard',
  target: '_blank'
}]])

const mainLinks = computed(() => [links.value[1]!, links.value[2]!, links.value[0]!])
const footerLinks = computed(() => links.value[3]!)

const groups = computed(() => [{
  id: 'links',
  label: 'Go to',
  items: links.value.flat().filter(item => item.type !== 'label')
}, {
  id: 'code',
  label: 'Code',
  items: [{
    id: 'source',
    label: 'View page source',
    icon: 'i-simple-icons-github',
    to: `https://github.com/nuxt-ui-templates/dashboard/blob/main/app/pages${route.path === '/' ? '/index' : route.path}.vue`,
    target: '_blank'
  }]
}])

onMounted(async () => {
  const cookie = useCookie('cookie-consent')
  if (cookie.value === 'accepted') {
    return
  }

  toast.add({
    title: 'We use first-party cookies to enhance your experience on our website.',
    duration: 0,
    close: false,
    actions: [{
      label: 'Accept',
      color: 'neutral',
      variant: 'outline',
      onClick: () => {
        cookie.value = 'accepted'
      }
    }, {
      label: 'Opt out',
      color: 'neutral',
      variant: 'ghost'
    }]
  })
})
</script>

<template>
  <UDashboardGroup unit="rem">
    <UDashboardSidebar
      id="default"
      v-model:open="open"
      collapsible
      resizable
      class="bg-elevated/25"
      :ui="{ footer: 'lg:border-t lg:border-default' }"
    >
      <template #header="{ collapsed }">
        <StudyYearPicker :collapsed="collapsed" />
      </template>

      <template #default="{ collapsed }">
        <UDashboardSearchButton :collapsed="collapsed" class="bg-transparent ring-default" />

        <UNavigationMenu
          :collapsed="collapsed"
          :items="mainLinks"
          orientation="vertical"
          tooltip
          popover
          :ui="{ separator: 'hidden' }"
        />

        <UNavigationMenu
          :collapsed="collapsed"
          :items="footerLinks"
          orientation="vertical"
          tooltip
          class="mt-auto"
        />
      </template>

      <template #footer="{ collapsed }">
        <UserMenu :collapsed="collapsed" />
      </template>
    </UDashboardSidebar>

    <UDashboardSearch :groups="groups" />

    <slot />

    <NotificationsSlideover />
  </UDashboardGroup>
</template>
