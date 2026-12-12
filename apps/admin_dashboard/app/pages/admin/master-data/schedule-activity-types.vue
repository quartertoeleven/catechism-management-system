<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import { getPaginationRowModel } from '@tanstack/table-core'
import {
  listScheduleActivityTypes,
  type ScheduleActivityTypeResponse
} from '~/generated-client'

const { t } = useI18n()

const UBadge = resolveComponent('UBadge')
const UButton = resolveComponent('UButton')

const table = useTemplateRef('table')

const pagination = ref({
  pageIndex: 0,
  pageSize: 10
})

const { data, status, error, refresh } = await useAsyncData(
  'schedule-activity-types',
  () => listScheduleActivityTypes({}),
  { default: () => ({ items: [] }) }
)

const rows = computed(() => data.value?.items ?? [])

const formOpen = ref(false)
const selectedTypeId = ref<string | null>(null)
const deleteOpen = ref(false)
const deleteTarget = ref<ScheduleActivityTypeResponse | null>(null)

function openCreate(): void {
  selectedTypeId.value = null
  formOpen.value = true
}

function openEdit(activityTypeId: string): void {
  selectedTypeId.value = activityTypeId
  formOpen.value = true
}

function openDelete(activityType: ScheduleActivityTypeResponse): void {
  deleteTarget.value = activityType
  deleteOpen.value = true
}

function colorValue(color: string | null | undefined): string | undefined {
  if (!color) {
    return undefined
  }
  return color.startsWith('#') ? color : `#${color}`
}

const columns: TableColumn<ScheduleActivityTypeResponse>[] = [
  {
    accessorKey: 'code',
    header: t('scheduleActivityTypes.columns.code')
  },
  {
    accessorKey: 'name',
    header: t('scheduleActivityTypes.columns.name')
  },
  {
    accessorKey: 'color',
    header: t('scheduleActivityTypes.columns.color'),
    cell: ({ row }) => h('div', { class: 'flex items-center gap-2' }, [
      h('span', {
        class: 'size-4 rounded-full border border-default',
        style: { backgroundColor: colorValue(row.original.color) }
      }),
      h('span', { class: 'font-mono text-sm' }, row.original.color ?? '—')
    ])
  },
  {
    accessorKey: 'is_active',
    header: t('scheduleActivityTypes.columns.isActive'),
    cell: ({ row }) => h(
      UBadge,
      {
        color: row.original.is_active ? 'success' : 'error',
        variant: 'subtle'
      },
      () => row.original.is_active
        ? t('scheduleActivityTypes.status.active')
        : t('scheduleActivityTypes.status.inactive')
    )
  },
  {
    id: 'actions',
    cell: ({ row }) => h('div', { class: 'flex justify-end gap-1' }, [
      h(UButton, {
        'icon': 'i-lucide-pencil',
        'color': 'neutral',
        'variant': 'ghost',
        'size': 'sm',
        'aria-label': t('scheduleActivityTypes.actions.edit'),
        'onClick': () => openEdit(row.original.id)
      }),
      ...(row.original.is_system
        ? []
        : [h(UButton, {
            'icon': 'i-lucide-trash',
            'color': 'error',
            'variant': 'ghost',
            'size': 'sm',
            'aria-label': t('scheduleActivityTypes.actions.delete'),
            'onClick': () => openDelete(row.original)
          })])
    ])
  }
]
</script>

<template>
  <UDashboardPanel id="schedule-activity-types">
    <template #header>
      <UDashboardNavbar :title="t('scheduleActivityTypes.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('scheduleActivityTypes.add')"
            icon="i-lucide-plus"
            @click="openCreate"
          />
          <MasterDataScheduleActivityTypeFormDialog
            v-model:open="formOpen"
            :activity-type-id="selectedTypeId"
            @saved="refresh()"
          />
          <MasterDataScheduleActivityTypeDeleteDialog
            v-model:open="deleteOpen"
            :activity-type="deleteTarget"
            @deleted="refresh()"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('scheduleActivityTypes.error')"
        :description="error.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('scheduleActivityTypes.retry')"
            @click="refresh()"
          />
        </template>
      </UAlert>

      <UTable
        ref="table"
        v-model:pagination="pagination"
        :pagination-options="{
          getPaginationRowModel: getPaginationRowModel()
        }"
        class="shrink-0"
        :data="rows"
        :columns="columns"
        :loading="status === 'pending'"
        :empty="t('scheduleActivityTypes.empty')"
        :ui="{
          base: 'table-fixed border-separate border-spacing-0',
          thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
          tbody: '[&>tr]:last:[&>td]:border-b-0',
          th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
          td: 'border-b border-default',
          separator: 'h-0'
        }"
      />

      <div class="flex items-center justify-between gap-3 border-t border-default pt-4 mt-auto">
        <div class="text-sm text-muted">
          {{ t('common.total', { count: rows.length }) }}
        </div>

        <div class="flex items-center gap-1.5">
          <UPagination
            :default-page="(table?.tableApi?.getState().pagination.pageIndex || 0) + 1"
            :items-per-page="table?.tableApi?.getState().pagination.pageSize"
            :total="table?.tableApi?.getFilteredRowModel().rows.length || 0"
            @update:page="(p: number) => table?.tableApi?.setPageIndex(p - 1)"
          />
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
