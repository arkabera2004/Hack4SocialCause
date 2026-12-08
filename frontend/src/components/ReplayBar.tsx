import { Pause, Play } from 'lucide-react'
import type { ReplayFrame, ReplayVillageSummary } from '../api/types'
import { LEVEL_COLOR } from '../lib/risk'

function formatFrameTime(iso: string): string {
  return new Date(iso).toLocaleString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit',
  })
}

function formatLeadTime(minutes: number | null): string {
  if (minutes === null) return 'n/a'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return hours > 0 ? `${hours}h ${mins}m` : `${mins}m`
}

interface ReplayBarProps {
  frames: ReplayFrame[]
  summary: ReplayVillageSummary[]
  frameIndex: number
  onFrameIndexChange: (index: number) => void
  playing: boolean
  onTogglePlay: () => void
  onExit: () => void
}

export default function ReplayBar({
  frames, summary, frameIndex, onFrameIndexChange, playing, onTogglePlay, onExit,
}: ReplayBarProps) {
  const frame = frames[frameIndex]
  const downstreamSummary = [...summary].sort((a, b) => (a.wave_arrival_at ?? '').localeCompare(b.wave_arrival_at ?? ''))

  return (
    <div className="border-t border-card-border bg-dark text-paper">
      <div className="flex items-center gap-3 px-3 py-2">
        <button
          type="button"
          onClick={onTogglePlay}
          className="flex min-h-11 min-w-11 items-center justify-center rounded-full bg-teal/80 hover:bg-teal"
          aria-label={playing ? 'Pause replay' : 'Play replay'}
        >
          {playing ? <Pause size={18} /> : <Play size={18} />}
        </button>
        <input
          type="range"
          min={0}
          max={frames.length - 1}
          value={frameIndex}
          onChange={(e) => onFrameIndexChange(Number(e.target.value))}
          className="flex-1"
          aria-label="Replay time"
        />
        <span className="w-44 shrink-0 text-right text-sm tabular-nums">{frame && formatFrameTime(frame.time)}</span>
        <button
          type="button"
          onClick={onExit}
          className="min-h-11 shrink-0 rounded-md border border-paper/40 px-3 py-1.5 text-sm hover:bg-paper/10"
        >
          Exit replay
        </button>
      </div>
      <div className="max-h-40 overflow-y-auto border-t border-paper/20 px-3 py-2">
        <table className="w-full text-left text-xs">
          <thead className="text-paper/70">
            <tr>
              <th className="py-1 pr-2">Village</th>
              <th className="py-1 pr-2">First High</th>
              <th className="py-1 pr-2">Wave arrival</th>
              <th className="py-1 pr-2">Lead time</th>
            </tr>
          </thead>
          <tbody>
            {downstreamSummary.map((row) => (
              <tr key={row.village_id} className="border-t border-paper/10">
                <td className="py-1 pr-2 font-medium">{row.name}</td>
                <td className="py-1 pr-2">{row.first_high_at ? formatFrameTime(row.first_high_at) : '—'}</td>
                <td className="py-1 pr-2">{row.wave_arrival_at ? formatFrameTime(row.wave_arrival_at) : '—'}</td>
                <td
                  className="py-1 pr-2 font-medium"
                  style={{ color: row.lead_time_minutes !== null ? LEVEL_COLOR.High : undefined }}
                >
                  {formatLeadTime(row.lead_time_minutes)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
