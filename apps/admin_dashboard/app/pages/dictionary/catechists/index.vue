<script setup lang="ts">
import type { DropdownMenuItem, TableColumn } from '@nuxt/ui'
import {
  listCatechists,
  type CatechistListResponse
} from '~/generated-client'
import CatechistActiveDialog from '~/components/catechists/CatechistActiveDialog.vue'
import CatechistCreateDialog from '~/components/catechists/CatechistCreateDialog.vue'
import CatechistCreatedDialog from '~/components/catechists/CatechistCreatedDialog.vue'
import CatechistUnitsDialog from '~/components/catechists/CatechistUnitsDialog.vue'

type CatechistResponse = CatechistListResponse['items'][number]

const PAGE_SIZES = [10, 20, 50, 100] as const
type PageSize = typeof PAGE_SIZES[number]

type StatusFilter = 'active' | 'inactive' | 'all'
type AssignmentFilter = 'all' | 'assigned' | 'unassigned'

const DEFAULT_PAGE = 1
const DEFAULT_PAGE_SIZE: PageSize = 20
const DEFAULT_STATUS_FILTER: StatusFilter = 'active'
const DEFAULT_ASSIGNMENT_FILTER: AssignmentFilter = 'all'
const SEARCH_DEBOUNCE_MS = 300

const NuxtLink = resolveComponent('NuxtLink')
const UBadge = resolveComponent('UBadge')
const UButton = resolveComponent('UButton')
const UDropdownMenu = resolveComponent('UDropdownMenu')

const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const { selectedCode, isInitialized } = useSelectedStudyYear()

function scalarQueryValue(value: unknown): string | undefined {
  if (Array.isArray(value)) {
    return scalarQueryValue(value[0])
  }
  if (typeof value === 'string' || typeof value === 'number') {
    return String(value)
  }
  return undefined
}

function parsePage(value: unknown): number {
  const parsed = Number(scalarQueryValue(value))
  return Number.isInteger(parsed) && parsed >= DEFAULT_PAGE
    ? parsed
    : DEFAULT_PAGE
}

function parsePageSize(value: unknown): PageSize {
  const parsed = Number(scalarQueryValue(value))
  return PAGE_SIZES.includes(parsed as PageSize)
    ? parsed as PageSize
    : DEFAULT_PAGE_SIZE
}

function normalizeQuery(query: Record<string, unknown>): string {
  const entries = Object.entries(query)
    .filter(([, value]) => value !== undefined)
    .map(([key, value]) => [
      key,
      Array.isArray(value)
        ? value.map(item => String(item))
        : String(value)
    ] as const)
    .sort(([left], [right]) => left.localeCompare(right))
  return JSON.stringify(entries)
}

function parseStatusFilter(value: unknown): StatusFilter {
  const parsed = scalarQueryValue(value)
  return parsed === 'all' || parsed === 'inactive'
    ? parsed
    : DEFAULT_STATUS_FILTER
}

function parseAssignmentFilter(value: unknown): AssignmentFilter {
  const parsed = scalarQueryValue(value)
  return parsed === 'assigned' || parsed === 'unassigned'
    ? parsed
    : DEFAULT_ASSIGNMENT_FILTER
}

const activeFilter = computed(() => {
  const value = scalarQueryValue(route.query.q) ?? ''
  return value.trim()
})
const currentPage = computed(() => parsePage(route.query.page))
const currentPageSize = computed(() => parsePageSize(route.query.page_size))
const currentStatusFilter = computed(() => parseStatusFilter(route.query.status))
const currentAssignmentFilter = computed(() => (
  parseAssignmentFilter(route.query.assignment)
))

const searchInput = ref(activeFilter.value)
const items = ref<CatechistResponse[]>([])
const total = ref(0)
const status = ref<'pending' | 'success' | 'error'>('pending')
const error = ref<Error | null>(null)

const createDialogOpen = ref(false)
const createdDialogOpen = ref(false)
const createdCode = ref<string | null>(null)
const activeDialogOpen = ref(false)
const activeDialogTarget = ref<CatechistResponse | null>(null)
const unitsDialogOpen = ref(false)
const unitsDialogTarget = ref<CatechistResponse | null>(null)

const pageSizeItems = PAGE_SIZES.map(size => ({
  label: String(size),
  value: String(size)
}))

const statusFilterItems = computed(() => [
  { label: t('dictionary.catechists.filters.all'), value: 'all' },
  {
    label: t('dictionary.catechists.status.active'),
    value: 'active'
  },
  {
    label: t('dictionary.catechists.status.inactive'),
    value: 'inactive'
  }
])

