import type { Server } from 'socket.io';

export type NotificationType = 'first_blood' | 'challenge_unlock' | 'team_invite' | 'announcement';

export function emitNotification(
  io: Server,
  userId: string,
  payload: { type: NotificationType; message: string; priority: 'low' | 'normal' | 'urgent' }
): void {
  if (payload.priority === 'urgent') {
    io.to(`user:${userId}`).emit('notification.urgent', payload);
  } else {
    io.to(`user:${userId}`).emit('notification.inapp', payload);
  }
}

export function emitDigest(io: Server, userId: string, notifications: Array<{ type: NotificationType; message: string }>): void {
  io.to(`user:${userId}`).emit('notification.digest', { notifications });
}
