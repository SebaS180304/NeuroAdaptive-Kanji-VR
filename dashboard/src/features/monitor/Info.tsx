import { useId } from 'react'

/** A1 (Contenido_UI_Monitor_Indices.md §8.1): the *i* that carries a help text. Opens on hover and on keyboard focus,
 *  never by itself. `about` is the element's name: the accessible name is "About {about}". */
export function Info({ about, help, side = 'left' }: { about: string; help: string; side?: 'left' | 'right' }) {
  const id = useId()
  return (
    <span className="group relative inline-flex align-middle">
      <button type="button" aria-label={`About ${about}`} aria-describedby={id}
        className="peer inline-flex size-3.5 shrink-0 cursor-help items-center justify-center rounded-full border border-(--color-text-muted) bg-transparent p-0 text-[9px] leading-none font-semibold text-(--color-text-muted)">
        i
      </button>
      <span id={id} role="tooltip"
        className={`type-caption invisible absolute top-5 z-20 w-72 rounded-(--radius-panel) border border-(--color-border-strong) bg-(--color-surface) px-3 py-2 font-normal whitespace-normal text-(--color-text) group-hover:visible peer-focus-visible:visible ${side === 'left' ? 'left-0' : 'right-0'}`}>
        {help}
      </span>
    </span>
  )
}
