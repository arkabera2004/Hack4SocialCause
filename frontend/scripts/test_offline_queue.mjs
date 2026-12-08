// Quick assert-based check for the offline check-in queue logic.
// Run with: node --experimental-strip-types scripts/test_offline_queue.mjs
// No frontend test runner exists in this project; this avoids adding one just for
// one small pure function.
import assert from 'node:assert/strict'
import { addToQueue, removeFromQueue } from '../src/lib/offlineQueue.ts'

let queue = []
queue = addToQueue(queue, { status: 'safe', lat: 27.6, lng: 88.6 }, 'a')
queue = addToQueue(queue, { status: 'need_help', lat: 27.2, lng: 88.5 }, 'b')
assert.equal(queue.length, 2)
assert.deepEqual(queue[0], { status: 'safe', lat: 27.6, lng: 88.6, id: 'a' })

queue = removeFromQueue(queue, 'a')
assert.equal(queue.length, 1)
assert.equal(queue[0].id, 'b')

queue = removeFromQueue(queue, 'does-not-exist')
assert.equal(queue.length, 1, 'removing an unknown id must not touch the queue')

const autoId1 = addToQueue([], { status: 'safe', lat: 0, lng: 0 })[0].id
const autoId2 = addToQueue([], { status: 'safe', lat: 0, lng: 0 })[0].id
assert.notEqual(autoId1, autoId2, 'auto-generated ids must be unique so each item sends exactly once')

console.log('offlineQueue: all assertions passed')
