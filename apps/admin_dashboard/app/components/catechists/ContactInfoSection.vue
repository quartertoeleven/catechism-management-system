<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent, TableColumn } from '@nuxt/ui'
import type {
  CatechistContact,
  CatechistContactInfo,
  CatechistContactTypeOption
} from '~/types/catechist-profile'

const props = defineProps<{
  contactInfo: CatechistContactInfo
  contactTypes: CatechistContactTypeOption[]
}>()

const emit = defineEmits<{
  save: [value: CatechistContactInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const UBadge = resolveComponent('UBadge')
const UIcon = resolveComponent('UIcon')

const formId = 'catechist-contact-info-form'

const editing = ref(false)
const submitting = ref(false)
let nextContactKey = 0

const draft = reactive<CatechistContactInfo>({
  address1: props.contactInfo.address1,
  address2: props.contactInfo.address2,
  contacts: props.contactInfo.contacts.map(contact => ({ ...contact }))
})

const contactTypeById = computed(() => new Map(
  props.contactTypes.map(contactType => [contactType.id, contactType])
))

const contactTypeItems = computed(() => props.contactTypes.map(contactType => ({
  label: contactType.name,
  value: contactType.id
})))

const schema = computed(() => z.object({
  address1: z.string().trim(),
  address2: z.string().trim(),
  contacts: z.array(z.object({
    key: z.string(),
    id: z.string().nullable(),
    contactTypeId: z.string()
      .min(1, t('dictionary.catechists.profile.contact.validation.contactTypeRequired')),
    value: z.string()
      .trim()
      .min(1, t('dictionary.catechists.profile.contact.validation.contactValueRequired')),
    isPrimary: z.boolean()
  })).superRefine((contacts, context) => {
    contacts.forEach((contact, index) => {
      const contactType = contactTypeById.value.get(contact.contactTypeId)
      if (contactType?.code !== 'EMAIL' || !contact.value) {
        return
      }
      if (!z.email().safeParse(contact.value).success) {
        context.addIssue({
          code: 'custom',
          path: [index, 'value'],
          message: t('dictionary.catechists.profile.contact.validation.emailInvalid')
        })
      }
    })
  })
}))

type Schema = z.output<typeof schema.value>

const sortedContacts = computed(() => {
  return [...props.contactInfo.contacts].sort(
    (left, right) => Number(right.isPrimary) - Number(left.isPrimary)
  )
})

const contactEditColumns = computed<TableColumn<CatechistContact>[]>(() => [
  {
    id: 'type',
    header: t('dictionary.catechists.profile.contact.columns.type'),
    meta: {
      class: {
        th: 'w-48',
        td: 'w-48'
      }
    }
  },
  {
    id: 'value',
    header: t('dictionary.catechists.profile.contact.columns.value')
  },
  {
    id: 'isPrimary',
    header: t('dictionary.catechists.profile.contact.columns.primary'),
    meta: {
      class: {
        th: 'w-24',
        td: 'w-24'
      }
    }
  },
  {
    id: 'actions',
    header: '',
    meta: {
      class: {
        th: 'w-14',
        td: 'w-14'
      }
    }
  }
])

const contactColumns = computed<TableColumn<CatechistContact>[]>(() => [
  {
    id: 'type',
    header: t('dictionary.catechists.profile.contact.columns.type'),
    cell: ({ row }) => h('div', { class: 'flex items-center gap-2' }, [
      h(UIcon, {
        name: contactTypeIcon(row.original.contactTypeId),
        class: 'size-4 shrink-0 text-muted'
      }),
      h(
        'span',
        { class: 'text-sm text-highlighted' },
        contactTypeName(row.original.contactTypeId)
      )
    ])
  },
  {
    accessorKey: 'value',
    header: t('dictionary.catechists.profile.contact.columns.value'),
    cell: ({ row }) => h(
      'span',
      { class: 'text-sm font-medium break-all text-highlighted' },
      row.original.value
    )
  },
  {
    accessorKey: 'isPrimary',
    header: t('dictionary.catechists.profile.contact.columns.primary'),
    meta: {
      class: {
        th: 'w-24',
        td: 'w-24'
      }
    },
    cell: ({ row }) => row.original.isPrimary
      ? h(
          UBadge,
          {
            color: 'primary',
            variant: 'subtle',
            size: 'sm'
          },
          () => t('dictionary.catechists.profile.contact.primary')
        )
      : h('span', { class: 'text-sm text-muted' }, '—')
  }
])

function contactTypeName(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.name
    ?? t('dictionary.catechists.profile.contact.unknownType')
}

function contactTypeIcon(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.iconName
    ?? 'i-lucide-contact'
}

function contactPlaceholder(contactTypeId: string): string {
  const code = contactTypeById.value.get(contactTypeId)?.code
  if (code === 'PHONE' || code === 'EMAIL' || code === 'OTHER') {
    return t(`dictionary.catechists.profile.contact.placeholders.${code}`)
  }
  return t('dictionary.catechists.profile.contact.placeholders.OTHER')
}

function startEditing(): void {
  draft.address1 = props.contactInfo.address1
  draft.address2 = props.contactInfo.address2
  draft.contacts = props.contactInfo.contacts.map(contact => ({ ...contact }))
  editing.value = true
}

function cancelEditing(): void {
  editing.value = false
}

function addContact(): void {
  nextContactKey += 1
  const defaultType = props.contactTypes.find(contactType => contactType.isActive)
    ?? props.contactTypes[0]
  draft.contacts.push({
    key: `new-${nextContactKey}`,
    id: null,
    contactTypeId: defaultType?.id ?? '',
    value: '',
    isPrimary: draft.contacts.length === 0
  })
}

function removeContact(key: string): void {
  const index = draft.contacts.findIndex(contact => contact.key === key)
  if (index === -1) {
    return
  }
  const [removed] = draft.contacts.splice(index, 1)
  if (removed?.isPrimary && draft.contacts.length > 0) {
    draft.contacts[0]!.isPrimary = true
  }
}

function setPrimaryContact(key: string): void {
  for (const contact of draft.contacts) {
    contact.isPrimary = contact.key === key
  }
}

function onSubmit(_event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  const contacts: CatechistContact[] = draft.contacts.map(contact => ({
    ...contact,
    value: contact.value.trim()
  }))

  if (contacts.length > 0 && !contacts.some(contact => contact.isPrimary)) {
    contacts[0]!.isPrimary = true
  }

  submitting.value = true
  emit(
    'save',
    {
      address1: draft.address1.trim(),
      address2: draft.address2.trim(),
      contacts
    },
    (success) => {
      submitting.value = false
      if (success) {
        editing.value = false
      }
    }
  )
}
</script>

<template>
  <section class="space-y-4">
    <div class="flex items-center justify-between gap-4">
      <span class="flex min-w-0 items-center gap-2">
        <UIcon
          name="i-lucide-contact"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.catechists.profile.contact.title') }}
        </span>
      </span>

      <div
        v-if="editing"
        class="flex shrink-0 items-center gap-2"
      >
        <UButton
          :label="t('dictionary.catechists.profile.cancel')"
          color="neutral"
          variant="subtle"
          size="sm"
          :disabled="submitting"
          @click="cancelEditing"
        />
        <UButton
          :label="t('dictionary.catechists.profile.save')"
          color="primary"
          variant="solid"
          size="sm"
          type="submit"
          :form="formId"
          :loading="submitting"
          :disabled="submitting"
        />
      </div>
      <UButton
        v-else
        :label="t('dictionary.catechists.profile.edit')"
        icon="i-lucide-pencil"
        color="neutral"
        variant="subtle"
        size="sm"
        class="shrink-0"
        @click="startEditing"
      />
    </div>

    <UPageCard variant="subtle">
      <UForm
        v-if="editing"
        :id="formId"
        :schema="schema"
        :state="draft"
        class="space-y-4"
        @submit="onSubmit"
      >
        <div class="grid gap-4 sm:grid-cols-2">
          <UFormField
            :label="t('dictionary.catechists.profile.contact.fields.address1')"
            name="address1"
          >
            <UInput
              v-model="draft.address1"
              :placeholder="t('dictionary.catechists.profile.contact.addressPlaceholders.address1')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.contact.fields.address2')"
            name="address2"
          >
            <UInput
              v-model="draft.address2"
              :placeholder="t('dictionary.catechists.profile.contact.addressPlaceholders.address2')"
              class="w-full"
            />
          </UFormField>
        </div>

        <div class="space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="text-sm font-medium text-highlighted">
              {{ t('dictionary.catechists.profile.contact.fields.contacts') }}
            </span>
            <UButton
              :label="t('dictionary.catechists.profile.contact.addContact')"
              icon="i-lucide-plus"
              color="neutral"
              variant="subtle"
              size="xs"
              @click="addContact"
            />
          </div>

          <UTable
            :data="draft.contacts"
            :columns="contactEditColumns"
            :empty="t('dictionary.catechists.profile.contact.noContacts')"
            class="shrink-0"
            :ui="{
              base: 'table-fixed border-separate border-spacing-0',
              thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
              tbody: '[&>tr]:last:[&>td]:border-b-0',
              th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
              td: 'border-b border-default align-top',
              separator: 'h-0'
            }"
          >
            <template #type-cell="{ row }">
              <UFormField :name="`contacts.${row.index}.contactTypeId`">
                <USelect
                  v-model="row.original.contactTypeId"
                  :items="contactTypeItems"
                  class="w-full"
                />
              </UFormField>
            </template>

            <template #value-cell="{ row }">
              <UFormField :name="`contacts.${row.index}.value`">
                <UInput
                  v-model="row.original.value"
                  :placeholder="contactPlaceholder(row.original.contactTypeId)"
                  class="w-full"
                />
              </UFormField>
            </template>

            <template #isPrimary-cell="{ row }">
              <div class="flex h-8 items-center">
                <UCheckbox
                  :model-value="row.original.isPrimary"
                  :aria-label="t('dictionary.catechists.profile.contact.primary')"
                  @update:model-value="setPrimaryContact(row.original.key)"
                />
              </div>
            </template>

            <template #actions-cell="{ row }">
              <div class="flex h-8 items-center">
                <UButton
                  icon="i-lucide-trash"
                  color="error"
                  variant="ghost"
                  :aria-label="t('dictionary.catechists.profile.contact.removeContact')"
                  @click="removeContact(row.original.key)"
                />
              </div>
            </template>
          </UTable>
        </div>
      </UForm>

      <dl
        v-else
        class="space-y-4"
      >
        <div class="grid gap-4 sm:grid-cols-2">
          <div>
            <dt class="text-xs font-medium text-muted">
              {{ t('dictionary.catechists.profile.contact.fields.address1') }}
            </dt>
            <dd
              class="mt-1 text-sm break-words"
              :class="contactInfo.address1.trim()
                ? 'text-highlighted'
                : 'text-muted'"
            >
              {{
                contactInfo.address1.trim()
                  || t('dictionary.catechists.profile.notUpdated')
              }}
            </dd>
          </div>

          <div>
            <dt class="text-xs font-medium text-muted">
              {{ t('dictionary.catechists.profile.contact.fields.address2') }}
            </dt>
            <dd
              class="mt-1 text-sm break-words"
              :class="contactInfo.address2.trim()
                ? 'text-highlighted'
                : 'text-muted'"
            >
              {{
                contactInfo.address2.trim()
                  || t('dictionary.catechists.profile.notUpdated')
              }}
            </dd>
          </div>
        </div>

        <div>
          <dt class="text-xs font-medium text-muted">
            {{ t('dictionary.catechists.profile.contact.fields.contacts') }}
          </dt>
          <dd class="mt-2">
            <UTable
              :data="sortedContacts"
              :columns="contactColumns"
              :empty="t('dictionary.catechists.profile.contact.noContacts')"
              class="shrink-0"
              :ui="{
                base: 'table-fixed border-separate border-spacing-0',
                thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
                tbody: '[&>tr]:last:[&>td]:border-b-0',
                th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
                td: 'border-b border-default',
                separator: 'h-0'
              }"
            />
          </dd>
        </div>
      </dl>
    </UPageCard>
  </section>
</template>
