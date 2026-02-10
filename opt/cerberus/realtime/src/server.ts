import http from 'node:http';
import express from 'express';
import { Server } from 'socket.io';
import Redis from 'ioredis';
import { createAdapter } from '@socket.io/redis-adapter';
import { z } from 'zod';

import { emitAdminSnapshot } from './handlers/admin.js';
import { emitUnlock } from './handlers/challenge.js';
import { emitLeaderboardUpdate } from './handlers/leaderboard.js';
import { emitNotification } from './handlers/notifications.js';
import { authenticateSocket, canJoinRoom } from './middleware/auth.js';

const env = z
  .object({
    PORT: z.coerce.number().default(7300),
    REDIS_URL: z.string().default('redis://127.0.0.1:6379/0'),
  })
  .parse(process.env);

const app = express();
app.use(express.json({ limit: '256kb' }));

const httpServer = http.createServer(app);
const io = new Server(httpServer, {
  cors: { origin: true, credentials: true },
  transports: ['websocket', 'polling'],
  perMessageDeflate: true,
});

const redisPub = new Redis(env.REDIS_URL);
const redisSub = new Redis(env.REDIS_URL);
const redisStore = new Redis(env.REDIS_URL);
io.adapter(createAdapter(redisPub, redisSub));

type Presence = { userId: string; teamId: string; connectedAt: number };
const presence = new Map<string, Presence>();
const socketRate = new Map<string, { count: number; resetAt: number }>();

io.use(async (socket, next) => {
  try {
    const claims = authenticateSocket(socket);
    socket.data.claims = claims;
    return next();
  } catch {
    return next(new Error('UNAUTHORIZED'));
  }
});

io.on('connection', async (socket) => {
  const claims = socket.data.claims as { sub: string; team_id: string };
  presence.set(socket.id, { userId: claims.sub, teamId: claims.team_id, connectedAt: Date.now() });

  await socket.join(`user:${claims.sub}`);
  await socket.join(`team:${claims.team_id}`);
  await socket.join('leaderboard:global');

  socket.on('room.join', async (payload: unknown) => {
    const parsed = z.object({ room: z.string().max(128) }).safeParse(payload);
    if (!parsed.success) return;

    if (!canJoinRoom(socket.data.claims, parsed.data.room)) {
      socket.emit('error.room', { error: 'FORBIDDEN_ROOM' });
      return;
    }

    const key = `${claims.sub}:join`;
    const now = Date.now();
    const bucket = socketRate.get(key);
    if (!bucket || now > bucket.resetAt) {
      socketRate.set(key, { count: 1, resetAt: now + 60_000 });
    } else if (bucket.count >= 30) {
      socket.emit('error.rate_limit', { error: 'RATE_LIMITED' });
      return;
    } else {
      bucket.count += 1;
    }

    await socket.join(parsed.data.room);
  });

  socket.on('disconnect', () => {
    presence.delete(socket.id);
  });

  const backlogKey = `rt:backlog:user:${claims.sub}`;
  const backlog = await redisStore.lrange(backlogKey, 0, 20);
  if (backlog.length > 0) socket.emit('notification.backlog', backlog.map((x) => JSON.parse(x)));
});

app.get('/realtime/sse/leaderboard', async (_req, res) => {
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');

  const interval = setInterval(() => {
    const payload = { ts: Date.now(), type: 'leaderboard.heartbeat' };
    res.write(`event: heartbeat\ndata: ${JSON.stringify(payload)}\n\n`);
  }, 15_000);

  res.on('close', () => {
    clearInterval(interval);
    res.end();
  });
});

app.post('/realtime/internal/leaderboard', async (req, res) => {
  const parsed = z
    .object({ previous: z.array(z.any()), next: z.array(z.any()), frozen: z.boolean().default(false), anonymous: z.boolean().default(false) })
    .safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'INVALID_PAYLOAD' });
  emitLeaderboardUpdate(io, parsed.data.previous, parsed.data.next, { frozen: parsed.data.frozen, anonymous: parsed.data.anonymous });
  return res.json({ ok: true });
});

app.post('/realtime/internal/notify', async (req, res) => {
  const parsed = z
    .object({ userId: z.string(), message: z.string(), type: z.enum(['first_blood', 'challenge_unlock', 'team_invite', 'announcement']), priority: z.enum(['low', 'normal', 'urgent']) })
    .safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'INVALID_PAYLOAD' });

  const payload = { type: parsed.data.type, message: parsed.data.message, priority: parsed.data.priority };
  emitNotification(io, parsed.data.userId, payload);
  await redisStore.lpush(`rt:backlog:user:${parsed.data.userId}`, JSON.stringify(payload));
  await redisStore.ltrim(`rt:backlog:user:${parsed.data.userId}`, 0, 200);
  return res.json({ ok: true });
});

app.post('/realtime/internal/unlock', async (req, res) => {
  const parsed = z.object({ teamId: z.string(), challengeId: z.string() }).safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'INVALID_PAYLOAD' });
  emitUnlock(io, parsed.data.teamId, parsed.data.challengeId);
  return res.json({ ok: true });
});

app.get('/realtime/internal/admin', async (_req, res) => {
  const activeUsers = new Set([...presence.values()].map((p) => p.userId)).size;
  const snapshot = { activeUsers, activeChallenges: 0, solvesLastMinute: 0 };
  emitAdminSnapshot(io, snapshot);
  return res.json(snapshot);
});

httpServer.listen(env.PORT, () => {
  // eslint-disable-next-line no-console
  console.log(`Cerberus realtime listening on :${env.PORT}`);
});
