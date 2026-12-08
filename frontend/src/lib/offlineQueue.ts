// Pure queue logic for offline check-ins, kept storage-free so it is testable with
// plain node (see scripts/test_offline_queue.mjs) and so a component only needs to
// read/write one JSON blob to localStorage around it.
export interface QueuedCheckIn {
  id: string
  status: 'safe' | 'need_help'
  lat: number
  lng: number
}

export function addToQueue(
  queue: QueuedCheckIn[],
  item: Omit<QueuedCheckIn, 'id'>,
  id: string = `${Date.now()}-${Math.random().toString(36).slice(2)}`,
): QueuedCheckIn[] {
  return [...queue, { ...item, id }]
}

export function removeFromQueue(queue: QueuedCheckIn[], id: string): QueuedCheckIn[] {
  return queue.filter((q) => q.id !== id)
}
