import { Navigate, type RouteObject } from 'react-router'
import { AppShell } from '@/components/shell/AppShell'
import { ParticipantList } from '@/features/participants/ParticipantList'
import { ParticipantView } from '@/features/participants/ParticipantView'
import { QualityView } from '@/features/quality/QualityView'
import { FinalEvalRun } from '@/features/pretest/FinalEvalRun'
import { PretestPick } from '@/features/pretest/PretestPick'
import { PretestRun } from '@/features/pretest/PretestRun'
import { RegisterParticipant } from '@/features/pretest/RegisterParticipant'
import { SessionList } from '@/features/sessions/SessionList'
import { FreeRecall } from '@/features/sessions/FreeRecall'
import { SessionView } from '@/features/sessions/SessionView'
import { TokensPage } from '@/features/tokens/TokensPage'
import { LiveMonitor } from '@/features/monitor/LiveMonitor'

// One route per v1 screen (stack-and-structure.md). Each renders its reserved
// placeholder until its task builds it.
export const routes: RouteObject[] = [
  {
    element: <AppShell />,
    children: [
      { index: true, element: <Navigate to="/sessions" replace /> },
      { path: 'sessions', element: <SessionList /> },
      { path: 'sessions/:sessionId', element: <SessionView /> },
      { path: 'participants', element: <ParticipantList /> },
      { path: 'participants/:participantId', element: <ParticipantView /> },
      { path: 'pretest', element: <PretestPick /> },
      { path: 'quality', element: <QualityView /> },
    ],
  },
  // V1.10 Register has its own top bar and no rail.
  { path: 'pretest/register', element: <RegisterParticipant /> },
  // V1.10 One kanji and Complete: focus mode, no rail (the participant looks at it).
  { path: 'pretest/:participantId', element: <PretestRun /> },
  // Final evaluation after the last visit (D-F6-377 (1)): the same focus mode.
  { path: 'final/:participantId', element: <FinalEvalRun /> },
  // V1.12 Block R free recall: focus mode, no rail (D-F6-226).
  { path: 'sessions/:sessionId/recall', element: <FreeRecall /> },
  // V1.13 Live session monitor: second screen, 1440 x 900, no rail, read-only (D-F6-231, D-F6-265).
  { path: 'monitor', element: <LiveMonitor /> },
  { path: 'monitor/:sessionId', element: <LiveMonitor /> },
  // Development reference, outside the rail: the tokens in both themes.
  { path: 'tokens', element: <TokensPage /> },
]
