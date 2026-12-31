<script setup lang="ts">
import {
  listCatechists,
  type CatechistListResponse
} from '~/generated-client'

interface SelectedCatechistSeed {
  id: string
  code?: string | null
  full_name?: string | null
}

interface SelectedCatechistDetails {
  id: string
  code: string | null
  full_name: string | null
}

interface CatechistOption {
  label: string
  value: string
  code: string
  full_name: string
}

const SEARCH_DEBOUNCE_MS = 250
const MIN_SEARCH_LENGTH = 2
const SEARCH_PAGE_SIZE = 20
const MAX_PAGE_SIZE = 100
const LOAD_ERROR_TOAST_ID = 'catechist-multi-picker-load-error'

const model = defineModel<string[]>({ default: () => [] })

const props = withDefaults(defineProps<{
  placeholder?: string
  disabled?: boolean
  selectedCatechists?: SelectedCatechistSeed[]
}>(), {
  placeholder: undefined,
  disabled: false,
  selectedCatechists: () => []
})

const { t } = useI18n()
const toast = useToast()

type CatechistResponse = CatechistListResponse['items'][number]

const open = ref(false)
const searchTerm = ref('')
const searchItems = ref<CatechistOption[]>([])
const selectedDetails = ref<SelectedCatechistDetails[]>([])
const loading = ref(false)
const failed = ref(false)

let searchRequestId = 0
let hydrateRequestId = 0
let searchTimer: ReturnType<typeof setTimeout> | undefined

const resolvedPlaceholder = computed(
  () => props.placeholder ?? t('common.catechistPicker.placeholder')
)

function catechistLabel(fullName: string, code: string): string {
  return `${fullName} (${code})`
}

function toOption(catechist: CatechistResponse): CatechistOption {
  return {
    label: catechistLabel(catechist.full_name, catechist.code),
    value: catechist.id,
    code: catechist.code,
    full_name: catechist.full_name
  }
}

function notifyLoadError(): void {
  toast.add({
    id: LOAD_ERROR_TOAST_ID,
    title: t('common.catechistPicker.loadError'),
    color: 'error'
  })
}

function clearSearchTimer(): boolean {
  if (searchTimer === undefined) {
    return false
  }
  clearTimeout(searchTimer)
  searchTimer = undefined
  return true
}

async function fetchByIds(ids: string[]): Promise<CatechistResponse[]> {
  const items: CatechistResponse[] = []
  let page = 1

  while (true) {
    const result = await listCatechists({
      query: {
        ids,
        include_inactive: true,
        page,
        page_size: MAX_PAGE_SIZE
      }
    })
    items.push(...result.items)
    if (items.length >= result.total || result.items.length === 0) {
      return items
    }
    page += 1
  }
}

async function hydrateMissing(ids: string[]): Promise<void> {
  const missing = ids.filter((id) => {
    const detail = selectedDetails.value.find(item => item.id === id)
    return !detail || !detail.code || !detail.full_name
  })
  if (missing.length === 0) {
    return
  }

  const requestId = ++hydrateRequestId
  try {
    const hydrated = await fetchByIds(missing)
    if (requestId !== hydrateRequestId) {
      return
    }
    const byId = new Map(hydrated.map(catechist => [catechist.id, catechist]))
    const selectedIds = new Set(model.value)
    selectedDetails.value = selectedDetails.value
      .filter(item => selectedIds.has(item.id))
      .map((item) => {
        const catechist = byId.get(item.id)
        if (!catechist) {
          return item
        }
        return {
          id: catechist.id,
          code: catechist.code,
          full_name: catechist.full_name
        }
      })
  } catch {
    if (requestId === hydrateRequestId) {
      notifyLoadError()
    }
  }
}

function syncSelectedDetails(): void {
  const ids = model.value
  const current = new Map(selectedDetails.value.map(item => [item.id, item]))
  const seeds = new Map(props.selectedCatechists.map(seed => [seed.id, seed]))
  const search = new Map(searchItems.value.map(option => [
    option.value,
    {
      id: option.value,
      code: option.code,
      full_name: option.full_name
    }
  ]))

  selectedDetails.value = ids.map((id) => {
    const existing = current.get(id)
    if (existing && existing.code && existing.full_name) {
      return existing
    }
    const seed = seeds.get(id)
    if (seed) {
      return {
        id,
        code: seed.code ?? existing?.code ?? null,
        full_name: seed.full_name ?? existing?.full_name ?? null
      }
    }
    const option = search.get(id)
    if (option && option.code && option.full_name) {
      return option
    }
    return existing ?? { id, code: null, full_name: null }
  })

  void hydrateMissing(ids)
}

