import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { json, mockApi } from '@/test/api'
import { renderApp } from '@/test/render'

const PID = 'p1'
const BASE = `/api/participants/${PID}/final-eval`
const state = (modality: string | null, answered: number, next: string | null, done = false) => ({
  modality, completed_at: done ? '2026-12-04T17:07:00Z' : null, answered, total: 20,
  next: next && { kanji_id: `ID_${next}`, kanji: next },
})
const routes = (s: object, more = {}) => ({
  [`GET /api/participants/${PID}`]: () => json({ id: PID, external_code: 'P07' }),
  [`GET ${BASE}`]: () => json(s),
  ...more,
})

afterEach(() => vi.unstubAllGlobals())

describe('final evaluation (D-F6-377 (1))', () => {
  it('starts only with a modality and the verbal consent, and sends them', async () => {
    const calls = mockApi(routes(state(null, 0, null), { [`POST ${BASE}/start`]: () => json(state('REMOTE', 0, '月')) }))
    renderApp(`/final/${PID}`)
    const start = await screen.findByRole('button', { name: 'Start' })
    expect(start).toBeDisabled()
    await userEvent.click(screen.getByRole('radio', { name: /Remote/ }))
    expect(start).toBeDisabled()
    await userEvent.click(screen.getByRole('checkbox', { name: /verbal consent/ }))
    await userEvent.click(start)
    expect(calls.at(-1)).toEqual({ key: `POST ${BASE}/start`, body: { modality: 'REMOTE', verbal_consent: true } })
    expect(await screen.findByRole('img', { name: 'Kanji to answer' })).toHaveTextContent('月')
    expect(screen.getByText(/answered/).closest('[aria-live]')).toHaveTextContent('0 of 20 answered')
  })

  it('saves an answer to the final evaluation, not to the pre-test', async () => {
    const calls = mockApi(routes(state('IN_PERSON', 3, '月'), { [`POST ${BASE}/responses`]: () => json(state('IN_PERSON', 4, '車')) }))
    renderApp(`/final/${PID}`)
    await screen.findByRole('img', { name: 'Kanji to answer' })
    await userEvent.keyboard('1')
    await userEvent.click(screen.getByRole('button', { name: 'Save and next' }))
    expect(calls.at(-1)).toEqual({ key: `POST ${BASE}/responses`, body: { kanji_id: 'ID_月', self_report: 'NO' } })
    expect(await screen.findByRole('img', { name: 'Kanji to answer' })).toHaveTextContent('車')
  })

  it('says how it was taken when finished, and explains a 409', async () => {
    mockApi(routes(state('REMOTE', 20, null, true)))
    const first = renderApp(`/final/${PID}`)
    expect(await screen.findByText("That's all. Thank you.")).toBeInTheDocument()
    expect(screen.getByText('Remote')).toBeInTheDocument()
    first.unmount()

    mockApi(routes({}, { [`GET ${BASE}`]: () => json({ detail: 'pre-test not completed' }, 409) }))
    renderApp(`/final/${PID}`)
    expect(await screen.findByText("The final evaluation can't start yet")).toBeInTheDocument()
  })
})
