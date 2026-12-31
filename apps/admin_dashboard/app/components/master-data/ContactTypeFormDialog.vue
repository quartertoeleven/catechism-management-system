<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createContactType,
  getContactType,
  restoreContactType,
  updateContactType,
  type ContactTypeDetailResponse
} from '~/generated-client'
import {
  CONTACT_TYPE_CODE_MAX_LENGTH,
  CONTACT_TYPE_CODE_PATTERN,
  CONTACT_TYPE_ICON_NAME_MAX_LENGTH,
  CONTACT_TYPE_NAME_MAX_LENGTH
} from '~/utils/contact-type'

const props = defineProps<{
  contactTypeCode: string | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404
const CONTACT_TYPE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL = 'contact_type_code_exists_as_soft_deleted'
const ICON_PREVIEW_DEBOUNCE_MS = 500
const ICON_PREVIEW_FETCH_TIMEOUT_MS = 2000
const DEFAULT_ICONIFY_API_ENDPOINT = 'https://api.iconify.design'
const DEFAULT_ICON_SELECTOR_PREFIX = 'i-'
const CONTACT_TYPE_ICON_PREFIXES = [
  { key: 'lucide', value: 'i-lucide-' },
  { key: 'thesvg', value: 'i-thesvg:' }
] as const

type ContactTypeIconPrefix = typeof CONTACT_TYPE_ICON_PREFIXES[number]['value']

const DEFAULT_CONTACT_TYPE_ICON_PREFIX: ContactTypeIconPrefix = 'i-lucide-'

interface IconRuntimeConfig {
  cssSelectorPrefix?: string
  collections?: string[]
  aliases?: Record<string, string>
  iconifyApiEndpoint?: string
}

const iconConfig = (useAppConfig() as { icon?: IconRuntimeConfig }).icon ?? {}
const iconCollections = new Set(iconConfig.collections ?? [])
const iconifyApiEndpoint = (
  iconConfig.iconifyApiEndpoint ?? DEFAULT_ICONIFY_API_ENDPOINT
).replace(/\/+$/, '')

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const restoring = ref(false)
const loadingDetail = ref(false)
const detailError = ref(false)
const detail = ref<ContactTypeDetailResponse | null>(null)
const serverCodeError = ref<string>()
const restoreTarget = ref<{ code: string, contactTypeName: string } | null>(null)

const isEdit = computed(() => props.contactTypeCode !== null)

const state = reactive<
  {
    code: string
    name: string
    iconPrefix: ContactTypeIconPrefix
    iconName: string
  }
>({
  code: '',
  name: '',
  iconPrefix: DEFAULT_CONTACT_TYPE_ICON_PREFIX,
  iconName: ''
})

const iconPrefixItems = computed(() => CONTACT_TYPE_ICON_PREFIXES.map(option => ({
  label: t(`contactTypes.form.iconPrefixes.${option.key}`),
  value: option.value
})))

const iconNamePlaceholder = computed(() => {
  const prefix = CONTACT_TYPE_ICON_PREFIXES.find(
    option => option.value === state.iconPrefix
  )
  return t(`contactTypes.form.iconPlaceholders.${prefix?.key ?? 'lucide'}`)
})

const composedIconName = computed(() => {
  const iconName = state.iconName.trim()
  return iconName ? `${state.iconPrefix}${iconName}` : ''
})

const iconPreviewName = ref('')
const iconPreviewLoading = ref(false)

let iconPreviewTimer: ReturnType<typeof setTimeout> | undefined
let iconPreviewRequestId = 0

function clearIconPreviewTimer(): void {
  if (iconPreviewTimer === undefined) {
    return
  }
  clearTimeout(iconPreviewTimer)
  iconPreviewTimer = undefined
}

function resolveIconifyName(
  value: string
): { prefix: string, name: string } | null {
  const selectorPrefix = (
    iconConfig.cssSelectorPrefix ?? DEFAULT_ICON_SELECTOR_PREFIX
  )
  const bare = value.startsWith(selectorPrefix)
    ? value.slice(selectorPrefix.length)
    : value
  const resolved = iconConfig.aliases?.[bare] ?? bare
  let normalized = resolved

  if (!resolved.includes(':')) {
    let index = resolved.lastIndexOf('-')
    while (index > 0) {
      const collection = resolved.slice(0, index)
      if (iconCollections.has(collection)) {
        normalized = `${collection}:${resolved.slice(index + 1)}`
        break
      }
      index = resolved.lastIndexOf('-', index - 1)
    }
  }

  const separator = normalized.indexOf(':')
  if (separator <= 0 || separator === normalized.length - 1) {
    return null
  }

  return {
    prefix: normalized.slice(0, separator),
    name: normalized.slice(separator + 1)
  }
}

async function resolveIconPreview(
  iconName: string,
  requestId: number
): Promise<void> {
  const resolved = resolveIconifyName(iconName)
  if (!resolved) {
    if (requestId === iconPreviewRequestId) {
      iconPreviewName.value = ''
      iconPreviewLoading.value = false
    }
    return
  }

  try {
    const response = await $fetch<{ icons?: Record<string, unknown> }>(
      `${iconifyApiEndpoint}/${encodeURIComponent(resolved.prefix)}.json`,
      {
        query: { icons: resolved.name },
        timeout: ICON_PREVIEW_FETCH_TIMEOUT_MS
      }
    )

    if (requestId !== iconPreviewRequestId) {
      return
    }

    iconPreviewName.value = response.icons
      && Object.prototype.hasOwnProperty.call(response.icons, resolved.name)
      ? iconName
      : ''
  } catch {
    if (requestId === iconPreviewRequestId) {
      iconPreviewName.value = ''
    }
  } finally {
    if (requestId === iconPreviewRequestId) {
      iconPreviewLoading.value = false
    }
  }
}

watch(composedIconName, (iconName) => {
  clearIconPreviewTimer()
  iconPreviewRequestId += 1
  const requestId = iconPreviewRequestId

  iconPreviewName.value = ''
  if (!iconName) {
    iconPreviewLoading.value = false
    return
  }

  iconPreviewLoading.value = true
  iconPreviewTimer = setTimeout(() => {
    iconPreviewTimer = undefined
    void resolveIconPreview(iconName, requestId)
  }, ICON_PREVIEW_DEBOUNCE_MS)
})

onScopeDispose(() => {
  clearIconPreviewTimer()
  iconPreviewRequestId += 1
})

const schema = computed(() => z.object({
  code: z.string()
    .trim()
    .min(1, t('contactTypes.form.validation.codeRequired'))
    .max(
      CONTACT_TYPE_CODE_MAX_LENGTH,
      t('contactTypes.form.validation.codeMax', {
        max: CONTACT_TYPE_CODE_MAX_LENGTH
      })
    )
    .regex(
      CONTACT_TYPE_CODE_PATTERN,
      t('contactTypes.form.validation.codeInvalid')
    )
    .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('contactTypes.form.validation.nameRequired'))
    .max(
      CONTACT_TYPE_NAME_MAX_LENGTH,
      t('contactTypes.form.validation.nameMax', {
        max: CONTACT_TYPE_NAME_MAX_LENGTH
      })
    ),
  iconName: z.string()
    .trim()
    .refine(
      value => state.iconPrefix.length + value.length
        <= CONTACT_TYPE_ICON_NAME_MAX_LENGTH,
      t('contactTypes.form.validation.iconMax', {
        max: CONTACT_TYPE_ICON_NAME_MAX_LENGTH
      })
    )
}))

