export default defineAppConfig({
  ui: {
    colors: {
      primary: 'blue',
      neutral: 'zinc'
    },
    button: {
      slots: {
        base: (defaults: string) => [defaults, 'cursor-pointer']
      }
    }
  }
})
