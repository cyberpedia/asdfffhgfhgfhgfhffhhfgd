import type { Server } from 'socket.io';

export function emitSolve(io: Server, challengeId: string, payload: { teamId: string; userId: string; firstBlood: boolean }): void {
  io.to(`challenge:${challengeId}`).emit('challenge.solve', payload);
  if (payload.firstBlood) {
    io.emit('notification.first_blood', { challengeId, teamId: payload.teamId });
  }
}

export function emitUnlock(io: Server, teamId: string, challengeId: string): void {
  io.to(`team:${teamId}`).emit('challenge.unlock', { challengeId });
}
