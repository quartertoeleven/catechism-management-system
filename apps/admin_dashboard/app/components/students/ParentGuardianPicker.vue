<script setup lang="ts">
import {
  listParentGuardians,
  type ParentGuardianResponse
} from '~/generated-client'
import { parentGuardianLabel } from '~/utils/parent-guardian'

interface ParentGuardianOption {
  label: string
  value: string
  guardian: ParentGuardianResponse
}

const props = withDefaults(defineProps<{
  excludedIds?: string[]
  placeholder?: string
  disabled?: boolean
}>(), {
  excludedIds: () => [],
  placeholder: undefined,
  disabled: false
})

const model = defineModel<string | null>({ default: null })

const { t } = useI18n()
const toast = useToast()

const SEARCH_DEBOUNCE_MS = 250
const PAGE_SIZE = 20
const LOAD_ERROR_TOAST_ID = 'parent-guardian-picker-load-error'

const open = ref(false)
const searchTerm = ref('')
const searchItems = ref<ParentGuardianOption[]>([])
const selected = ref<ParentGuardianResponse | null>(null)
const loading = ref(false)
const failed = ref(false)

let searchRequestId = 0
let searchTimer: ReturnType<typeof setTimeout> | undefined

const resolvedPlaceholder = computed(
  () => props.placeholder ?? t('dictionary.parentGuardians.picker.placeholder')
)

const selectedLabel = computed(() => {
  if (!selected.value) {
    return undefined
  }
  return parentGuardianLabel({
    fullName: selected.value.full_name,
    saintName: selected.value.saint_name ?? ''
  })
})

const displayedItems = computed(
  () => loading.value ? [] : searchItems.value
)

function toOption(guardian: ParentGuardianResponse): ParentGuardianOption {
  return {
    label: parentGuardianLabel({
      fullName: guardian.full_name,
      saintName: guardian.saint_name ?? ''
    }),
    value: guardian.id,
    guardian
  }
}

function clearSearchTimer(): boolean {
  if (searchTimer === undefined) {
    return false
  }
  clearTimeout(searchTimer)
  searchTimer = undefined
  return true
}

async function runSearch(term: string): Promise<void> {
  const requestId = ++searchRequestId
  loading.value = true
  failed.value = false

  try {
    const result = await listParentGuardians({
      query: {
        ...(term ? { query: term } : {}),
        page_size: PAGE_SIZE
      }
    })
    if (requestId !== searchRequestId) {
      return
    }
    const excluded = new Set(props.excludedIds)
    searchItems.value = result.items
      .filter(guardian => !excluded.has(guardian.id))
      .map(toOption)
    if (model.value !== null) {
      const found = searchItems.value.find(item => item.value === model.value)
      if (found) {
        selected.value = found.guardian
      }
    }
  } catch {
    if (requestId !== searchRequestId) {
      return
    }
    failed.value = true
    toast.add({
      id: LOAD_ERROR_TOAST_ID,
      title: t('dictionary.parentGuardians.picker.loadError'),
      color: 'error'
    })
  } finally {
    if (requestId === searchRequestId) {
      loading.value = false
    }
  }
}

function onModelUpdate(value: string | null | undefined): void {
  const next = value ?? null
  model.value = next
  if (next === null) {
    selected.value = null
    return
  }
  const found = searchItems.value.find(item => item.value === next)
  if (found) {
    selected.value = found.guardian
  }
}

watch(model, (value) => {
  if (value === null || value === undefined) {
    selected.value = null
    return
  }
  if (selected.value?.id === value) {
    return
  }
  const found = searchItems.value.find(item => item.value === value)
  selected.value = found?.guardian ?? null
})

watch(searchTerm, (term) => {
  if (!open.value) {
    return
  }
  clearSearchTimer()
  searchRequestId += 1
  failed.value = false
  loading.value = true
  searchTimer = setTimeout(() => {
    searchTimer = undefined
    void runSearch(term.trim())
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
  void runSearch(searchTerm.value.trim())
})

watch(
  () => props.excludedIds,
  (excludedIds) => {
    const excluded = new Set(excludedIds)
    searchItems.value = searchItems.value.filter(
      item => !excluded.has(item.value)
    )
    if (model.value !== null && excluded.has(model.value)) {
      model.value = null
      selected.value = null
    }
  }
)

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
      placeholder: t('dictionary.parentGuardians.picker.searchPlaceholder')
    }"
    :ignore-filter="true"
    :clear="true"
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
      <span v-if="loading">
        {{ t('dictionary.parentGuardians.picker.searching') }}
      </span>
      <span v-else-if="failed">
        {{ t('dictionary.parentGuardians.picker.loadError') }}
      </span>
      <span v-else>
        {{ t('dictionary.parentGuardians.picker.noResults') }}
      </span>
    </template>
  </USelectMenu>
</template>
