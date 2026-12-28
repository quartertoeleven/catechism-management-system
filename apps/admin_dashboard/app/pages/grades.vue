<script setup lang="ts">
definePageMeta({
  middleware: [
    (to) => {
      if (to.path === '/grades') {
        return navigateTo('/study-year/grades', { replace: true })
      }
    }
  ]
})
</script>

<template>
  <NuxtPage />
</template>
