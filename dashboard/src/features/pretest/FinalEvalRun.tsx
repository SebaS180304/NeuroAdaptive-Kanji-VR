import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { ApiError, getJson, postJson, type Schemas } from '@/api/client'
import { LoadingNotice, Notice, OfflineNotice } from '@/components/Notice'
import { formatDate } from '@/lib/format'
import { Header, KanjiItem } from './PretestRun'

// Final evaluation (D-F6-377 (1)): the pre-test's one-kanji screen over the participant's
// 15 studied kanji and 5 never shown, after the last visit. Focus mode, no rail. The
// participant looks at it, so nothing says which kanji were studied or how any was graded.
// TODO(design): the start and finished blocks reuse V1.10's pieces; no artboard of their own yet.

type State = Schemas['FinalEvalState']
type Modality = NonNullable<State['modality']>

const MODALITY: [Modality, string, string][] = [
  ['IN_PERSON', 'In person', 'The participant answers here, with the researcher.'],
  ['REMOTE', 'Remote', 'Answers sent through the online form, typed in here by the researcher.'],
]
const cta = 'type-body inline-flex h-10 items-center rounded-(--radius-pill) border-0 bg-(--color-cta) px-6 font-semibold text-(--color-on-cta) no-underline'

function Start({ onStart, error, pending }: { onStart: (m: Modality) => void; error: boolean; pending: boolean }) {
  const [modality, setModality] = useState<Modality | null>(null)
  const [consent, setConsent] = useState(false)
  return (
    <main className="mx-auto flex w-full max-w-[880px] flex-1 flex-col gap-8 px-8 py-12">
      <header className="flex flex-col gap-2">
        <h2 className="type-display m-0">Before starting</h2>
        <p className="type-lead m-0 text-(--color-text-secondary)">
          For the researcher. 20 kanji, one at a time, in the same format as the pre-test. It can't be redone or edited.
        </p>
      </header>
      <fieldset className="m-0 flex flex-col gap-3 border-0 p-0">
        <legend className="type-subtitle pb-3">How is it taken?</legend>
        {MODALITY.map(([value, label, hint]) => (
          <label key={value} className="flex cursor-pointer items-baseline gap-3">
            <input type="radio" name="modality" checked={modality === value} onChange={() => setModality(value)} />
            <span>
              <span className="font-semibold">{label}</span>
              <span className="text-(--color-text-secondary)"> · {hint}</span>
            </span>
          </label>
        ))}
      </fieldset>
      <label className="flex cursor-pointer items-baseline gap-3">
        <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
        <span>The participant gave verbal consent to this evaluation.</span>
      </label>
      {error && <OfflineNotice onRetry={() => modality && onStart(modality)} />}
      <div>
        <button type="button" disabled={!modality || !consent || pending} onClick={() => onStart(modality!)} className={`${cta} cursor-pointer disabled:cursor-not-allowed disabled:opacity-50`}>
          Start
        </button>
      </div>
    </main>
  )
}

function Done({ state }: { state: State }) {
  const time = new Date(state.completed_at!).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
  return (
    <>
      <section aria-label="Finished" className="flex flex-col items-center gap-4 px-8 pt-16 pb-12 text-center">
        <h1 className="type-display m-0">That's all. Thank you.</h1>
        <p className="type-lead m-0 max-w-[480px] text-(--color-text-secondary)">
          You've answered every kanji. Please let the researcher know you're done.
        </p>
      </section>
      <div className="mx-auto flex w-full max-w-[1120px] flex-col gap-6 px-8 pb-16">
        <section aria-label="For the researcher" className="grid grid-cols-16 gap-x-8 gap-y-4 border-t-2 border-(--color-text) pt-6">
          <h2 className="type-subtitle col-span-16 m-0 min-[1056px]:col-span-5">For the researcher</h2>
          <dl className="col-span-16 m-0 grid grid-cols-[136px_minmax(0,1fr)] gap-x-4 gap-y-2 min-[1056px]:col-span-11">
            <dt className="text-(--color-text-muted)">Completed</dt>
            <dd className="m-0">{formatDate(state.completed_at!)}, {time}</dd>
            <dt className="text-(--color-text-muted)">Taken</dt>
            <dd className="m-0">{MODALITY.find(([m]) => m === state.modality)![1]}</dd>
            <dt className="text-(--color-text-muted)">Answered</dt>
            <dd className="m-0">{state.answered} kanji</dd>
          </dl>
        </section>
        <div className="flex justify-end">
          <Link to="/pretest" className={cta}>Back to participants</Link>
        </div>
      </div>
    </>
  )
}

export function FinalEvalRun() {
  const participantId = useParams().participantId!
  const queryClient = useQueryClient()
  const base = `/participants/${participantId}/final-eval`
  const participant = useQuery({
    queryKey: ['participant', participantId],
    queryFn: () => getJson<Schemas['ParticipantRead']>(`/participants/${participantId}`),
  })
  const key = ['final-eval', participantId]
  const evaluation = useQuery({ queryKey: key, queryFn: () => getJson<State>(base), retry: false })
  const start = useMutation({
    mutationFn: (modality: Modality) => postJson<State>(`${base}/start`, { modality, verbal_consent: true }),
    onSuccess: (s) => queryClient.setQueryData(key, s),
  })
  const [conflict, setConflict] = useState(false)
  const state = evaluation.data
  const status = (e: unknown) => (e instanceof ApiError ? e.status : 0)

  return (
    <div className="flex min-h-screen flex-col bg-(--color-bg)">
      <Header
        title="Final evaluation"
        code={participant.data?.external_code}
        answered={state?.modality ? state.answered : undefined}
        total={state?.total}
        paused={state?.modality && !state.completed_at ? false : undefined}
        done={!!state?.completed_at}
      />

      {status(participant.error) === 404 ? (
        <Notice kind="warning" title="Participant not found" action={{ label: 'Back to participants', to: '/pretest' }} className="m-8">
          Check the link, or pick the participant from the list.
        </Notice>
      ) : evaluation.isPending ? (
        <LoadingNotice title="Loading the final evaluation…" className="m-8" />
      ) : status(evaluation.error) === 409 ? (
        <Notice kind="warning" title="The final evaluation can't start yet" action={{ label: 'Back to participants', to: '/pretest' }} className="m-8">
          It needs this participant's completed pre-test and the five never-shown kanji from Content.
        </Notice>
      ) : evaluation.error ? (
        <OfflineNotice onRetry={() => void evaluation.refetch()} className="m-8" />
      ) : state!.completed_at ? (
        <Done state={state!} />
      ) : !state!.modality ? (
        <Start onStart={(m) => start.mutate(m)} error={start.isError} pending={start.isPending} />
      ) : (
        <>
          {conflict && (
            <div className="mx-auto w-full max-w-[880px] px-8 pt-8">
              <Notice kind="info" title="This kanji was already saved">
                It was answered from another tab or saved twice. The evaluation reloaded and continues from the next kanji.
              </Notice>
            </div>
          )}
          <KanjiItem<State>
            key={state!.next!.kanji_id}
            base={base}
            item={state!.next!}
            onSaved={(s) => {
              queryClient.setQueryData(key, s)
              setConflict(false)
            }}
            onConflict={() => {
              void evaluation.refetch()
              setConflict(true)
            }}
          />
        </>
      )}
    </div>
  )
}
