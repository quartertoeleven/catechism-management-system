<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import type {
  StudentContactEntry,
  StudentContactTypeOption
} from '~/types/student-profile'

const props = withDefaults(defineProps<{
  contactTypes: StudentContactTypeOption[]
  namePrefix?: string
  contactsLabel?: string
  disabled?: boolean
}>(), {
  namePrefix: 'contacts',
  contactsLabel: undefined,
  disabled: false
})

const contacts = defineModel<StudentContactEntry[]>('contacts', { required: true })

const { t } = useI18n()

let nextContactKey = 0

const contactTypeById = computed(() => new Map(
  props.contactTypes.map(contactType => [contactType.id, contactType])
))

const contactTypeItems = computed(() => props.contactTypes.map(contactType => ({
  label: contactType.name,
  value: contactType.id
})))

const columns = computed<TableColumn<StudentContactEntry>[]>(() => [
  {
    id: 'type',
    header: t('dictionary.students.profile.contact.columns.type'),
    meta: {
      class: {
        th: 'w-44',
        td: 'w-44'
      }
    }
  },
  {
    id: 'value',
    header: t('dictionary.students.profile.contact.columns.value')
  },
  {
    id: 'note',
    header: t('dictionary.students.profile.contact.columns.note'),
    meta: {
      class: {
        th: 'w-56',
        td: 'w-56'
      }
    }
  },
  {
    id: 'isPrimary',
    header: t('dictionary.students.profile.contact.columns.primary'),
    meta: {
      class: {
        th: 'w-20',
        td: 'w-20'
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

function contactPlaceholder(contactTypeId: string): string {
  const code = contactTypeById.value.get(contactTypeId)?.code
  if (code === 'PHONE' || code === 'EMAIL' || code === 'OTHER') {
    return t(`dictionary.students.profile.contact.placeholders.${code}`)
  }
  return t('dictionary.students.profile.contact.placeholders.OTHER')
}

function addContact(): void {
  nextContactKey += 1
  const defaultType = props.contactTypes.find(contactType => contactType.isActive)
    ?? props.contactTypes[0]
  contacts.value = [
    ...contacts.value,
    {
      key: `new-${nextContactKey}`,
      id: null,
      contactTypeId: defaultType?.id ?? '',
      value: '',
      isPrimary: contacts.value.length === 0,
      note: ''
    }
  ]
}

function removeContact(key: string): void {
  const removed = contacts.value.find(contact => contact.key === key)
  const remaining = contacts.value.filter(contact => contact.key !== key)
  if (removed?.isPrimary && remaining.length > 0) {
    remaining[0] = { ...remaining[0]!, isPrimary: true }
  }
  contacts.value = remaining
}

function setPrimaryContact(key: string): void {
  contacts.value = contacts.value.map(contact => ({
    ...contact,
    isPrimary: contact.key === key
  }))
}
</script>

<template>
  <div class="space-y-2">
    <div class="flex items-center justify-between gap-2">
      <span class="text-sm font-medium text-highlighted">
        {{
          props.contactsLabel
            ?? t('dictionary.students.profile.contact.fields.contacts')
        }}
      </span>
      <UButton
        :label="t('dictionary.students.profile.contact.addContact')"
        icon="i-lucide-plus"
        color="neutral"
        variant="subtle"
        size="xs"
        :disabled="disabled"
        @click="addContact"
      />
    </div>

    <UTable
      :data="contacts"
      :columns="columns"
      :empty="t('dictionary.students.profile.contact.noContacts')"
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
        <UFormField :name="`${namePrefix}.${row.index}.contactTypeId`">
          <USelect
            v-model="row.original.contactTypeId"
            :items="contactTypeItems"
            :disabled="disabled"
            class="w-full"
          />
        </UFormField>
      </template>

      <template #value-cell="{ row }">
        <UFormField :name="`${namePrefix}.${row.index}.value`">
          <UInput
            v-model="row.original.value"
            :placeholder="contactPlaceholder(row.original.contactTypeId)"
            :disabled="disabled"
            class="w-full"
          />
        </UFormField>
      </template>

      <template #note-cell="{ row }">
        <UFormField :name="`${namePrefix}.${row.index}.note`">
          <UInput
            v-model="row.original.note"
            :placeholder="t('dictionary.students.profile.contact.notePlaceholder')"
            :disabled="disabled"
            class="w-full"
          />
        </UFormField>
      </template>

      <template #isPrimary-cell="{ row }">
        <div class="flex h-8 items-center">
          <UCheckbox
            :model-value="row.original.isPrimary"
            :aria-label="t('dictionary.students.profile.contact.primary')"
            :disabled="disabled"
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
            :aria-label="t('dictionary.students.profile.contact.removeContact')"
            :disabled="disabled"
            @click="removeContact(row.original.key)"
          />
        </div>
      </template>
    </UTable>
  </div>
</template>
