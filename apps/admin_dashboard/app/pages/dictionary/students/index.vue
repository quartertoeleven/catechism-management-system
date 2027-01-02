<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import {
  listStudents,
  type StudentListResponse
} from '~/generated-client'
import StudentCreateDialog from '~/components/students/StudentCreateDialog.vue'
import StudentCreatedDialog from '~/components/students/StudentCreatedDialog.vue'
import { formatStudentDate } from '~/utils/student'

type StudentResponse = StudentListResponse['items'][number]

const PAGE_SIZES = [10, 20, 50, 100] as const
type PageSize = typeof PAGE_SIZES[number]

const DEFAULT_PAGE = 1
const DEFAULT_PAGE_SIZE: PageSize = 20
const SEARCH_DEBOUNCE_MS = 300

const NuxtLink = resolveComponent('NuxtLink')
const UBadge = resolveComponent('UBadge')

const route = useRoute()
const router = useRouter()
const { t } = useI18n()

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

const activeFilter = computed(() => {
  const value = scalarQueryValue(route.query.q) ?? ''
  return value.trim()
})
const currentPage = computed(() => parsePage(route.query.page))
const currentPageSize = computed(() => parsePageSize(route.query.page_size))

const searchInput = ref(activeFilter.value)
const items = ref<StudentResponse[]>([])
const total = ref(0)
const status = ref<'pending' | 'success' | 'error'>('pending')
const error = ref<Error | null>(null)

const createDialogOpen = ref(false)
const createdDialogOpen = ref(false)
const createdCode = ref<string | null>(null)

const pageSizeItems = PAGE_SIZES.map(size => ({
  label: String(size),
  value: String(size)
}))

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

  status.value = 'pending'
  error.value = null

  try {
    const result = await listStudents({
      query: {
        ...(filter ? { query: filter } : {}),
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
  [activeFilter, currentPage, currentPageSize],
  () => {
    void load()
  },
  { immediate: true }
)

onScopeDispose(clearSearchTimer)

function codeCell(student: StudentResponse) {
  return h(
    NuxtLink,
    {
      to: `/dictionary/students/${encodeURIComponent(student.code)}`,
      class: 'rounded-sm font-mono font-medium text-primary hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary'
    },
    () => student.code
  )
}

function identityCell(student: StudentResponse) {
  const saintName = student.saint_name?.trim() ?? ''
  return h(
    'div',
    { class: 'flex min-w-0 flex-col text-left leading-tight' },
    [
      saintName
        ? h(
            'span',
            { class: 'truncate text-xs font-normal text-muted' },
            saintName
          )
        : null,
      h(
        'span',
        { class: 'truncate font-medium' },
        student.full_name
      )
    ]
  )
}

function birthDateCell(student: StudentResponse) {
  const formatted = student.date_of_birth
    ? formatStudentDate(student.date_of_birth)
    : ''
  if (!formatted) {
    return h(
      'span',
      { class: 'text-sm text-muted' },
      t('dictionary.students.profile.notUpdated')
    )
  }
  return h('span', { class: 'text-sm' }, formatted)
}

function onStudentCreated(code: string): void {
  createdCode.value = code
  createdDialogOpen.value = true
  void load()
}

function onViewCreatedStudent(code: string): void {
  void router.push(`/dictionary/students/${encodeURIComponent(code)}`)
}

const columns = computed<TableColumn<StudentResponse>[]>(() => [
  {
    accessorKey: 'code',
    header: t('dictionary.students.columns.code'),
    cell: ({ row }) => codeCell(row.original)
  },
  {
    id: 'identity',
    header: t('dictionary.students.columns.fullName'),
    cell: ({ row }) => identityCell(row.original)
  },
  {
    id: 'gender',
    header: t('dictionary.students.columns.gender'),
    cell: ({ row }) => h(
      'span',
      { class: 'text-sm' },
      t(`dictionary.students.profile.genders.${row.original.gender}`)
    )
  },
  {
    id: 'date_of_birth',
    header: t('dictionary.students.columns.dateOfBirth'),
    cell: ({ row }) => birthDateCell(row.original)
  },
  {
    accessorKey: 'is_active',
    header: t('dictionary.students.columns.isActive'),
    meta: {
      class: {
        th: 'w-36',
        td: 'w-36'
      }
    },
    cell: ({ row }) => h(
      UBadge,
      {
        color: row.original.is_active ? 'success' : 'error',
        variant: 'subtle'
      },
      () => row.original.is_active
        ? t('dictionary.students.status.active')
        : t('dictionary.students.status.inactive')
    )
  }
])
</script>

<template>
  <UDashboardPanel
    id="dictionary-students"
    :ui="{ body: 'min-h-0 gap-0 overflow-hidden' }"
  >
    <template #header>
      <UDashboardNavbar :title="t('dictionary.students.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            :label="t('dictionary.students.add')"
            icon="i-lucide-plus"
            @click="createDialogOpen = true"
          />
          <StudentCreateDialog
            v-model:open="createDialogOpen"
            @created="onStudentCreated"
          />
          <StudentCreatedDialog
            v-model:open="createdDialogOpen"
            :code="createdCode"
            @view="onViewCreatedStudent"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
        <UInput
          :model-value="searchInput"
          icon="i-lucide-search"
          :placeholder="t('dictionary.students.searchPlaceholder')"
          :aria-label="t('dictionary.students.searchLabel')"
          class="w-full sm:min-w-0 sm:flex-1"
          @update:model-value="onSearchInput"
        />
      </div>

      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('dictionary.students.error')"
        :description="error.message"
        class="my-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('dictionary.students.retry')"
            @click="load()"
          />
        </template>
      </UAlert>

      <div
        v-if="status === 'pending'"
        class="min-h-0 flex-1 space-y-2 overflow-auto"
        :aria-label="t('dictionary.students.loading')"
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
        :empty="t('dictionary.students.empty')"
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
              {{ t('dictionary.students.pageSize') }}
            </span>
            <USelect
              :model-value="String(currentPageSize)"
              :items="pageSizeItems"
              :aria-label="t('dictionary.students.pageSize')"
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
