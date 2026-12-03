/**
 * Input for /try and /api/try: the visitor's limits and a sample proposal.
 *
 * This module only validates input. It holds no copy of the enforcer's rule: the answer
 * comes from the deployed bytecode (`enforcer-evm.ts`). The limit checks below are the
 * vault's own `setLimits` revert conditions, so a limit set /try accepts is one the vault
 * would accept too.
 */
export type TryInput = {
  limits: {
    lpShareMinBps: number;
    lpShareMaxBps: number;
    rangeWidthMinBps: number;
    rangeWidthMaxBps: number;
    volExitLevelBps: number;
    minTradeBps: number;
  };
  proposal: { lpShareBps: number; rangeWidthBps: number };
  /** Answer after the freshness window has closed, to see a stale refusal. */
  late: boolean;
};

type Field = { param: string; label: string; help: string; max: number; group: "limits" | "proposal" };

export const TRY_FIELDS: Array<Field & { key: string }> = [
  { group: "limits", key: "lpShareMinBps", param: "lpMin", label: "Least in liquidity", help: "The vault never holds less than this in the liquidity position.", max: 10_000 },
  { group: "limits", key: "lpShareMaxBps", param: "lpMax", label: "Most in liquidity", help: "However confident the model is, never more than this.", max: 10_000 },
  { group: "limits", key: "rangeWidthMinBps", param: "rangeMin", label: "Narrowest price range", help: "Half-width of the liquidity range, as a share of price.", max: 10_000 },
  { group: "limits", key: "rangeWidthMaxBps", param: "rangeMax", label: "Widest price range", help: "Half-width of the liquidity range, as a share of price.", max: 10_000 },
  { group: "limits", key: "volExitLevelBps", param: "volExit", label: "Exit at volatility", help: "Above this volatility, measured by the contract itself, liquidity goes to zero.", max: 1_000_000 },
  { group: "limits", key: "minTradeBps", param: "minTrade", label: "Smallest move worth making", help: "Smaller changes are not executed, so gas is not spent on noise.", max: 10_000 },
  { group: "proposal", key: "lpShareBps", param: "ask", label: "Model asks for, in liquidity", help: "A sample proposal, as the agent would post it.", max: 10_000 },
  { group: "proposal", key: "rangeWidthBps", param: "range", label: "Model asks for, range width", help: "The proposal's range half-width.", max: 10_000 },
];

const KNOWN = new Set([...TRY_FIELDS.map((field) => field.param), "late"]);
const INTEGER = /^\d{1,7}$/;

export type TryParse = { ok: true; input: TryInput } | { ok: false; errors: string[]; input: TryInput };

export function parseTryInput(
  params: Record<string, string | string[] | undefined>,
  defaults: TryInput["limits"],
): TryParse {
  const errors: string[] = [];
  for (const name of Object.keys(params)) {
    if (!KNOWN.has(name)) errors.push(`unknown parameter "${name.slice(0, 32)}"`);
  }
  const values: Record<string, number> = { ...defaults, lpShareBps: 9000, rangeWidthBps: 1000 };
  for (const field of TRY_FIELDS) {
    const raw = params[field.param];
    if (raw === undefined || raw === "") continue;
    if (Array.isArray(raw)) {
      errors.push(`${field.param} is given more than once`);
      continue;
    }
    if (!INTEGER.test(raw)) {
      errors.push(`${field.param} must be a whole number of basis points`);
      continue;
    }
    const value = Number(raw);
    if (value > field.max) {
      errors.push(`${field.param} must be at most ${field.max}`);
      continue;
    }
    values[field.key] = value;
  }
  const late = params.late === "1" || params.late === "on";
  if (params.late !== undefined && !late && params.late !== "0") errors.push('late must be "1" or "0"');
  const input: TryInput = {
    limits: {
      lpShareMinBps: values.lpShareMinBps,
      lpShareMaxBps: values.lpShareMaxBps,
      rangeWidthMinBps: values.rangeWidthMinBps,
      rangeWidthMaxBps: values.rangeWidthMaxBps,
      volExitLevelBps: values.volExitLevelBps,
      minTradeBps: values.minTradeBps,
    },
    proposal: { lpShareBps: values.lpShareBps, rangeWidthBps: values.rangeWidthBps },
    late,
  };
  if (errors.length === 0) {
    // HelmVault.setLimits reverts with InvalidLimits on exactly these.
    const l = input.limits;
    if (l.lpShareMinBps > l.lpShareMaxBps) errors.push("lpMin must not exceed lpMax");
    if (l.rangeWidthMinBps > l.rangeWidthMaxBps) errors.push("rangeMin must not exceed rangeMax");
    if (l.rangeWidthMinBps === 0) errors.push("rangeMin must be above 0");
    if (l.lpShareMaxBps === 0) errors.push("lpMax must be above 0");
  }
  return errors.length ? { ok: false, errors, input } : { ok: true, input };
}

export function tryQuery(input: TryInput): string {
  const values: Record<string, number> = { ...input.limits, ...input.proposal };
  const parts = TRY_FIELDS.map((field) => `${field.param}=${values[field.key]}`);
  if (input.late) parts.push("late=1");
  return parts.join("&");
}