type Schema = z.output<typeof schema.value>

const title = computed(() => isEdit.value
  ? t('contactTypes.form.editTitle')
  : t('contactTypes.form.title'))

const description = computed(() => isEdit.value
  ? t('contactTypes.form.editDescription')
  : t('contactTypes.form.description'))

const submitLabel = computed(() => isEdit.value
  ? t('contactTypes.form.save')
  : t('contactTypes.form.submit'))

const showingRestorePrompt = computed(() => restoreTarget.value !== null)

const modalTitle = computed(() => showingRestorePrompt.value
  ? t('contactTypes.form.restorePrompt.title')
  : title.value)

const modalDescription = computed(() => showingRestorePrompt.value
  ? undefined
  : description.value)

const canSubmit = computed(() => !submitting.value
  && !restoring.value
  && !loadingDetail.value
  && !detailError.value)

function parseIconName(iconName: string | null | undefined): {
  prefix: ContactTypeIconPrefix
  name: string
} {
  const trimmed = (iconName ?? '').trim()
  const matched = CONTACT_TYPE_ICON_PREFIXES.find(
    option => trimmed.startsWith(option.value)
  )
  if (matched) {
    return {
      prefix: matched.value,
      name: trimmed.slice(matched.value.length)
    }
  }
  if (trimmed.startsWith('lucide:')) {
    return {
      prefix: 'i-lucide-',
      name: trimmed.slice('lucide:'.length)
    }
  }
  if (trimmed.startsWith('i-lucide:')) {
    return {
      prefix: 'i-lucide-',
      name: trimmed.slice('i-lucide:'.length)
    }
  }
  if (trimmed.startsWith('thesvg:')) {
    return {
      prefix: 'i-thesvg:',
      name: trimmed.slice('thesvg:'.length)
    }
  }
  if (trimmed.startsWith('i-thesvg-')) {
    return {
      prefix: 'i-thesvg:',
      name: trimmed.slice('i-thesvg-'.length)
    }
  }
  if (trimmed.startsWith('thesvg-')) {
    return {
      prefix: 'i-thesvg:',
      name: trimmed.slice('thesvg-'.length)
    }
  }
  return {
    prefix: DEFAULT_CONTACT_TYPE_ICON_PREFIX,
    name: trimmed
  }
}

