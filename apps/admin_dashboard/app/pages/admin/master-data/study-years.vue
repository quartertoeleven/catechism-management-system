<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import { getPaginationRowModel } from '@tanstack/table-core'
import {
  listStudyYears,
  type StudyYearResponse
} from '~/generated-client'

const { t } = useI18n()

const UBadge = resolveComponent('UBadge')
const UButton = resolveComponent('UButton')
const UTooltip = resolveComponent('UTooltip')

const table = useTemplateRef('table')

const pagination = ref({
  pageIndex: 0,
  pageSize: 10
})

const { data, status, error, refresh } = useAsyncData(
  'study-years',
  () => listStudyYears({}),
  { default: () => ({ items: [] }) }
)

const rows = computed(() => data.value?.items ?? [])

const formOpen = ref(false)
const selectedYearId = ref<string | null>(null)
const deleteOpen = ref(false)
const deleteTarget = ref<StudyYearResponse | null>(null)
const currentOpen = ref(false)
const currentTarget = ref<StudyYearResponse | null>(null)
const readonlyOpen = ref(false)
const readonlyTarget = ref<StudyYearResponse | null>(null)

function openCreate(): void {
  selectedYearId.value = null
  formOpen.value = true
}

function openEdit(yearId: string): void {
  selectedYearId.value = yearId
  formOpen.value = true
}

function openDelete(year: StudyYearResponse): void {
  deleteTarget.value = year
  deleteOpen.value = true
}

function openSetCurrent(year: StudyYearResponse): void {
  currentTarget.value = year
  currentOpen.value = true
}

function openToggleReadonly(year: StudyYearResponse): void {
  readonlyTarget.value = year
  readonlyOpen.value = true
}

function canSetCurrent(year: StudyYearResponse): boolean {
  return !year.is_current && !year.is_readonly
}

function canDelete(year: StudyYearResponse): boolean {
  return !year.is_current && !year.is_readonly
}

function withTooltip(
  text: string,
  button: ReturnType<typeof h>
): ReturnType<typeof h> {
  return h(UTooltip, { text }, { default: () => button })
}

function statusBadge(
  value: boolean,
  activeLabel: string,
  inactiveLabel: string
): ReturnType<typeof h> {
  return h(
    UBadge,
    {
      color: value ? 'success' : 'neutral',
      variant: 'subtle'
    },
    () => value ? activeLabel : inactiveLabel
  )
}

const columns: TableColumn<StudyYearResponse>[] = [
  {
    accessorKey: 'code',
    header: t('studyYears.columns.code')
  },
  {
    accessorKey: 'name',
    header: t('studyYears.columns.name')
  },
  {
    accessorKey: 'is_current',
    header: t('studyYears.columns.isCurrent'),
    cell: ({ row }) => statusBadge(
      row.original.is_current,
      t('studyYears.status.current'),
      t('studyYears.status.notCurrent')
    )
  },
  {
    accessorKey: 'is_readonly',
    header: t('studyYears.columns.isReadonly'),
    cell: ({ row }) => h(
      UBadge,
      {
        color: row.original.is_readonly ? 'warning' : 'neutral',
        variant: 'subtle'
      },
      () => row.original.is_readonly
        ? t('studyYears.status.readonly')
        : t('studyYears.status.editable')
    )
  },
  {
    accessorKey: 'is_active',
    header: t('studyYears.columns.isActive'),
    cell: ({ row }) => h(
      UBadge,
      {
        color: row.original.is_active ? 'success' : 'error',
        variant: 'subtle'
      },
      () => row.original.is_active
        ? t('studyYears.status.active')
        : t('studyYears.status.inactive')
    )
  },
  {
    id: 'actions',
    cell: ({ row }) => h('div', { class: 'flex justify-end gap-1' }, [
      ...(canSetCurrent(row.original)
        ? [withTooltip(
            t('studyYears.actions.setCurrent'),
            h(UButton, {
              'icon': 'i-lucide-calendar-check',
              'color': 'neutral',
              'variant': 'ghost',
              'size': 'sm',
              'aria-label': t('studyYears.actions.setCurrent'),
              'onClick': () => openSetCurrent(row.original)
            })
          )]
        : []),
      ...(!row.original.is_current
        ? [withTooltip(
            row.original.is_readonly
              ? t('studyYears.actions.unlock')
              : t('studyYears.actions.lock'),
            h(UButton, {
              'icon': row.original.is_readonly
                ? 'i-lucide-lock-open'
                : 'i-lucide-lock',
              'color': 'neutral',
              'variant': 'ghost',
              'size': 'sm',
              'aria-label': row.original.is_readonly
                ? t('studyYears.actions.unlock')
                : t('studyYears.actions.lock'),
              'onClick': () => openToggleReadonly(row.original)
            })
          )]
        : []),
      withTooltip(
        t('studyYears.actions.edit'),
        h(UButton, {
          'icon': 'i-lucide-pencil',
          'color': 'neutral',
          'variant': 'ghost',
          'size': 'sm',
          'aria-label': t('studyYears.actions.edit'),
          'onClick': () => openEdit(row.original.id)
        })
      ),
      ...(canDelete(row.original)
        ? [withTooltip(
            t('studyYears.actions.delete'),
            h(UButton, {
              'icon': 'i-lucide-trash',
              'color': 'error',
              'variant': 'ghost',
              'size': 'sm',
              'aria-label': t('studyYears.actions.delete'),
              'onClick': () => openDelete(row.original)
            })
          )]
        : [])
    ])
  }
]
</script>

<template>
  <UDashboardPanel id="study-years">
    <template #header>
      <UDashboardNavbar :title="t('studyYears.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('studyYears.add')"
            icon="i-lucide-plus"
            @click="openCreate"
          />
          <MasterDataStudyYearFormDialog
            v-model:open="formOpen"
            :study-year-id="selectedYearId"
            @saved="refresh()"
          />
          <MasterDataStudyYearDeleteDialog
            v-model:open="deleteOpen"
            :study-year="deleteTarget"
            @deleted="refresh()"
          />
          <MasterDataStudyYearSetCurrentDialog
            v-model:open="currentOpen"
            :study-year="currentTarget"
            @changed="refresh()"
          />
          <MasterDataStudyYearToggleReadonlyDialog
            v-model:open="readonlyOpen"
            :study-year="readonlyTarget"
            @changed="refresh()"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('studyYears.error')"
        :description="error.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('studyYears.retry')"
            @click="refresh()"
          />
        </template>
      </UAlert>

      <div
        v-if="status === 'pending'"
        class="space-y-2"
        :aria-label="t('studyYears.loading')"
      >
        <div class="grid grid-cols-6 gap-4 px-4 py-2">
          <USkeleton
            v-for="column in 6"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 8"
          :key="`row-${row}`"
          class="grid grid-cols-6 gap-4 border-t border-default px-4 py-3"
        >
          <USkeleton
            v-for="column in 6"
            :key="`cell-${row}-${column}`"
            class="h-8 w-full"
          />
        </div>
      </div>

      <UTable
        v-else
        ref="table"
        v-model:pagination="pagination"
        :pagination-options="{
          getPaginationRowModel: getPaginationRowModel()
        }"
        class="shrink-0"
        :data="rows"
        :columns="columns"
        :empty="t('studyYears.empty')"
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
