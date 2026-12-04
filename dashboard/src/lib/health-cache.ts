import { unstable_cache } from "next/cache";
import { loadDeployment } from "@/lib/deployment";
import { readAnsweredShare, readChainStateWithTimeout, type AnsweredShare } from "@/lib/chain";
import type { AgentHealth } from "@/lib/agent-health";

export type HealthReport = { agent: AgentHealth | null; last24h: AnsweredShare | null; errors: string[] };

/**
 * The agent's health and its answered share over 24 hours, from Base Sepolia. The 24-hour read is
 * about twenty log queries, so the report is cached for five minutes rather than read per visit.
 */
export const readHealthReport = unstable_cache(
  async (): Promise<HealthReport> => {
    const deployment = await loadDeployment();
    const errors: string[] = [];
    const [snapshot, last24h] = await Promise.all([
      readChainStateWithTimeout(deployment),
      readAnsweredShare(deployment).catch((error: Error) => {
        errors.push(`answered share: ${error.message}`);
        return null;
      }),
    ]);
    return { agent: snapshot.agent, last24h, errors: [...snapshot.errors, ...errors] };
  },
  ["helm-health-report"],
  { revalidate: 300 },
);
