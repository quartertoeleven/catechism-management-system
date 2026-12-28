export default defineAppConfig({
  ui: {
    colors: {
      primary: 'green',
      neutral: 'slate'
    },
    button: {
      slots: {
        base: (defaults: string) => [defaults, 'cursor-pointer']
      }
    }
  }
})
