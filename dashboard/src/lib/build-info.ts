/**
 * The commit this deployment was built from, as Vercel sets it for a Git deployment, so anyone
 * can check logged out that the live site runs the commit the repository says it does. Null when
 * the build did not come from Git (a local build, or a CLI upload).
 */
export function buildCommit(env: Record<string, string | undefined> = process.env): string | null {
  const sha = env.VERCEL_GIT_COMMIT_SHA?.trim();
  return sha && /^[0-9a-f]{40}$/.test(sha) ? sha : null;
}
