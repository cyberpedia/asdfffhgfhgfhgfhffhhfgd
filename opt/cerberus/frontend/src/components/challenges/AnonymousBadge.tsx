function stableTeamNumber(input: string): number {
  let hash = 0;
  for (let i = 0; i < input.length; i += 1) {
    hash = (hash * 31 + input.charCodeAt(i)) % 100000;
  }
  return hash % 999;
}

export function AnonymousBadge({ teamId }: { teamId: string }) {
  const num = stableTeamNumber(teamId);
  return <span className="text-xs border px-2 py-1">Team #{num.toString().padStart(3, '0')}</span>;
}