const selectedOptions = computed<CatechistOption[]>(() => selectedDetails.value.map(detail => ({
  label: detail.code && detail.full_name
    ? catechistLabel(detail.full_name, detail.code)
    : detail.full_name ?? detail.code ?? detail.id,
  value: detail.id,
  code: detail.code ?? '',
  full_name: detail.full_name ?? ''
})))

const displayedItems = computed<CatechistOption[]>(() => {
  const selectedIds = new Set(selectedOptions.value.map(option => option.value))
  const searched = loading.value
    ? []
    : searchItems.value.filter(option => !selectedIds.has(option.value))
  return [...selectedOptions.value, ...searched]
})

async function runSearch(term: string): Promise<void> {
  const normalized = term.trim()
  if (normalized.length < MIN_SEARCH_LENGTH) {
    searchRequestId += 1
    loading.value = false
    failed.value = false
    searchItems.value = []
    return
  }

  const requestId = ++searchRequestId
  loading.value = true
  failed.value = false

  try {
    const result = await listCatechists({
      query: {
        query: normalized,
        page_size: SEARCH_PAGE_SIZE
      }
    })
    if (requestId !== searchRequestId) {
      return
    }
    searchItems.value = result.items.map(toOption)
    syncSelectedDetails()
  } catch {
    if (requestId !== searchRequestId) {
      return
    }
    failed.value = true
    notifyLoadError()
  } finally {
    if (requestId === searchRequestId) {
      loading.value = false
    }
  }
}

function onModelUpdate(value: string[] | undefined): void {
  model.value = value ?? []
  syncSelectedDetails()
}

watch(model, () => {
  syncSelectedDetails()
}, { deep: true, immediate: true })

watch(
  () => props.selectedCatechists,
  () => {
    syncSelectedDetails()
  },
  { deep: true }
)

watch(searchTerm, (term) => {
  if (!open.value) {
    return
  }
  clearSearchTimer()
  searchRequestId += 1
  failed.value = false

  const normalized = term.trim()
  if (normalized.length < MIN_SEARCH_LENGTH) {
    loading.value = false
    searchItems.value = []
    return
  }

  loading.value = true
  searchTimer = setTimeout(() => {
    searchTimer = undefined
    void runSearch(term)
  }, SEARCH_DEBOUNCE_MS)
})

watch(open, (isOpen) => {
  if (!isOpen) {
    if (clearSearchTimer()) {
      loading.value = false
    }
    return
  }
  clearSearchTimer()
  void runSearch(searchTerm.value)
})

onScopeDispose(clearSearchTimer)
</script>

<template>
  <USelectMenu
    v-model:search-term="searchTerm"
    :model-value="model"
    :items="displayedItems"
    value-key="value"
    multiple
    :placeholder="resolvedPlaceholder"
    :search-input="{
      placeholder: t('common.catechistPicker.searchPlaceholder')
    }"
    :ignore-filter="true"
    :disabled="disabled"
    :loading="loading"
    :open="open"
    :reset-search-term-on-blur="false"
    :reset-search-term-on-select="false"
    class="w-full"
    @update:open="open = $event"
    @update:model-value="onModelUpdate"
  >
    <template #empty>
      <span v-if="searchTerm.trim().length < MIN_SEARCH_LENGTH">
        {{
          t('common.catechistPicker.minChars', {
            count: MIN_SEARCH_LENGTH
          })
        }}
      </span>
      <span v-else-if="loading">
        {{ t('common.catechistPicker.searching') }}
      </span>
      <span v-else-if="failed">
        {{ t('common.catechistPicker.loadError') }}
      </span>
      <span v-else>
        {{ t('common.catechistPicker.noResults') }}
      </span>
    </template>
  </USelectMenu>
</template>
