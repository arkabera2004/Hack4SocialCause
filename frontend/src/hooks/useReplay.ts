import { useEffect, useRef, useState } from 'react'
import { api } from '../api/client'
import type { Replay2023 } from '../api/types'

const FRAME_MS = 800

export interface ReplayState {
  data: Replay2023 | null
  error: Error | null
  frameIndex: number
  setFrameIndex: (index: number) => void
  playing: boolean
  togglePlay: () => void
}

export function useReplay(active: boolean): ReplayState {
  const [data, setData] = useState<Replay2023 | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [frameIndex, setFrameIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const reducedMotion = useRef(window.matchMedia('(prefers-reduced-motion: reduce)').matches)

  useEffect(() => {
    if (!active || data || error) return
    api.replay2023().then(setData).catch((err: Error) => setError(err))
  }, [active, data, error])

  useEffect(() => {
    if (!active) {
      setPlaying(false)
      setFrameIndex(0)
    }
  }, [active])

  useEffect(() => {
    if (!playing || !data || reducedMotion.current) return
    const timer = setInterval(() => {
      setFrameIndex((i) => (i + 1 >= data.frames.length ? 0 : i + 1))
    }, FRAME_MS)
    return () => clearInterval(timer)
  }, [playing, data])

  return {
    data,
    error,
    frameIndex,
    setFrameIndex,
    playing,
    togglePlay: () => setPlaying((p) => !p),
  }
}
