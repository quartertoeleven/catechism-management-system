<script setup lang="ts">
import type { DropdownMenuItem } from '@nuxt/ui'

defineProps<{
  collapsed?: boolean
}>()

const { t } = useI18n()
const { user: sessionUser, catechist, signOut } = useAuth()

function cleaned(value: string | null | undefined): string {
  return value?.trim() ?? ''
}

function initialsOfLastWords(value: string): string {
  const words = cleaned(value).split(/\s+/).filter(Boolean)
  return words
    .slice(-2)
    .map(word => word.charAt(0))
    .join('')
    .toUpperCase()
}

const user = computed(() => {
  const profile = sessionUser.value
  const linkedCatechist = catechist.value
  const fullName = cleaned(linkedCatechist?.full_name)
  const honorific = [
    cleaned(linkedCatechist?.title_name),
    cleaned(linkedCatechist?.saint_name)
  ].filter(Boolean).join(' ')
  const fallbackName = cleaned(profile?.email) || cleaned(profile?.name) || t('auth.userFallback')
  const name = linkedCatechist
    ? honorific || fullName || fallbackName
    : fallbackName
  const description = linkedCatechist && honorific && fullName ? fullName : undefined
  const avatarName = linkedCatechist ? fullName || honorific || fallbackName : fallbackName

  return {
    name,
    description,
    avatar: {
      src: profile?.picture || undefined,
      alt: description ? `${name} ${description}` : name,
      text: initialsOfLastWords(avatarName),
      size: 'sm' as const
    }
  }
})

function onSignOut() {
  signOut()
}

const items = computed<DropdownMenuItem[][]>(() => ([[{
  type: 'label',
  label: user.value.name,
  description: user.value.description,
  avatar: user.value.avatar,
  ui: {
    itemLabel: 'text-xs font-normal text-muted',
    itemDescription: 'text-sm font-medium text-default'
  }
}], [{
  label: t('auth.signOut'),
  icon: 'i-lucide-log-out',
  onSelect: onSignOut
}]]))
</script>

<template>
  <UDropdownMenu
    :items="items"
    :content="{ align: 'center', collisionPadding: 12 }"
    :ui="{ content: collapsed ? 'w-48' : 'w-(--reka-dropdown-menu-trigger-width)' }"
  >
    <UButton
      :avatar="user.avatar"
      :trailing-icon="collapsed ? undefined : 'i-lucide-chevrons-up-down'"
      color="neutral"
      variant="ghost"
      block
      :square="collapsed"
      class="data-[state=open]:bg-elevated"
      :ui="{
        trailingIcon: 'text-dimmed'
      }"
    >
      <span v-if="!collapsed" class="flex min-w-0 flex-col text-left leading-tight">
        <span class="truncate text-xs font-normal text-muted">{{ user.name }}</span>
        <span v-if="user.description" class="truncate font-medium">
          {{ user.description }}
        </span>
      </span>
    </UButton>
  </UDropdownMenu>
</template>
