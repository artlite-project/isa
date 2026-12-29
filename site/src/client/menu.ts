// The list of pages behind the "Menu" button of narrow screens.
const button = document.querySelector<HTMLButtonElement>('.menu')!
const sidebar = document.querySelector<HTMLElement>('#sidebar')!
const current = sidebar.querySelector<HTMLElement>('[aria-current="page"]')
const rest = document.querySelector<HTMLElement>('.page')!

function set(open: boolean): void {
  sidebar.classList.toggle('open', open)
  button.setAttribute('aria-expanded', String(open))
  // The list covers the text: the keyboard and the scroll stay in the list.
  rest.inert = open
  document.body.style.overflow = open ? 'hidden' : ''
  if (open) {
    current?.scrollIntoView({ block: 'center' })
    ;(current ?? sidebar.querySelector<HTMLElement>('a'))?.focus({ preventScroll: true })
  }
}

button.addEventListener('click', () => set(!sidebar.classList.contains('open')))
sidebar.addEventListener('click', (event) => {
  if ((event.target as Element).closest('a')) set(false)
})
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && sidebar.classList.contains('open')) {
    set(false)
    button.focus()
  }
})
matchMedia('(max-width: 820px)').addEventListener('change', () => set(false))

export {}