const assignmentFilterItems = computed(() => [
  { label: t('dictionary.catechists.filters.all'), value: 'all' },
  {
    label: t('dictionary.catechists.filters.assigned'),
    value: 'assigned'
  },
  {
    label: t('dictionary.catechists.filters.unassigned'),
    value: 'unassigned'
  }
])

const currentStatusLabel = computed(() => (
  statusFilterItems.value.find(item => item.value === currentStatusFilter.value)?.label ?? ''
))
const currentAssignmentLabel = computed(() => (
  assignmentFilterItems.value.find(item => item.value === currentAssignmentFilter.value)?.label ?? ''
))

let loadRequestId = 0
let searchTimer: ReturnType<typeof setTimeout> | undefined

function clearSearchTimer(): void {
  if (searchTimer === undefined) {
    return
  }
  clearTimeout(searchTimer)
  searchTimer = undefined
}

async function updateQuery(
  updates: Record<string, string | undefined>
): Promise<void> {
  const nextQuery: Record<
    string,
    string | null | (string | null)[]
  > = {}
  for (const [key, value] of Object.entries(route.query)) {
    if (!(key in updates)) {
      nextQuery[key] = value
    }
  }
  for (const [key, value] of Object.entries(updates)) {
    if (value !== undefined) {
      nextQuery[key] = value
    }
  }
  if (normalizeQuery(nextQuery) === normalizeQuery(route.query)) {
    return
  }
  await router.replace({ query: nextQuery })
}

function onSearchInput(value: string | number): void {
  searchInput.value = String(value)
  clearSearchTimer()
  searchTimer = setTimeout(() => {
    searchTimer = undefined
    void updateQuery({
      q: searchInput.value.trim() || undefined,
      page: undefined
    })
  }, SEARCH_DEBOUNCE_MS)
}

function goToPage(page: number): void {
  if (page === currentPage.value) {
    return
  }
  void updateQuery({
    page: page > DEFAULT_PAGE ? String(page) : undefined
  })
}

function onStatusFilterChange(value: string | number): void {
  const nextStatus = parseStatusFilter(value)
  if (nextStatus === currentStatusFilter.value) {
    return
  }
  void updateQuery({
    status: nextStatus === DEFAULT_STATUS_FILTER
      ? undefined
      : nextStatus,
    page: undefined
  })
}

function onAssignmentFilterChange(value: string | number): void {
  const nextAssignment = parseAssignmentFilter(value)
  if (nextAssignment === currentAssignmentFilter.value) {
    return
  }
  void updateQuery({
    assignment: nextAssignment === DEFAULT_ASSIGNMENT_FILTER
      ? undefined
      : nextAssignment,
    page: undefined
  })
}

function onPageSizeChange(value: string | number): void {
  const pageSize = parsePageSize(value)
  if (pageSize === currentPageSize.value) {
    return
  }
  void updateQuery({
    page_size: pageSize === DEFAULT_PAGE_SIZE
      ? undefined
      : String(pageSize),
    page: undefined
  })
}

async function load(): Promise<void> {
  const requestId = ++loadRequestId
  const page = currentPage.value
  const pageSize = currentPageSize.value
  const filter = activeFilter.value
  const studyYearCode = selectedCode.value
  const statusFilter = currentStatusFilter.value
  const assignmentFilter = currentAssignmentFilter.value

  status.value = 'pending'
  error.value = null

  if (!isInitialized.value) {
    return
  }

  const statusQuery = statusFilter === 'all'
    ? { include_inactive: true }
    : { is_active: statusFilter === 'active' }
  const assignmentQuery = assignmentFilter === 'all'
    ? {}
    : { assigned: assignmentFilter === 'assigned' }

  try {
    const result = await listCatechists({
      query: {
        ...(filter ? { query: filter } : {}),
        ...(studyYearCode
          ? { study_year_code: studyYearCode }
          : {}),
        ...statusQuery,
        ...assignmentQuery,
        page,
        page_size: pageSize
      }
    })
    if (requestId !== loadRequestId) {
      return
    }
    items.value = result.items
    total.value = result.total
    status.value = 'success'

    const totalPages = Math.max(1, Math.ceil(result.total / pageSize))
    if (page > totalPages) {
      void updateQuery({
        page: totalPages > DEFAULT_PAGE
          ? String(totalPages)
          : undefined
      })
    }
  } catch (err) {
    if (requestId !== loadRequestId) {
      return
    }
    error.value = err instanceof Error ? err : new Error(String(err))
    status.value = 'error'
  }
}

watch(activeFilter, (value) => {
  clearSearchTimer()
  searchInput.value = value
})

