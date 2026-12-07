import { screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { json, mockApi } from '@/test/api'
import { renderApp } from '@/test/render'
import { b1Words, type B1 } from './IndicesWindow'

// D-F6-344 (layout with traces on) and D-F6-345 (indices where the EEG does not decide): what the page draws when the
// snapshot carries `layout` (MONITOR_LAYOUT_TR) and `indices.session.decides` (MONITOR_INDICES_NO_EEG).
// Texts: Contenido_UI_Monitor_Indices.md §8. With `layout` null the page is the one of LiveMonitor.test.tsx.

const SID = 'b7d2e019-0000-0000-0000-000000000000'
const S5 = 'S5_STANDARDIZED_LEARNING', S6 = 'S6_GUIDED_PRACTICE_CALIBRATION', S7 = 'S7_EXPERIMENTAL_RETRIEVAL'
const T7 = 1_200_000

const decision = (n: number, effect: string | null, over: object = {}) => ({
  trial_id: `S7-${String(n).padStart(3, '0')}`, trial_sequence: n, decided_elapsed_ms: T7 + n * 5_000, learner_state: 'STABLE',
  action: 'NO_CHANGE', dimension: null, from_level: null, to_level: null, esl: 'MEDIUM', lal: 'MEDIUM', reason_code: 'STABLE',
  eeg_counted: effect == null ? null : true, eeg_ei_z: effect == null ? null : -0.3, eeg_theta_z: effect == null ? null : 0.1,
  eeg_effect: effect, eeg_dense: null, eeg_dense_applies: null, ...over })

const epoch = (i: number, state: string, start: number, z: number | null, trial: string | null = null) => ({
  i, start_ms: start, end_ms: start + 5_000, state, trial_id: trial, valid: z != null, grey: false, excluded: null,
  unit: state === S7 ? 'z' : 'ln', ei: z, theta: z, ln_ei: z == null ? null : -1.5, ln_theta: z == null ? null : -2 })

const snap = ({ stage = S7, condition = 'MULTIMODAL_ADAPTIVE', session = {}, decisions = [decision(4, 'NEUTRAL'), decision(3, 'UNAVAILABLE')],
  b1 = { state: 'OK', poor: 2, of: 24, gap_s: null } as B1 | null, over = {} }: {
  stage?: string; condition?: string; session?: object; decisions?: object[]; b1?: B1 | null; over?: object } = {}) => ({
  generated_at: '2026-12-01T22:00:00+09:00',
  session: { session_id: SID, external_code: 'DEMO01', condition, set: 'B', visit: 2, status: 'IN_PROGRESS', stage,
    stage_entered_ms: T7, elapsed_ms: T7 + 70_000 },
  sync: { clear_taps: 5, taps: 5, offset_ms: 14.4, robust_spread_ms: 17.8 },
  indices: {
    reference: { source: 'S6', fallback: false, n_epochs: 18 },
    last: { trial_id: 'S7-004', counted: true, ei_z: -1.3, ei_band: 'Low', theta_z: 0.1, theta_band: 'Normal' },
    windows: { counted: 8, with_eeg: 9 }, trace: [],
    session: { view: 'window', eyes_closed_ms: null, stages: [{ state: S6, ms: 1_100_000 }, { state: S7, ms: T7 }],
      ica: { identified: true, corr: 0.8, at_ms: 1_101_000, switch_ms: null, switch_channel: null, switched_to_nosound_at: null },
      epochs: [epoch(1, S7, T7 + 5_000, -0.4, 'S7-001'), epoch(2, S7, T7 + 10_000, null, 'S7-002'), epoch(3, S7, T7 + 15_000, 0.3, 'S7-003')],
      ...session },
  },
  decisions, events: [],
  system: { heartbeat_age_s: 1.2, eeg_gap_ms: 120, bad_channel: null, bad_channel_from_ms: null,
    alpha_ratio: { P3: 4.9 }, alpha_passed: true, not_counted_reason: null },
  signal_quality: { age_s: 1, session_60_uv: 61, session_60_status: 'OK', channels: [{ label: 'Fp1', l60_uv: 60, rms_uv: 15, over_pct: 0,
    status: 'OK', flat: false, sync_tap: false, mark_60: false }] },
  layout: { b1 },
  ...over,
})

const show = async (s: object) => {
  mockApi({ [`GET /api/research/sessions/${SID}/live`]: () => json(s) })
  renderApp(`/monitor/${SID}`)
  return screen.findByRole('region', { name: 'Live indices' })
}

afterEach(() => vi.unstubAllGlobals())

describe('V1.13 layout with traces on (D-F6-344)', () => {
  it('Sync reads inside System, its panel is gone, and the colour rule sits behind the i of «Last 5 s»', async () => {
    await show(snap())
    const system = screen.getByRole('region', { name: 'System' })
    expect(within(system).getByText('S3 sync taps').nextElementSibling).toHaveTextContent('5 of 5 clear')
    expect(within(system).getByText('Sync offset').nextElementSibling).toHaveTextContent('14.4 ms')
    expect(within(system).getByText('Sync dispersion').nextElementSibling).toHaveTextContent('17.8 ms')
    expect(within(system).getByText('Sync dispersion').nextElementSibling).toHaveTextContent('Within 50 ms')
    expect(screen.queryByRole('region', { name: 'Sync' })).not.toBeInTheDocument()
    const quality = screen.getByRole('region', { name: 'Signal quality' })
    const i = within(quality).getByRole('button', { name: 'About Last 5 s' })
    expect(document.getElementById(i.getAttribute('aria-describedby')!)).toHaveTextContent(/^Share of samples over 100 µV/)
    expect(within(quality).getAllByText(/Share of samples over 100 µV/).length).toBe(1)   // only in the help
    expect(within(quality).getByText('60 Hz, median of 8:')).toBeInTheDocument()            // the 60 Hz line stays
  })

  it('Live indices: B1 and B2 on top, the count under the axis with A4, the legend in one row, and the A texts', async () => {
    const ind = await show(snap())
    expect(within(ind).getByTestId('b1')).toHaveTextContent('EEG OK2 of 24 epochs not valid in the last minute.')
    expect(within(ind).getByRole('button', { name: 'About the EEG status line' })).toBeInTheDocument()
    expect(within(ind).getByTestId('b2')).toHaveTextContent('Decisions use 3-trial windows. Read the decision points, not single epochs.')
    expect(within(ind).getByText(/For viewing only/)).toHaveAttribute('role', 'tooltip')   // now only the help of the title
    expect(within(ind).getByRole('button', { name: 'About Live indices' })).toBeInTheDocument()
    expect(within(ind).getByText(/^Last epoch 00:20:20$/)).toBeInTheDocument()
    expect(within(ind).getByTestId('a4')).toHaveTextContent('EEG usable in 8 of 9 decision windows, used in 1')
    expect(within(ind).getByRole('button', { name: 'About EEG usable in decision windows' })).toBeInTheDocument()
    expect(within(ind).getByTestId('legend')).toHaveTextContent('EpochsDecision pointNot validNot used')
    const ei = within(ind).getByRole('img', { name: 'Engagement Index, stage S7, z against S6' })
    expect(ei.querySelector('[data-axis]')).toHaveTextContent("vs this person's S6")
    expect(within(ei).getByText('Normal range for this person')).toHaveAttribute('x', '3')   // left top edge (Diseño web, D-F6-361)
    expect(ei.querySelector('[data-zone-label] title')).toHaveTextContent("Within one S6 spread of this person's practice. Here the EEG has no effect.")
    expect(within(ei).getByText('Lead line (−1.5)')).toBeInTheDocument()
  })

  it('with the S4 fallback the axis and the zone say S4, eyes open; outside S7 the axis says Index (log scale)', async () => {
    const s = snap()
    s.indices.reference = { source: 'S4', fallback: true, n_epochs: 20 }
    const ind = await show(s)
    const ei = within(ind).getByRole('img', { name: 'Engagement Index, stage S7, z against S6' })
    expect(ei.querySelector('[data-axis]')).toHaveTextContent("vs this person's S4, eyes open")
    expect(ei.querySelector('[data-zone-label] title')).toHaveTextContent(/S4 at rest, eyes open/)
    document.body.innerHTML = ''
    const out = await show(snap({ stage: S5, b1: { state: 'OK_BEFORE_S6', poor: 20, of: 24, gap_s: null } }))
    expect(within(out).getByRole('img', { name: 'Engagement Index, last 20 seconds, log values' }).querySelector('[data-axis]'))
      .toHaveTextContent('Index (log scale)')
    expect(within(out).getByTestId('b2')).toHaveTextContent('Index values only, no reference yet. No decisions.')
    expect(within(out).getByTestId('b1')).toHaveTextContent('EEG OK20 of 24 epochs not valid in the last minute. Red is common before S6.')
    expect(within(out).getByTestId('a4')).toBeEmptyDOMElement()                              // the row stays, empty
    expect(within(out).getByTestId('legend')).toHaveTextContent('EpochsNot validNot used')
  })

  it('B1: every row of §8.7, a triangle for the two that ask to look', () => {
    const b = (state: B1['state'], poor: number | null = null, gap_s: number | null = null): B1 => ({ state, poor, of: poor == null ? null : 24, gap_s })
    expect(b1Words(b('ARRIVING'))).toEqual({ warn: false, word: 'EEG arriving', detail: 'Epochs start at the end of S3.' })
    expect(b1Words(b('OK', 8))).toEqual({ warn: false, word: 'EEG OK', detail: '8 of 24 epochs not valid in the last minute.' })
    expect(b1Words(b('CHECK', 12))).toEqual({ warn: true, word: 'Check the signal',
      detail: '12 of 24 epochs not valid in the last minute. See Signal quality and the traces.' })
    // D-F6-361: the real number with fewer than 24 epochs, a silent live.py, and live.py ended from S9
    expect(b1Words({ state: 'COUNTING', poor: 2, of: 7, gap_s: null })).toEqual({ warn: false, word: 'EEG OK', detail: '2 of 7 epochs not valid since S6 started.' })
    expect(b1Words({ state: 'OK_BEFORE_S6', poor: 3, of: 7, gap_s: null }).detail).toBe('3 of 7 epochs not valid so far. Red is common before S6.')
    expect(b1Words({ state: 'OK_BEFORE_S6', poor: 20, of: 24, gap_s: null }).detail).toBe('20 of 24 epochs not valid in the last minute. Red is common before S6.')
    expect(b1Words({ state: 'NO_LIVE', poor: null, of: null, gap_s: 9 })).toEqual({ warn: true, word: 'No live update for 9 s',
      detail: 'The live EEG process has not reported for 9 s, so the indices are paused. Check the autorun window without clicking inside it.' })
    expect(b1Words(b('ENDED'))).toEqual({ warn: false, word: 'Live EEG ended', detail: 'The live EEG process stops at S9. This is expected.' })
    expect(b1Words(b('NO_EEG', null, 7))).toEqual({ warn: true, word: 'No EEG for 7 s',
      detail: 'No samples from AURA. Check the AURA software and LSL Stream Out.' })
  })

  it('A3: the eight phrases, each from its case; «many task sounds» only when the dense rule was in force', async () => {
    await show(snap({ decisions: [
      decision(9, 'CONFIRMED'), decision(8, 'VETO'), decision(7, 'LED'), decision(6, 'ONLY_ALERT'), decision(5, 'NEUTRAL'),
      decision(4, 'UNAVAILABLE', { eeg_counted: false }),
    ] }))
    const words = () => Array.from(screen.getByRole('region', { name: 'Adaptation decisions' }).querySelectorAll('[data-eeg-effect]')).map((e) => e.textContent)
    expect(words()).toEqual(['EEG agrees with behaviour', 'EEG disagrees: no change', 'EEG led: help lowered',
      'EEG alert only: no change', 'Engagement Index within normal range', 'No usable EEG'])
    expect(screen.queryByText(/EEG_[A-Z]/)).not.toBeInTheDocument()                          // the enum only in the help
    expect(screen.getByText('EEG led: help lowered')).toHaveAttribute('title', expect.stringContaining('(EEG_LED)'))
    document.body.innerHTML = ''
    await show(snap({ decisions: [
      decision(4, 'UNAVAILABLE', { eeg_dense: true, eeg_dense_applies: true }),
      decision(3, 'UNAVAILABLE', { eeg_dense: true, eeg_dense_applies: false }),
      decision(2, 'NEUTRAL', { learner_state: 'OVERLOADED' }),                                // NEUTRAL names the index it read (D-F6-366 (1))
    ] }))
    expect(words()).toEqual(['EEG not used: many task sounds', 'No usable EEG', 'Theta (Fz) within normal range'])
  })

  it('the readout of a window without EEG says No usable EEG', async () => {
    const s = snap()
    s.indices.last = { trial_id: 'S7-004', counted: false, ei_z: -0.2, ei_band: 'Not counted', theta_z: 0.1, theta_band: 'Not counted' }
    const ind = await show(s)
    expect(within(ind).getAllByText('No usable EEG').length).toBe(2)
    expect(within(ind).queryByText('Not counted')).not.toBeInTheDocument()
  })
})

describe('V1.13 layout with traces on: a usable window the rules did not use (//review, §8.3)', () => {
  it('reads grey with no band word, and its decision point is a ring', async () => {
    const ind = await show(snap({ decisions: [decision(4, 'UNAVAILABLE', { eeg_dense: true, eeg_dense_applies: true })] }))
    expect(within(ind).getAllByText('EEG not used').length).toBe(2)
    expect(within(ind).queryByText(/● |▼ |▲ /)).not.toBeInTheDocument()
    expect(ind.querySelector('[data-point]')).toHaveAttribute('data-point', 'ring')
    expect(screen.getByRole('heading', { name: 'Live indices' })).toBeInTheDocument()   // the i is not part of the title
  })
})

describe('V1.13 live indices without EEG decisions (D-F6-345)', () => {
  const windows = [{ trial_id: 'S7-003', trial_sequence: 3, counted: true, ei_z: -0.612, theta_z: 0.248 }]
  const reading = (condition: string, over: object = {}) => snap({ condition, decisions: condition === 'STATIC' ? [] : [decision(3, null)],
    session: { decides: false, windows, ...over } })

  it('S7 in Behavior adaptive: no zone, lead line, points, band word or count; a line at z 0 and the window z', async () => {
    const ind = await show(reading('BEHAVIOR_ADAPTIVE'))
    const ei = within(ind).getByRole('img', { name: 'Engagement Index, stage S7, z against S6' })
    for (const gone of ['[data-zone]', '[data-zone-label]', '[data-point]']) expect(ind.querySelector(gone)).toBeNull()
    expect(within(ind).queryByText('Lead line (−1.5)')).not.toBeInTheDocument()
    expect(within(ind).queryByText(/Low|Normal|High/)).not.toBeInTheDocument()
    expect(within(ind).getByTestId('a4')).toBeEmptyDOMElement()
    expect(ei.querySelectorAll('[data-zero]').length).toBe(1)
    expect(ei.querySelector('[data-axis]')).toHaveTextContent("vs this person's S6")
    expect(Array.from(ind.querySelectorAll('[data-reading]')).map((e) => e.textContent)).toEqual(['After trial 3: z −0.6', 'After trial 3: z +0.2'])
    expect(within(ind).getByText('Trial 3')).toBeInTheDocument()                             // the trial axis stays
    expect(within(ind).getByTestId('legend')).toHaveTextContent('EpochsNot validNot used')
    expect(within(ind).getByTestId('b1')).toHaveTextContent('EEG OK')                        // B1 is about the signal
    // a POOR epoch keeps the red of always (D-F6-347 (5))
    expect(ei.querySelector('[data-epoch="invalid"]')).toHaveClass('stroke-(--color-quality-error)')
    // Behavior adaptive shows its decisions, with no EEG effect
    const dec = screen.getByRole('region', { name: 'Adaptation decisions' })
    expect(within(dec).getByText('After 3')).toBeInTheDocument()
    expect(dec.querySelector('[data-eeg-effect]')).toBeNull()
  })

  it('the fixed line replaces B2 from S1 to S9, with its i and its accessible name', async () => {
    for (const stage of ['S2_VR_TUTORIAL', S5, S7, 'S9_SESSION_SUMMARY']) {
      const ind = await show({ ...reading('STATIC'), session: { ...reading('STATIC').session, stage } })
      expect(within(ind).getByTestId('b2')).toHaveTextContent('The EEG does not decide in this condition. It is only recorded.')
      expect(within(ind).getByRole('note', { name: 'EEG not used for decisions in this condition, recorded only' })).toBeInTheDocument()
      const i = within(ind).getByRole('button', { name: 'About the EEG in this condition' })
      expect(document.getElementById(i.getAttribute('aria-describedby')!)).toHaveTextContent(/^In this condition the session adapts to behaviour only/)
      document.body.innerHTML = ''
    }
  })

  it('a window without enough EEG reads «not enough clean EEG», in grey and with no figure', async () => {
    const ind = await show(reading('BEHAVIOR_ADAPTIVE', { windows: [{ ...windows[0], counted: false }] }))
    const r = ind.querySelectorAll('[data-reading]')
    expect(r[0]).toHaveTextContent('After trial 3: not enough clean EEG')
    expect(r[0]).toHaveClass('text-(--color-text-muted)')
    expect(r[0]!.textContent).not.toMatch(/\d\.\d/)
  })

  it('Static: «No adaptations in this condition» with its second line, and no decisions', async () => {
    await show(reading('STATIC'))
    const dec = screen.getByRole('region', { name: 'Adaptation decisions: none, Static condition' })
    expect(within(dec).getByText('No adaptations in this condition')).toBeInTheDocument()
    expect(within(dec).getByText('Static sessions never adapt. The levels stay as set for S7, and there are no decisions to show.')).toBeInTheDocument()
    expect(within(dec).queryByText('No decision yet.')).not.toBeInTheDocument()
  })

  it('in the multimodal condition the switch changes nothing: the zone, the points and the count stay', async () => {
    const ind = await show(snap({ session: { decides: true } }))
    expect(ind.querySelector('[data-zone]')).not.toBeNull()
    expect(ind.querySelectorAll('[data-point]').length).toBeGreaterThan(0)
    expect(within(ind).getByTestId('a4')).toHaveTextContent('EEG usable in 8 of 9 decision windows')
    expect(within(ind).getByTestId('b2')).toHaveTextContent('Decisions use 3-trial windows.')
  })
})
