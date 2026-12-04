import { agentHealthText } from "@/lib/agent-health";
import type { HealthReport } from "@/lib/health-cache";

/**
 * The agent's answered share over 24 hours, always; and, when no cycle has been answered for
 * the threshold, a banner that says so in words. The contract keeps writing cycles off safely
 * while the agent is away, so the page says that too.
 */
function lastAnswered(agent: HealthReport["agent"]): string {
  if (!agent || agent.lastCycleId === null || agent.lastAnsweredAt === null) return "no answered cycle in the window";
  const at = new Date(agent.lastAnsweredAt * 1000).toISOString().slice(11, 16);
  return `last answered cycle ${agent.lastCycleId} at ${at} UTC`;
}

export function AgentBanner({ report }: { report: HealthReport }) {
  const { agent, last24h } = report;
  const share =
    last24h && last24h.share !== null
      ? `${last24h.answered} of ${last24h.asked} cycles answered in the last 24 hours (${Math.round(last24h.share * 100)}%)`
      : "answered share over 24 hours unread";
  if (agent && agent.status === "down") {
    return (
      <div className="agent-banner down" role="alert">
        <strong>Agent not answering</strong> · {agentHealthText(agent)} · {lastAnswered(agent)}. The contract keeps opening cycles and writes each one
        off when its 600 s window closes; no funds move. {share}.
      </div>
    );
  }
  return (
    <div className="agent-banner" role="status">
      Agent {agent ? agentHealthText(agent) : "status unread"} · {lastAnswered(agent)} · {share}
    </div>
  );
}