watch(
  [
    isInitialized,
    selectedCode,
    activeFilter,
    currentStatusFilter,
    currentAssignmentFilter,
    currentPage,
    currentPageSize
  ],
  () => {
    void load()
  },
  { immediate: true }
)

onScopeDispose(clearSearchTimer)

function codeCell(catechist: CatechistResponse) {
  return h(
    NuxtLink,
    {
      to: `/dictionary/catechists/${encodeURIComponent(catechist.code)}`,
      class: 'rounded-sm font-mono font-medium text-primary hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary'
    },
    () => catechist.code
  )
}

function identityCell(catechist: CatechistResponse) {
  const honorific = [
    catechist.title_name?.trim() ?? '',
    catechist.saint_name?.trim() ?? ''
  ].filter(Boolean).join(' ')

  return h(
    'div',
    { class: 'flex min-w-0 flex-col text-left leading-tight' },
    [
      honorific
        ? h(
            'span',
            { class: 'truncate text-xs font-normal text-muted' },
            honorific
          )
        : null,
      h(
        'span',
        { class: 'truncate font-medium' },
        catechist.full_name
      )
    ]
  )
}

function openActiveDialog(catechist: CatechistResponse): void {
  activeDialogTarget.value = catechist
  activeDialogOpen.value = true
}

function openUnitsDialog(catechist: CatechistResponse): void {
  if (!catechist.is_active || selectedCode.value === null) {
    return
  }
  unitsDialogTarget.value = catechist
  unitsDialogOpen.value = true
}

function onCatechistsChanged(): void {
  void load()
}

function onCatechistCreated(code: string): void {
  createdCode.value = code
  createdDialogOpen.value = true
  void load()
}

function onViewCreatedCatechist(code: string): void {
  void router.push(`/dictionary/catechists/${encodeURIComponent(code)}`)
}

function rowActions(catechist: CatechistResponse): DropdownMenuItem[] {
  return [
    {
      label: catechist.is_active
        ? t('dictionary.catechists.actions.deactivate')
        : t('dictionary.catechists.actions.activate'),
      icon: catechist.is_active
        ? 'i-lucide-user-x'
        : 'i-lucide-user-check',
      color: catechist.is_active ? 'error' : undefined,
      onSelect: () => openActiveDialog(catechist)
    },
    {
      label: t('dictionary.catechists.actions.assignUnits'),
      icon: 'i-lucide-book-open',
      disabled: !catechist.is_active || selectedCode.value === null,
      onSelect: () => openUnitsDialog(catechist)
    }
  ]
}

function currentUnitsCell(units: CatechistResponse['current_units']) {
  if (units.length === 0) {
    return h(
      'span',
      { class: 'text-muted' },
      t('dictionary.catechists.noCurrentUnits')
    )
  }
  return h(
    'div',
    { class: 'flex flex-wrap gap-1' },
    units.map(unit => h(
      UBadge,
      {
        key: unit.id,
        color: 'neutral',
        variant: 'subtle',
        title: unit.code
      },
      () => unit.name
    ))
  )
}

const columns = computed<TableColumn<CatechistResponse>[]>(() => [
  {
    accessorKey: 'code',
    header: t('dictionary.catechists.columns.code'),
    cell: ({ row }) => codeCell(row.original)
  },
  {
    id: 'identity',
    header: t('dictionary.catechists.columns.fullName'),
    cell: ({ row }) => identityCell(row.original)
  },
  {
    id: 'current_units',
    header: t('dictionary.catechists.columns.currentUnits'),
    cell: ({ row }) => currentUnitsCell(row.original.current_units)
  },
  {
    accessorKey: 'is_active',
    header: t('dictionary.catechists.columns.isActive'),
    cell: ({ row }) => h(
      UBadge,
      {
        color: row.original.is_active ? 'success' : 'error',
        variant: 'subtle'
      },
      () => row.original.is_active
        ? t('dictionary.catechists.status.active')
        : t('dictionary.catechists.status.inactive')
    )
  },
  {
    id: 'actions',
    header: '',
    meta: {
      class: {
        th: 'w-12',
        td: 'w-12'
      }
    },
    cell: ({ row }) => h('div', { class: 'flex justify-end' }, [
      h(
        UDropdownMenu,
        {
          items: rowActions(row.original),
          content: { align: 'end' }
        },
        () => h(UButton, {
          'icon': 'i-lucide-ellipsis-vertical',
          'color': 'neutral',
          'variant': 'ghost',
          'size': 'sm',
          'aria-label': t('dictionary.catechists.actions.menuLabel')
        })
      )
    ])
  }
])
</script>

