import { createPublicKey, verify } from "node:crypto";

const ISSUER = "https://token.actions.githubusercontent.com";
const AUDIENCE = "bloxd-player-search-db-config";
const REPOSITORY = "imu31465/bloxd-player-search-tasks";
const REPOSITORY_ID = "1466604478";
const OWNER_ID = "105418158";
const JWKS_URL = "https://token.actions.githubusercontent.com/.well-known/jwks";

const RUNTIME_WORKFLOWS = new Set([
  `${REPOSITORY}/.github/workflows/census.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/enrich.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/sweep.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/production-availability.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/source-pr-validation.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/name-scan.yml@refs/heads/main`,
  `${REPOSITORY}/.github/workflows/meta-storage-maintenance.yml@refs/heads/main`
]);

const MIGRATION_WORKFLOW =
  `${REPOSITORY}/.github/workflows/neon-shard-migration.yml@refs/heads/main`;

let jwksCache = { expiresAt: 0, keys: [] };

function decodeBase64Url(value) {
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/") +
    "=".repeat((4 - value.length % 4) % 4);
  return Buffer.from(base64, "base64");
}

function decodeJson(value) {
  return JSON.parse(decodeBase64Url(value).toString("utf8"));
}

async function getJwks() {
  if (jwksCache.expiresAt > Date.now() && jwksCache.keys.length) {
    return jwksCache.keys;
  }
  const response = await fetch(JWKS_URL, {
    headers: { accept: "application/json" },
    cache: "no-store"
  });
  if (!response.ok) throw new Error("GitHub signing keys unavailable");
  const payload = await response.json();
  if (!Array.isArray(payload.keys)) throw new Error("Invalid JWKS response");
  jwksCache = { keys: payload.keys, expiresAt: Date.now() + 5 * 60 * 1000 };
  return jwksCache.keys;
}

async function verifyGitHubToken(token) {
  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("Invalid token");
  const header = decodeJson(parts[0]);
  const claims = decodeJson(parts[1]);
  if (header.alg !== "RS256" || typeof header.kid !== "string") {
    throw new Error("Invalid token header");
  }

  const now = Math.floor(Date.now() / 1000);
  const audienceOk = claims.aud === AUDIENCE ||
    (Array.isArray(claims.aud) && claims.aud.includes(AUDIENCE));
  if (
    claims.iss !== ISSUER ||
    !audienceOk ||
    !Number.isFinite(claims.exp) ||
    claims.exp <= now ||
    claims.exp > now + 900 ||
    (Number.isFinite(claims.nbf) && claims.nbf > now + 30) ||
    !Number.isFinite(claims.iat) ||
    claims.iat < now - 900 ||
    claims.iat > now + 30
  ) {
    throw new Error("Invalid token claims");
  }

  if (
    claims.repository !== REPOSITORY ||
    String(claims.repository_id) !== REPOSITORY_ID ||
    String(claims.repository_owner_id) !== OWNER_ID ||
    claims.ref !== "refs/heads/main" ||
    claims.event_name === "pull_request" ||
    typeof claims.workflow_ref !== "string"
  ) {
    throw new Error("Repository identity mismatch");
  }

  const jwk = (await getJwks()).find(key =>
    key.kid === header.kid && key.kty === "RSA" && key.alg === "RS256"
  );
  if (!jwk) throw new Error("Unknown signing key");
  const publicKey = createPublicKey({ key: jwk, format: "jwk" });
  const valid = verify(
    "RSA-SHA256",
    Buffer.from(parts[0] + "." + parts[1]),
    publicKey,
    decodeBase64Url(parts[2])
  );
  if (!valid) throw new Error("Invalid token signature");
  return claims;
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store, private, max-age=0");
  res.setHeader("Pragma", "no-cache");
  res.setHeader("Vary", "Authorization");
  res.setHeader("X-Content-Type-Options", "nosniff");

  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return res.status(405).json({ error: "method_not_allowed" });
  }

  const mode = req.query?.mode;
  if (mode !== "runtime" && mode !== "migration") {
    return res.status(404).json({ error: "not_found" });
  }

  const authorization = req.headers.authorization || "";
  if (!authorization.startsWith("Bearer ")) {
    return res.status(401).json({ error: "unauthorized" });
  }

  try {
    const claims = await verifyGitHubToken(authorization.slice(7));
    if (mode === "migration") {
      if (claims.workflow_ref !== MIGRATION_WORKFLOW) {
        return res.status(403).json({ error: "forbidden" });
      }
      const config = process.env.PS_MIGRATION_CONFIG_JSON;
      if (!config) throw new Error("Migration config unavailable");
      return res.status(200).json(JSON.parse(config));
    }

    if (!RUNTIME_WORKFLOWS.has(claims.workflow_ref)) {
      return res.status(403).json({ error: "forbidden" });
    }
    const config = process.env.PS_RUNTIME_CONFIG_JSON;
    if (!config) throw new Error("Runtime config unavailable");
    return res.status(200).json(JSON.parse(config));
  } catch {
    return res.status(401).json({ error: "unauthorized" });
  }
}
