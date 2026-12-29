// The switch of light and dark: follows the system, or the choice, which is remembered. The head of the page sets the
// remembered choice before the first paint.
const button = document.querySelector<HTMLButtonElement>('.theme')!
const root = document.documentElement
const themes = ['auto', 'light', 'dark']

function show(theme: string): void {
  button.querySelector('.value')!.textContent = theme[0].toUpperCase() + theme.slice(1)
  button.setAttribute('aria-label', `Theme: ${theme}`)
  button.title = theme === 'auto' ? 'Theme: follows the system' : `Theme: ${theme}`
}

show(root.dataset.theme ?? 'auto')
button.addEventListener('click', () => {
  const theme = themes[(themes.indexOf(root.dataset.theme ?? 'auto') + 1) % themes.length]
  if (theme === 'auto') delete root.dataset.theme
  else root.dataset.theme = theme
  show(theme)
  try {
    if (theme === 'auto') localStorage.removeItem('theme')
    else localStorage.setItem('theme', theme)
  } catch {}
})

export {}
