<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createUnit,
  restoreUnit,
  updateUnit,
  type GradeResponse,
  type UnitResponse
} from '~/generated-client'
import {
  UNIT_CODE_PATTERN,
  UNIT_NAME_MAX_LENGTH,
  composeUnitCode,
  unitCodeSuffix,
  unitCodeSuffixMaxLength
} from '~/utils/unit'

const props = defineProps<{
  studyYearCode: string
  grade: GradeResponse
  unit: UnitResponse | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404
const UNPROCESSABLE_STATUS = 422
const UNIT_CODE_EXISTS_AS_SOFT_DELETED_DETAIL = 'unit_code_exists_as_soft_deleted'

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const restoring = ref(false)
const serverCodeError = ref<string>()
const restoreTarget = ref<{ code: string, unitName: string } | null>(null)

const isEdit = computed(() => props.unit !== null)

interface CatechistRow {
  key: number
  catechistId: string | null
  seed: {
    id: string
    code?: string | null
    full_name?: string | null
    title_name?: string | null
    saint_name?: string | null
  } | null
}

let nextRowKey = 0

const state = reactive({
  code: '',
  name: '',
  catechistRows: [] as CatechistRow[]
})

const suffixMaxLength = computed(
  () => unitCodeSuffixMaxLength(props.grade.code)
)

function requiredCatechistField(message: string) {
  return z.string()
    .nullable()
    .refine(value => value !== null && value.length > 0, { message })
    .transform(value => value ?? '')
}

const schema = computed(() => z.object({
  code: isEdit.value
    ? z.string()
    : z.string()
        .trim()
        .min(1, t('units.form.validation.codeRequired'))
        .max(
          suffixMaxLength.value,
          t('units.form.validation.codeMax', {
            max: suffixMaxLength.value
          })
        )
        .regex(
          UNIT_CODE_PATTERN,
          t('units.form.validation.codeInvalid')
        )
        .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('units.form.validation.nameRequired'))
    .max(
      UNIT_NAME_MAX_LENGTH,
      t('units.form.validation.nameMax', {
        max: UNIT_NAME_MAX_LENGTH
      })
    ),
  catechistRows: z.array(z.object({
    catechistId: requiredCatechistField(
      t('units.form.validation.catechistRequired')
    )
  }))
}))

type Schema = z.output<typeof schema.value>

const canSubmit = computed(() => !submitting.value && !restoring.value)
const showingRestorePrompt = computed(() => restoreTarget.value !== null)

const title = computed(() => isEdit.value
  ? t('units.form.editTitle')
  : t('units.form.title'))

const description = computed(() => isEdit.value
  ? t('units.form.editDescription')
  : t('units.form.description'))

const modalTitle = computed(() => showingRestorePrompt.value
  ? t('units.form.restorePrompt.title')
  : title.value)

const modalDescription = computed(() => showingRestorePrompt.value
  ? undefined
  : description.value)

const submitLabel = computed(() => isEdit.value
  ? t('units.form.save')
  : t('units.form.submit'))

function createCatechistRow(
  catechistId: string | null = null,
  seed: CatechistRow['seed'] = null
): CatechistRow {
  nextRowKey += 1
  return {
    key: nextRowKey,
    catechistId,
    seed
  }
}

function addCatechistRow(): void {
  state.catechistRows.push(createCatechistRow())
}

function removeCatechistRow(key: number): void {
  state.catechistRows = state.catechistRows.filter(row => row.key !== key)
}

function resetForm(): void {
  state.code = ''
  state.name = ''
  state.catechistRows = []
  serverCodeError.value = undefined
  restoreTarget.value = null
}

