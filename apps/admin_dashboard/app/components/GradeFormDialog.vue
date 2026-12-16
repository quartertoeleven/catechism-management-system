<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createGrade,
  listCatechists,
  type CatechistResponse
} from '~/generated-client'
import {
  GRADE_CODE_PATTERN,
  GRADE_NAME_MAX_LENGTH,
  gradeCodeSuffixMaxLength
} from '~/utils/grade'

const props = defineProps<{
  studyYearCode: string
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
const NO_CATECHIST_VALUE = '__none__'

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const loadingCatechists = ref(false)
const catechistsError = ref(false)
const catechists = ref<CatechistResponse[]>([])
const serverCodeError = ref<string>()

const state = reactive({
  code: '',
  name: '',
  leaderCatechistId: '',
  viceLeaderCatechistId: '',
  secretaryCatechistId: '',
  treasurerCatechistId: ''
})

const suffixMaxLength = computed(() => gradeCodeSuffixMaxLength(props.studyYearCode))

const schema = computed(() => z.object({
  code: z.string()
    .trim()
    .min(1, t('grades.form.validation.codeRequired'))
    .max(
      suffixMaxLength.value,
      t('grades.form.validation.codeMax', {
        max: suffixMaxLength.value
      })
    )
    .regex(
      GRADE_CODE_PATTERN,
      t('grades.form.validation.codeInvalid')
    )
    .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('grades.form.validation.nameRequired'))
    .max(
      GRADE_NAME_MAX_LENGTH,
      t('grades.form.validation.nameMax', {
        max: GRADE_NAME_MAX_LENGTH
      })
    ),
  leaderCatechistId: z.string()
    .min(1, t('grades.form.validation.leaderRequired')),
  viceLeaderCatechistId: z.string()
    .min(1, t('grades.form.validation.viceLeaderRequired')),
  secretaryCatechistId: z.string(),
  treasurerCatechistId: z.string()
}))

type Schema = z.output<typeof schema.value>

const catechistItems = computed(() => catechists.value.map(catechist => ({
  label: `${catechist.code} - ${catechist.full_name}`,
  value: catechist.id
})))

const optionalCatechistItems = computed(() => [
  {
    label: t('grades.form.none'),
    value: NO_CATECHIST_VALUE
  },
  ...catechistItems.value
])

const isLoading = computed(() => loadingCatechists.value)

const canSubmit = computed(() => !submitting.value
  && !loadingCatechists.value
  && !catechistsError.value)

function resetForm(): void {
  state.code = ''
  state.name = ''
  state.leaderCatechistId = ''
  state.viceLeaderCatechistId = ''
  state.secretaryCatechistId = ''
  state.treasurerCatechistId = ''
  serverCodeError.value = undefined
}

async function loadCatechists(): Promise<void> {
  loadingCatechists.value = true
  catechistsError.value = false

  try {
    const result = await listCatechists({})
    catechists.value = result.items
  } catch {
    catechists.value = []
    catechistsError.value = true
  } finally {
    loadingCatechists.value = false
  }
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  resetForm()
  void loadCatechists()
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

function errorDetail(error: unknown): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const { detail } = error as { detail?: unknown }
  return typeof detail === 'string' ? detail : undefined
}

function optionalCatechistId(value: string): string | null {
  return value === '' || value === NO_CATECHIST_VALUE ? null : value
}

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  try {
    const created = await createGrade({
      path: { study_year_code: props.studyYearCode },
      body: {
        code: event.data.code,
        name: event.data.name,
        leader_catechist_id: event.data.leaderCatechistId,
        vice_leader_catechist_id: event.data.viceLeaderCatechistId,
        secretary_catechist_id: optionalCatechistId(
          event.data.secretaryCatechistId
        ),
        treasurer_catechist_id: optionalCatechistId(
          event.data.treasurerCatechistId
        )
      }
    })

    toast.add({
      title: t('grades.form.successTitle'),
      description: t('grades.form.success', { name: created.name }),
      color: 'success'
    })

    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorDetail(error)

    if (status === CONFLICT_STATUS && detail !== 'study_year_readonly') {
      serverCodeError.value = t('grades.form.duplicateCode')
      return
    }

    let description: string | undefined
    if (status === CONFLICT_STATUS) {
      description = t('grades.form.readonly')
    } else if (status === NOT_FOUND_STATUS) {
      description = t('grades.form.notFound')
    } else if (status === UNPROCESSABLE_STATUS) {
      description = t('grades.form.codeTooLong')
    }

    toast.add({
      title: t('grades.form.error'),
      description,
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
    :title="t('grades.form.title')"
    :description="t('grades.form.description')"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <div
        v-if="isLoading"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div
            v-for="field in 4"
            :key="field"
            class="space-y-2"
          >
            <USkeleton class="h-4 w-24" />
            <USkeleton class="h-8 w-full" />
          </div>
        </div>
      </div>

      <UAlert
        v-else-if="catechistsError"
        color="error"
        variant="subtle"
        :title="t('grades.form.catechistsError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('grades.retry')"
            @click="loadCatechists"
          />
        </template>
      </UAlert>

      <UForm
        v-else
        ref="formRef"
        :schema="schema"
        :state="state"
        :disabled="submitting"
        class="space-y-4"
        @submit="onSubmit"
      >
        <UFormField
          :label="t('grades.form.code')"
          name="code"
          required
          :error="serverCodeError"
        >
          <UFieldGroup class="flex w-full">
            <span class="inline-flex shrink-0 items-center rounded-s-md bg-elevated px-2.5 py-1.5 font-mono text-base/5 text-muted ring ring-inset ring-accented">
              {{ studyYearCode }}-
            </span>
            <UInput
              v-model="state.code"
              :placeholder="t('grades.form.codePlaceholder')"
              class="w-full flex-1"
            />
          </UFieldGroup>
        </UFormField>

        <UFormField
          :label="t('grades.form.name')"
          name="name"
          required
        >
          <UInput
            v-model="state.name"
            :placeholder="t('grades.form.namePlaceholder')"
            class="w-full"
          />
        </UFormField>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <UFormField
            :label="t('grades.form.leader')"
            name="leaderCatechistId"
            required
          >
            <USelect
              v-model="state.leaderCatechistId"
              :items="catechistItems"
              :placeholder="t('grades.form.catechistPlaceholder')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('grades.form.viceLeader')"
            name="viceLeaderCatechistId"
            required
          >
            <USelect
              v-model="state.viceLeaderCatechistId"
              :items="catechistItems"
              :placeholder="t('grades.form.catechistPlaceholder')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('grades.form.secretary')"
            name="secretaryCatechistId"
          >
            <USelect
              v-model="state.secretaryCatechistId"
              :items="optionalCatechistItems"
              :placeholder="t('grades.form.catechistPlaceholder')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('grades.form.treasurer')"
            name="treasurerCatechistId"
          >
            <USelect
              v-model="state.treasurerCatechistId"
              :items="optionalCatechistItems"
              :placeholder="t('grades.form.catechistPlaceholder')"
              class="w-full"
            />
          </UFormField>
        </div>
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('grades.form.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('grades.form.submit')"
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
