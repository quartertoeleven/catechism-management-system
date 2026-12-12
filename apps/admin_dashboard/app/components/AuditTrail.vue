<script setup lang="ts">
const props = defineProps<{
  createdAt: string
  createdBy?: string | null
  createdByName?: string | null
  updatedAt: string
  updatedBy?: string | null
  updatedByName?: string | null
}>()

const { t } = useI18n()

const SYSTEM_ACTOR_CODE = 'system'

const auditDateFormatter = new Intl.DateTimeFormat('en-GB', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric'
})

const auditTimeFormatter = new Intl.DateTimeFormat('en-GB', {
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23'
})

function actorLabel(
  name: string | null | undefined,
  code: string | null | undefined
): string {
  if (!code) {
    return name ?? '—'
  }
  if (code === SYSTEM_ACTOR_CODE) {
    return t('common.system')
  }
  return name ? `${name} (${code})` : code
}

function formatAuditTimestamp(value: string): string {
  const date = new Date(value)
  const day = auditDateFormatter.format(date).replaceAll('/', '-')
  const time = auditTimeFormatter.format(date)
  return `${day} ${time}`
}

const createdLabel = computed(() => actorLabel(props.createdByName, props.createdBy))
const updatedLabel = computed(() => actorLabel(props.updatedByName, props.updatedBy))
const createdAtLabel = computed(() => formatAuditTimestamp(props.createdAt))
const updatedAtLabel = computed(() => formatAuditTimestamp(props.updatedAt))
</script>

<template>
  <div class="space-y-1 rounded-lg border border-default p-3 text-xs text-muted">
    <i18n-t
      keypath="common.audit.created"
      tag="p"
    >
      <template #user>
        <span class="font-bold">
          {{ createdLabel }}
        </span>
      </template>
      <template #timestamp>
        <span class="font-bold">
          {{ createdAtLabel }}
        </span>
      </template>
    </i18n-t>

    <i18n-t
      keypath="common.audit.updated"
      tag="p"
    >
      <template #user>
        <span class="font-bold">
          {{ updatedLabel }}
        </span>
      </template>
      <template #timestamp>
        <span class="font-bold">
          {{ updatedAtLabel }}
        </span>
      </template>
    </i18n-t>
  </div>
</template>