<template>
  <UDashboardPanel
    id="dictionary-catechists"
    :ui="{ body: 'min-h-0 gap-0 overflow-hidden' }"
  >
    <template #header>
      <UDashboardNavbar :title="t('dictionary.catechists.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('dictionary.catechists.add')"
            icon="i-lucide-plus"
            @click="createDialogOpen = true"
          />
          <CatechistCreateDialog
            v-model:open="createDialogOpen"
            @created="onCatechistCreated"
          />
          <CatechistCreatedDialog
            v-model:open="createdDialogOpen"
            :code="createdCode"
            @view="onViewCreatedCatechist"
          />
          <CatechistActiveDialog
            v-model:open="activeDialogOpen"
            :catechist="activeDialogTarget"
            @changed="onCatechistsChanged"
          />
          <CatechistUnitsDialog
            v-model:open="unitsDialogOpen"
            :catechist="unitsDialogTarget"
            :study-year-code="selectedCode"
            @changed="onCatechistsChanged"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
        <UInput
          :model-value="searchInput"
          icon="i-lucide-search"
          :placeholder="t('dictionary.catechists.searchPlaceholder')"
          :aria-label="t('dictionary.catechists.searchLabel')"
          class="w-full sm:min-w-0 sm:flex-1"
          @update:model-value="onSearchInput"
        />
        <USelect
          :model-value="currentStatusFilter"
          :items="statusFilterItems"
          :aria-label="t('dictionary.catechists.filters.statusLabel')"
          class="w-full shrink-0 sm:w-60"
          @update:model-value="onStatusFilterChange"
        >
          <template #default>
            <span class="flex min-w-0 items-center gap-1.5">
              <span class="shrink-0 font-semibold text-highlighted">
                {{ t('dictionary.catechists.filters.statusPrefix') }}
              </span>
              <span class="truncate">{{ currentStatusLabel }}</span>
            </span>
          </template>
        </USelect>
        <USelect
          :model-value="currentAssignmentFilter"
          :items="assignmentFilterItems"
          :aria-label="t('dictionary.catechists.filters.assignmentLabel')"
          class="w-full shrink-0 sm:w-60"
          @update:model-value="onAssignmentFilterChange"
        >
          <template #default>
            <span class="flex min-w-0 items-center gap-1.5">
              <span class="shrink-0 font-semibold text-highlighted">
                {{ t('dictionary.catechists.filters.assignmentPrefix') }}
              </span>
              <span class="truncate">{{ currentAssignmentLabel }}</span>
            </span>
          </template>
        </USelect>
      </div>

      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('dictionary.catechists.error')"
        :description="error.message"
        class="my-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('dictionary.catechists.retry')"
            @click="load()"
          />
        </template>
      </UAlert>

      <div
        v-if="status === 'pending'"
        class="min-h-0 flex-1 space-y-2 overflow-auto"
        :aria-label="t('dictionary.catechists.loading')"
      >
        <div class="grid grid-cols-5 gap-4 px-4 py-2">
          <USkeleton
            v-for="column in 5"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 6"
          :key="`row-${row}`"
          class="grid grid-cols-5 gap-4 border-t border-default px-4 py-3"
        >
          <USkeleton
            v-for="column in 5"
            :key="`cell-${row}-${column}`"
            class="h-8 w-full"
          />
        </div>
      </div>

      <UTable
        v-else-if="status === 'success'"
        sticky="header"
        class="min-h-0 flex-1"
        :data="items"
        :columns="columns"
        :empty="t('dictionary.catechists.empty')"
        :ui="{
          base: 'table-fixed border-separate border-spacing-0',
          thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
          tbody: '[&>tr]:last:[&>td]:border-b-0',
          th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
          td: 'border-b border-default',
          separator: 'h-0'
        }"
      />

      <div
        v-if="status === 'success'"
        class="mt-auto flex flex-wrap items-center justify-between gap-3 border-t border-default pt-4"
      >
        <div class="text-sm text-muted">
          {{ t('common.total', { count: total }) }}
        </div>

        <div class="flex flex-wrap items-center gap-3">
          <div class="flex items-center gap-2">
            <span class="text-sm text-muted">
              {{ t('dictionary.catechists.pageSize') }}
            </span>
            <USelect
              :model-value="String(currentPageSize)"
              :items="pageSizeItems"
              :aria-label="t('dictionary.catechists.pageSize')"
              class="w-20"
              @update:model-value="onPageSizeChange"
            />
          </div>

          <UPagination
            :page="currentPage"
            :items-per-page="currentPageSize"
            :total="total"
            @update:page="goToPage"
          />
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
