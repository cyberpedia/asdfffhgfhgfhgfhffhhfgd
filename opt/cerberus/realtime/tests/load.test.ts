/**
 * Artillery example config for load testing websocket+sse.
 * Run: artillery run tests/load.test.ts (after converting to yaml/json if needed)
 */
export const artilleryConfig = {
  config: {
    target: 'http://127.0.0.1:7300',
    phases: [
      { duration: 60, arrivalRate: 20 },
      { duration: 120, arrivalRate: 50 },
    ],
    engines: { socketio: {} },
  },
  scenarios: [
    {
      name: 'leaderboard-room-join-and-events',
      engine: 'socketio',
      flow: [
        { emit: { channel: 'room.join', data: { room: 'leaderboard:global' } } },
        { think: 5 },
      ],
    },
  ],
};
