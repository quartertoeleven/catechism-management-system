<script setup lang="ts">
import {
  listCatechists,
  type CatechistListResponse
} from '~/generated-client'
import { catechistLabel } from '~/utils/catechist'

interface SelectedCatechistSeed {
  id: string
  code?: string | null
  full_name?: string | null
  title_name?: string | null
  saint_name?: string | null
}

interface SelectedCatechistDetails {
  id: string
  code: string | null
  full_name: string | null
  title_name: string | null
  saint_name: string | null
}

interface CatechistOption {
  label: string
  value: string
  code: string
  full_name: string
  title_name: string | null
  saint_name: string | null
}

const SEARCH_DEBOUNCE_MS = 250
const MIN_SEARCH_LENGTH = 2
const SEARCH_PAGE_SIZE = 20
const HYDRATE_PAGE_SIZE = 1
const LOAD_ERROR_TOAST_ID = 'catechist-picker-load-error'

const model = defineModel<string | null>({ default: null })

const props = withDefaults(defineProps<{
  placeholder?: string
  disabled?: boolean
  clearable?: boolean
  selectedCatechist?: SelectedCatechistSeed | null
}>(), {
  placeholder: undefined,
  disabled: false,
  clearable: true,
  selectedCatechist: null
})

const { t } = useI18n()
const toast = useToast()

type CatechistResponse = CatechistListResponse['items'][number]

const open = ref(false)
const searchTerm = ref('')
const searchItems = ref<CatechistOption[]>([])
const selectedDetails = ref<SelectedCatechistDetails | null>(null)
const loading = ref(false)
const failed = ref(false)

let searchRequestId = 0
let searchTimer: ReturnType<typeof setTimeout> | undefined
let hydrationRequestId = 0
let hydratingId: string | null = null

const resolvedPlaceholder = computed(
  () => props.placeholder ?? t('common.catechistPicker.placeholder')
)

const selectedLabel = computed(() => {
  const selected = selectedDetails.value
  if (!selected) {
    return undefined
  }
  if (selected.code && selected.full_name) {
    return catechistLabel(selected)
  }
  return selected.full_name ?? selected.code ?? undefined
})

const displayedItems = computed(
  () => loading.value ? [] : searchItems.value
)

function toOption(catechist: CatechistResponse): CatechistOption {
  return {
    label: catechistLabel(catechist),
    value: catechist.id,
    code: catechist.code,
    full_name: catechist.full_name,
    title_name: catechist.title_name,
    saint_name: catechist.saint_name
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

function cancelHydration(): void {
  if (hydratingId === null) {
    return
  }
  hydrationRequestId += 1
  hydratingId = null
}

function knownSelectedDetails(id: string): SelectedCatechistDetails | null {
  const option = searchItems.value.find(item => item.value === id)
  if (option) {
    return {
      id: option.value,
      code: option.code,
      full_name: option.full_name,
      title_name: option.title_name,
      saint_name: option.saint_name
    }
  }
  const seed = props.selectedCatechist
  if (seed?.id === id) {
    return {
      id,
      code: seed.code ?? null,
      full_name: seed.full_name ?? null,
      title_name: seed.title_name ?? null,
      saint_name: seed.saint_name ?? null
    }
  }
  return null
}

async function hydrateSelected(id: string): Promise<void> {
  const requestId = ++hydrationRequestId
  hydratingId = id

  try {
    const result = await listCatechists({
      query: {
        ids: [id],
        include_inactive: true,
        page_size: HYDRATE_PAGE_SIZE
      }
    })
    if (requestId !== hydrationRequestId || model.value !== id) {
      return
    }
    const catechist = result.items[0]
    if (!catechist) {
      return
    }
    selectedDetails.value = {
      id: catechist.id,
      code: catechist.code,
      full_name: catechist.full_name,
      title_name: catechist.title_name,
      saint_name: catechist.saint_name
    }
  } catch {
    if (requestId === hydrationRequestId) {
      notifyLoadError()
    }
  } finally {
    if (requestId === hydrationRequestId) {
      hydratingId = null
    }
  }
}

function ensureHydrated(): void {
  const selected = selectedDetails.value
  if (!selected) {
    cancelHydration()
    return
  }
  if (selected.code && selected.full_name && selected.title_name) {
    cancelHydration()
    return
  }
  if (hydratingId === selected.id) {
    return
  }
  void hydrateSelected(selected.id)
}

function syncModelSelection(id: string | null): void {
  if (id === null) {
    cancelHydration()
    selectedDetails.value = null
    return
  }
  if (selectedDetails.value?.id === id) {
    ensureHydrated()
    return
  }
  selectedDetails.value = knownSelectedDetails(id) ?? {
    id,
    code: null,
    full_name: null,
    title_name: null,
    saint_name: null
  }
  ensureHydrated()
}

function updateSelectedFromSearchResults(): void {
  const selected = selectedDetails.value
  if (!selected || (selected.code && selected.full_name && selected.title_name)) {
    return
  }
  const option = searchItems.value.find(item => item.value === selected.id)
  if (!option) {
    return
  }
  selectedDetails.value = {
    id: option.value,
    code: option.code,
    full_name: option.full_name,
    title_name: option.title_name,
    saint_name: option.saint_name
  }
  ensureHydrated()
}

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
    updateSelectedFromSearchResults()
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

function onModelUpdate(value: string | null | undefined): void {
  const next = value ?? null
  model.value = next
  syncModelSelection(next)
}

function applySelectedCatechist(seed: SelectedCatechistSeed | null): void {
  if (!seed || model.value !== seed.id) {
    return
  }
  const current = selectedDetails.value?.id === seed.id
    ? selectedDetails.value
    : null
  selectedDetails.value = {
    id: seed.id,
    code: seed.code ?? current?.code ?? null,
    full_name: seed.full_name ?? current?.full_name ?? null,
    title_name: seed.title_name ?? current?.title_name ?? null,
    saint_name: seed.saint_name ?? current?.saint_name ?? null
  }
  ensureHydrated()
}

watch(model, (id) => {
  syncModelSelection(id)
})

watch(
  () => props.selectedCatechist,
  (seed) => {
    applySelectedCatechist(seed)
  },
  { immediate: true }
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
    :model-value="model ?? undefined"
    :items="displayedItems"
    value-key="value"
    :placeholder="resolvedPlaceholder"
    :search-input="{
      placeholder: t('common.catechistPicker.searchPlaceholder')
    }"
    :ignore-filter="true"
    :clear="clearable"
    :disabled="disabled"
    :loading="loading"
    :open="open"
    :reset-search-term-on-blur="false"
    :reset-search-term-on-select="false"
    class="w-full"
    @update:open="open = $event"
    @update:model-value="onModelUpdate"
  >
    <template #default="{ ui }">
      <span
        v-if="selectedLabel"
        data-slot="value"
        :class="ui.value()"
      >
        {{ selectedLabel }}
      </span>
      <span
        v-else
        data-slot="placeholder"
        :class="ui.placeholder()"
      >
        {{ resolvedPlaceholder }}
      </span>
    </template>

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