function fillForm(value: UnitResponse): void {
  state.code = unitCodeSuffix(value.code, props.grade.code)
  state.name = value.name
  state.catechistRows = value.catechist_ids.map((catechistId) => {
    const catechist = value.catechists.find(item => item.id === catechistId)
    return createCatechistRow(
      catechistId,
      catechist
        ? {
            id: catechist.id,
            code: catechist.code,
            full_name: catechist.full_name,
            title_name: catechist.title_name,
            saint_name: catechist.saint_name
          }
        : null
    )
  })
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  resetForm()
  if (props.unit !== null) {
    fillForm(props.unit)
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

function errorPayload(error: unknown): Record<string, unknown> | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  return error as Record<string, unknown>
}

function errorField(error: unknown, key: string): string | undefined {
  const payload = errorPayload(error)
  if (!payload) {
    return undefined
  }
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
  serverCodeError.value = t('units.form.duplicateCode')
}

async function confirmRestore(): Promise<void> {
  const target = restoreTarget.value
  if (!target || restoring.value) {
    return
  }
  restoring.value = true

  try {
    const restored = await restoreUnit({
      path: {
        study_year_code: props.studyYearCode,
        unit_code: target.code
      },
      body: {
        grade_code: props.grade.code
      }
    })

    toast.add({
      title: t('units.form.restorePrompt.successTitle'),
      description: t('units.form.restorePrompt.success', {
        name: restored.name
      }),
      color: 'success'
    })

    restoreTarget.value = null
    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = t('units.form.restorePrompt.notFound')
    } else if (status === CONFLICT_STATUS) {
      description = t('units.form.restorePrompt.readonly')
    }

    toast.add({
      title: t('units.form.restorePrompt.error'),
      description,
      color: 'error'
    })
  } finally {
    restoring.value = false
  }
}

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  const catechistIds = event.data.catechistRows.map(
    row => row.catechistId
  )

  try {
    if (isEdit.value && props.unit !== null) {
      const updated = await updateUnit({
        path: {
          study_year_code: props.studyYearCode,
          unit_code: props.unit.code
        },
        body: {
          grade_code: props.grade.code,
          name: event.data.name,
          catechist_ids: catechistIds
        }
      })

      toast.add({
        title: t('units.form.updateSuccessTitle'),
        description: t('units.form.updateSuccess', { name: updated.name }),
        color: 'success'
      })
    } else {
      const created = await createUnit({
        path: { study_year_code: props.studyYearCode },
        body: {
          grade_code: props.grade.code,
          code: event.data.code,
          name: event.data.name,
          catechist_ids: catechistIds
        }
      })

      toast.add({
        title: t('units.form.successTitle'),
        description: t('units.form.success', { name: created.name }),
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
      && detail === UNIT_CODE_EXISTS_AS_SOFT_DELETED_DETAIL
    ) {
      restoreTarget.value = {
        code: composeUnitCode(props.grade.code, event.data.code),
        unitName: errorField(error, 'unit_name') ?? ''
      }
      return
    }

    if (
      !isEdit.value
      && status === CONFLICT_STATUS
      && detail !== 'study_year_readonly'
    ) {
      serverCodeError.value = t('units.form.duplicateCode')
      return
    }

    let errorDescription: string | undefined
    if (status === CONFLICT_STATUS) {
      errorDescription = isEdit.value
        ? t('units.form.updateReadonly')
        : t('units.form.readonly')
    } else if (status === NOT_FOUND_STATUS) {
      errorDescription = isEdit.value
        ? t('units.form.updateNotFound')
        : t('units.form.notFound')
    } else if (!isEdit.value && status === UNPROCESSABLE_STATUS) {
      errorDescription = t('units.form.codeTooLong')
    }

    toast.add({
      title: isEdit.value
        ? t('units.form.updateError')
        : t('units.form.error'),
      description: errorDescription,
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
          keypath="units.form.restorePrompt.description"
          tag="p"
          class="text-sm text-default"
        >
          <template #code>
            <span class="font-semibold">{{ restoreTarget.code }}</span>
          </template>
          <template #name>
            <span class="font-semibold">{{ restoreTarget.unitName }}</span>
          </template>
        </i18n-t>
        <p class="text-sm text-muted">
          {{ t('units.form.restorePrompt.asIs') }}
        </p>
      </div>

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
            :label="t('units.form.code')"
            name="code"
            required
            :error="serverCodeError"
          >
            <UFieldGroup class="flex w-full">
              <span class="inline-flex shrink-0 items-center rounded-s-md bg-elevated px-2.5 py-1.5 font-mono text-base/5 text-muted ring ring-inset ring-accented">
                {{ grade.code }}-
              </span>
              <UInput
                v-model="state.code"
                :placeholder="t('units.form.codePlaceholder')"
                class="w-full flex-1"
                :disabled="isEdit"
              />
            </UFieldGroup>
          </UFormField>

          <UFormField
            :label="t('units.form.name')"
            name="name"
            required
          >
            <UInput
              v-model="state.name"
              :placeholder="t('units.form.namePlaceholder')"
              class="w-full"
            />
          </UFormField>

          <div class="space-y-2">
            <div class="flex items-center justify-between gap-2">
              <span class="text-sm font-medium text-highlighted">
                {{ t('units.form.catechists') }}
              </span>
              <UButton
                :label="t('units.form.addCatechist')"
                icon="i-lucide-plus"
                color="neutral"
                variant="subtle"
                size="xs"
                @click="addCatechistRow"
              />
            </div>

            <UFormField name="catechistRows">
              <div class="space-y-2">
                <p
                  v-if="state.catechistRows.length === 0"
                  class="text-sm text-muted"
                >
                  {{ t('units.form.noCatechists') }}
                </p>

                <UFormField
                  v-for="(row, index) in state.catechistRows"
                  :key="row.key"
                  :name="`catechistRows.${index}.catechistId`"
                >
                  <div class="flex items-start gap-2">
                    <div class="min-w-0 flex-1">
                      <CatechistPicker
                        v-model="row.catechistId"
                        :selected-catechist="row.seed"
                        :placeholder="t('units.form.catechistPlaceholder')"
                      />
                    </div>
                    <UButton
                      icon="i-lucide-trash"
                      color="error"
                      variant="ghost"
                      :aria-label="t('units.form.removeCatechist')"
                      @click="removeCatechistRow(row.key)"
                    />
                  </div>
                </UFormField>
              </div>
            </UFormField>
          </div>
        </UForm>

        <AuditTrail
          v-if="isEdit && unit"
          :created-at="unit.created_at"
          :created-by="unit.created_by"
          :created-by-name="unit.created_by_name"
          :updated-at="unit.updated_at"
          :updated-by="unit.updated_by"
          :updated-by-name="unit.updated_by_name"
        />
      </div>
    </template>

    <template #footer>
      <div
        v-if="restoreTarget"
        class="flex w-full justify-end gap-2"
      >
        <UButton
          :label="t('units.form.restorePrompt.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="restoring"
          @click="cancelRestore"
        />
        <UButton
          :label="t('units.form.restorePrompt.confirm')"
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
          :label="t('units.form.cancel')"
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
