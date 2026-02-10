import type { Socket } from 'socket.io';
import jwt from 'jsonwebtoken';

export interface RealtimeClaims {
  sub: string;
  team_id: string;
  role: 'player' | 'admin' | 'super_admin';
}

const JWT_SECRET = process.env.CERBERUS_JWT_SECRET ?? 'change-me-in-prod';

export function authenticateSocket(socket: Socket): RealtimeClaims {
  const raw = socket.handshake.auth.token || socket.handshake.headers.authorization?.replace('Bearer ', '');
  if (!raw || typeof raw !== 'string') {
    throw new Error('UNAUTHORIZED');
  }
  const payload = jwt.verify(raw, JWT_SECRET) as RealtimeClaims;
  if (!payload.team_id || !payload.sub) {
    throw new Error('INVALID_TOKEN');
  }
  return payload;
}

export function canJoinRoom(claims: RealtimeClaims, room: string): boolean {
  if (room === `team:${claims.team_id}` || room === `user:${claims.sub}`) return true;
  if (room.startsWith('challenge:')) return true;
  if (room.startsWith('admin:')) return claims.role === 'admin' || claims.role === 'super_admin';
  return false;
}