function resetForm(): void {
  state.code = ''
  state.name = ''
  state.iconPrefix = DEFAULT_CONTACT_TYPE_ICON_PREFIX
  state.iconName = ''
  serverCodeError.value = undefined
  restoreTarget.value = null
}

function fillForm(value: ContactTypeDetailResponse): void {
  state.code = value.code
  state.name = value.name
  const icon = parseIconName(value.icon_name)
  state.iconPrefix = icon.prefix
  state.iconName = icon.name
}

async function loadDetail(contactTypeCode: string): Promise<void> {
  loadingDetail.value = true
  detailError.value = false
  detail.value = null

  try {
    const result = await getContactType({
      path: { contact_type_code: contactTypeCode }
    })
    detail.value = result
    fillForm(result)
  } catch {
    detailError.value = true
  } finally {
    loadingDetail.value = false
  }
}

function retryLoad(): void {
  if (props.contactTypeCode === null) {
    return
  }
  void loadDetail(props.contactTypeCode)
}

watch([open, () => props.contactTypeCode], ([isOpen, contactTypeCode]) => {
  if (!isOpen) {
    clearIconPreviewTimer()
    iconPreviewRequestId += 1
    iconPreviewLoading.value = false
    return
  }

  detail.value = null
  detailError.value = false
  resetForm()

  if (contactTypeCode !== null) {
    void loadDetail(contactTypeCode)
  }
})

watch(() => state.code, (value) => {
  const normalized = value.toUpperCase()
  if (normalized !== value) {
    state.code = normalized
  }
  serverCodeError.value = undefined
})

function errorStatus(error: unknown): number | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const { statusCode, status } = error as {
    statusCode?: number
    status?: number
  }
  return statusCode ?? status
}

function errorField(error: unknown, key: string): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const payload = error as Record<string, unknown>
  const value = payload[key]
  if (typeof value === 'string') {
    return value
  }
  const data = payload.data
  if (typeof data !== 'object' || data === null) {
    return undefined
  }
  const nested = (data as Record<string, unknown>)[key]
  return typeof nested === 'string' ? nested : undefined
}

function cancelRestore(): void {
  if (restoring.value) {
    return
  }
  restoreTarget.value = null
  serverCodeError.value = t('contactTypes.form.duplicateCode')
}

async function confirmRestore(): Promise<void> {
  const target = restoreTarget.value
  if (!target || restoring.value) {
    return
  }
  restoring.value = true

  try {
    const restored = await restoreContactType({
      path: { contact_type_code: target.code }
    })

    toast.add({
      title: t('contactTypes.form.restorePrompt.successTitle'),
      description: t('contactTypes.form.restorePrompt.success', {
        name: restored.name
      }),
      color: 'success'
    })

    restoreTarget.value = null
    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    toast.add({
      title: t('contactTypes.form.restorePrompt.error'),
      description: status === NOT_FOUND_STATUS
        ? t('contactTypes.form.restorePrompt.notFound')
        : undefined,
      color: 'error'
    })
  } finally {
    restoring.value = false
  }
}

