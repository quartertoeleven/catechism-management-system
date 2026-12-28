export default defineNuxtPlugin(() => {
  const { initThemePreset } = useThemePreset()
  initThemePreset()
})
