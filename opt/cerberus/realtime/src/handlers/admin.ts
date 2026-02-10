import type { Server } from 'socket.io';

export interface AdminSnapshot {
  activeUsers: number;
  activeChallenges: number;
  solvesLastMinute: number;
}

export function emitAdminSnapshot(io: Server, snapshot: AdminSnapshot): void {
  io.to('admin:monitor').emit('admin.snapshot', snapshot);
}