async function onSubmit(event: FormSubmitEvent<Schema>) {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  const iconName = event.data.iconName === ''
    ? null
    : `${state.iconPrefix}${event.data.iconName}`

  try {
    if (isEdit.value && props.contactTypeCode !== null) {
      const updated = await updateContactType({
        path: { contact_type_code: props.contactTypeCode },
        body: {
          name: event.data.name,
          icon_name: iconName
        }
      })

      toast.add({
        title: t('contactTypes.form.updateSuccessTitle'),
        description: t('contactTypes.form.updateSuccess', {
          name: updated.name
        }),
        color: 'success'
      })
    } else {
      const created = await createContactType({
        body: {
          code: event.data.code,
          name: event.data.name,
          icon_name: iconName
        }
      })

      toast.add({
        title: t('contactTypes.form.successTitle'),
        description: t('contactTypes.form.success', {
          name: created.name
        }),
        color: 'success'
      })
    }

    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorField(error, 'detail')

    if (
      !isEdit.value
      && status === CONFLICT_STATUS
      && detail === CONTACT_TYPE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL
    ) {
      restoreTarget.value = {
        code: event.data.code,
        contactTypeName: errorField(error, 'contact_type_name') ?? ''
      }
      return
    }

    if (!isEdit.value && status === CONFLICT_STATUS) {
      serverCodeError.value = t('contactTypes.form.duplicateCode')
      return
    }

    toast.add({
      title: isEdit.value
        ? t('contactTypes.form.updateError')
        : t('contactTypes.form.error'),
      description: status === NOT_FOUND_STATUS
        ? t('contactTypes.form.notFound')
        : undefined,
      color: 'error'
    })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="modalTitle"
    :description="modalDescription"
    :dismissible="!submitting && !restoring"
    :close="!submitting && !restoring"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <div
        v-if="restoreTarget"
        class="space-y-3"
      >
        <i18n-t
          keypath="contactTypes.form.restorePrompt.description"
          tag="p"
          class="text-sm text-default"
        >
          <template #code>
            <span class="font-semibold">{{ restoreTarget.code }}</span>
          </template>
          <template #name>
            <span class="font-semibold">{{ restoreTarget.contactTypeName }}</span>
          </template>
        </i18n-t>
        <p class="text-sm text-muted">
          {{ t('contactTypes.form.restorePrompt.asIs') }}
        </p>
      </div>

      <div
        v-else-if="isEdit && loadingDetail"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-16" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-3 rounded-lg border border-default p-3 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-3 w-16" />
            <USkeleton class="h-4 w-40" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-3 w-24" />
            <USkeleton class="h-4 w-40" />
          </div>
        </div>
      </div>

      <UAlert
        v-else-if="isEdit && detailError"
        color="error"
        variant="subtle"
        :title="t('contactTypes.form.detailError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('contactTypes.retry')"
            @click="retryLoad"
          />
        </template>
      </UAlert>

      <div
        v-else
        class="space-y-4"
      >
        <UForm
          ref="formRef"
          :schema="schema"
          :state="state"
          :disabled="submitting"
          class="space-y-4"
          @submit="onSubmit"
        >
          <UFormField
            :label="t('contactTypes.columns.code')"
            name="code"
            required
            :error="serverCodeError"
          >
            <UInput
              v-model="state.code"
              :placeholder="t('contactTypes.form.codePlaceholder')"
              class="w-full"
              :disabled="isEdit"
            />
          </UFormField>

          <UFormField
            :label="t('contactTypes.columns.name')"
            name="name"
            required
          >
            <UInput
              v-model="state.name"
              :placeholder="t('contactTypes.form.namePlaceholder')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('contactTypes.columns.icon')"
            name="iconName"
          >
            <UFieldGroup class="flex w-full">
              <USelect
                v-model="state.iconPrefix"
                :items="iconPrefixItems"
                :aria-label="t('contactTypes.form.iconPrefixLabel')"
                class="w-40 shrink-0"
              />
              <UInput
                v-model="state.iconName"
                :placeholder="iconNamePlaceholder"
                class="w-full min-w-0 flex-1"
                :aria-label="t('contactTypes.form.iconPreview')"
              >
                <template
                  v-if="iconPreviewLoading"
                  #trailing
                >
                  <UIcon
                    name="i-lucide-loader-circle"
                    class="size-4 animate-spin text-muted"
                  />
                </template>
                <template
                  v-else-if="iconPreviewName"
                  #trailing
                >
                  <UIcon
                    :name="iconPreviewName"
                    class="size-4 text-muted"
                  />
                </template>
              </UInput>
            </UFieldGroup>
          </UFormField>
        </UForm>

        <AuditTrail
          v-if="isEdit && detail"
          :created-at="detail.created_at"
          :created-by="detail.created_by"
          :created-by-name="detail.created_by_name"
          :updated-at="detail.updated_at"
          :updated-by="detail.updated_by"
          :updated-by-name="detail.updated_by_name"
        />
      </div>
    </template>

    <template #footer>
      <div
        v-if="restoreTarget"
        class="flex w-full justify-end gap-2"
      >
        <UButton
          :label="t('contactTypes.form.restorePrompt.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="restoring"
          @click="cancelRestore"
        />
        <UButton
          :label="t('contactTypes.form.restorePrompt.confirm')"
          color="primary"
          variant="solid"
          :loading="restoring"
          :disabled="restoring"
          @click="confirmRestore"
        />
      </div>

      <div
        v-else
        class="flex w-full justify-end gap-2"
      >
        <UButton
          :label="t('contactTypes.form.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="submitLabel"
          color="primary"
          variant="solid"
          type="button"
          :loading="submitting"
          :disabled="!canSubmit"
          @click="formRef?.submit()"
        />
      </div>
    </template>
  </UModal>
</template>
