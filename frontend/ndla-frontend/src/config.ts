/**
 * Copyright (c) 2016-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import type { LocaleType } from "./interfaces";

type RuntimeType = "test" | "development" | "production";

export function getEnvironmentVariable(key: string, fallback: string): string;
export function getEnvironmentVariable(key: string, fallback: boolean): boolean;
export function getEnvironmentVariable(key: string, fallback?: string): string | undefined;
export function getEnvironmentVariable(key: string, fallback?: string | boolean): string | boolean | undefined {
  const env = "env";
  const variableValue = process[env][key]; // Hack to prevent DefinePlugin replacing process.env
  if (typeof fallback === "boolean") {
    return variableValue ? variableValue.toLowerCase() === "true" : fallback;
  }

  return variableValue || fallback;
}

/**
 * A feature flag that can optionally be limited to a time window.
 * `start` and `end` are ISO 8601 timestamps (e.g. "2026-12-24T00:00:00+01:00").
 * The flag is active when `enabled` is true and `start <= now < end`.
 */
export type TimedFeatureFlag = {
  enabled: boolean;
  start?: string;
  end?: string;
};

type TimedFeatureFlags = {
  enableDialogApi: TimedFeatureFlag;
};

/**
 * Reads `key`, `${key}_START` and `${key}_END` from the environment.
 * Setting a start or end is enough to enable the flag within that window; `key` is then optional
 * and only needed to explicitly disable it (`key=false`). Without a window, `key` falls back to `fallback`.
 */
export const getTimedFeatureFlag = (key: string, fallback: boolean): TimedFeatureFlag => {
  const start = getEnvironmentVariable(`${key}_START`);
  const end = getEnvironmentVariable(`${key}_END`);
  for (const [name, value] of [
    [`${key}_START`, start],
    [`${key}_END`, end],
  ]) {
    if (value && Number.isNaN(Date.parse(value))) {
      throw new Error(`Invalid date in environment variable ${name}: "${value}". Expected an ISO 8601 timestamp.`);
    }
  }
  const hasTimeWindow = !!start || !!end;
  return { enabled: getEnvironmentVariable(key, hasTimeWindow || fallback), start, end };
};

export const isTimedFeatureEnabled = (flag: TimedFeatureFlag, now: Date = new Date()): boolean => {
  if (!flag.enabled) return false;
  const time = now.getTime();
  if (flag.start && time < Date.parse(flag.start)) return false;
  if (flag.end && time >= Date.parse(flag.end)) return false;
  return true;
};

/**
 * Exposes each entry of `featureFlags` as a boolean getter on the config (e.g. `config.enableDialogApi`),
 * evaluated at use time so that time-limited flags turn on and off without a restart.
 * Serialization turns the getters into plain values, so this must be re-applied on the client.
 */
const withTimedFeatureFlags = (config: Omit<ConfigType, keyof TimedFeatureFlags>): ConfigType => {
  for (const key of Object.keys(config.featureFlags) as (keyof TimedFeatureFlags)[]) {
    Object.defineProperty(config, key, {
      get: () => isTimedFeatureEnabled(config.featureFlags[key]),
      enumerable: true,
      configurable: true,
    });
  }
  return config as ConfigType;
};

const apiDomain = (ndlaEnvironment: string): string => {
  const ndlaEnvironmentHostname = ndlaEnvironment.replace("_", "-");
  switch (ndlaEnvironment) {
    case "local":
      return "http://api-gateway.ndla-local";
    case "dev":
      return "https://api.test.ndla.no";
    case "prod":
      return "https://api.ndla.no";
    default:
      return `https://api.${ndlaEnvironmentHostname}.ndla.no`;
  }
};

const ndlaFrontendDomain = (ndlaEnvironment: string): string => {
  const ndlaEnvironmentHostname = ndlaEnvironment.replace("_", "-");
  switch (ndlaEnvironment) {
    case "local":
      return "http://localhost:30017";
    case "dev":
      return "https://test.ndla.no";
    case "prod":
      return "https://ndla.no";
    default:
      return `https://${ndlaEnvironmentHostname}.ndla.no`;
  }
};

const ndlaKiUrl = (ndlaEnvironment: string): string => {
  const ndlaEnvironmentHostname = ndlaEnvironment.replace("_", "-");
  switch (ndlaEnvironment) {
    case "local":
    case "test":
      return "https://dev.ndla-ki.no";
    case "prod":
      return "https://ndla-ki.no";
    default:
      return `https://${ndlaEnvironmentHostname}.ndla-ki.no`;
  }
};

export const arenaDomain = (ndlaEnvironment: string): string => {
  const ndlaEnvironmentHostname = ndlaEnvironment.replace("_", "-");
  switch (ndlaEnvironment) {
    case "dev":
    case "local":
      return "arena.test.ndla.no";
    case "prod":
      return "arena.ndla.no";
    default:
      return `arena.${ndlaEnvironmentHostname}.ndla.no`;
  }
};

export const feideDomain = (ndlaEnvironment: string): string => {
  const ndlaEnvironmentHostname = ndlaEnvironment.replace("_", "-");
  switch (ndlaEnvironment) {
    case "local":
    case "dev":
      return "localhost";
    case "prod":
      return "ndla.no";
    default:
      return `${ndlaEnvironmentHostname}.ndla.no`;
  }
};

const loginHint = (ndlaEnvironment: string, autologinCookieEnabled: boolean): string | undefined => {
  if (!autologinCookieEnabled) return undefined;
  switch (ndlaEnvironment) {
    case "local":
    case "dev":
      return undefined;
    default:
      return "feide|all";
  }
};

export type ConfigType = {
  defaultLocale: LocaleType;
  componentName: string;
  componentVersion: string;
  ndlaEnvironment: string;
  host: string;
  port: string;
  redirectPort: string;
  logEnvironment: string;
  disableSSR: boolean;
  isNdlaProdEnvironment: boolean;
  ndlaApiUrl: string;
  graphqlApiHost: string | undefined;
  apiGatewayHost: string | undefined;
  ndlaFrontendDomain: string;
  ndlaKiUrl: string;
  zendeskWidgetKey: string | undefined;
  localGraphQLApi: boolean;
  graphqlApiPort: string;
  feideDomain: string;
  matomoUrl: string;
  matomoTagmanagerId: string;
  isVercel: boolean;
  monsidoToken: string;
  runtimeType: RuntimeType;
  isClient: boolean;
  enableSentry: boolean;
  sentrydsn: string;
  formbricksId: string;
  arenaDomain: string;
  autologinCookieEnabled: boolean;
  loginHint: string | undefined;
  featureFlags: TimedFeatureFlags;
  enableQuiz: boolean;
} & { readonly [K in keyof TimedFeatureFlags]: boolean };

const getServerSideConfig = (): ConfigType => {
  const ndlaEnvironment = getEnvironmentVariable("NDLA_ENVIRONMENT", "dev");
  return withTimedFeatureFlags({
    defaultLocale: "nb",
    componentName: "ndla-frontend",
    componentVersion:
      getEnvironmentVariable("COMPONENT_VERSION") ?? getEnvironmentVariable("VERCEL_DEPLOYMENT_ID") ?? "SNAPSHOT",
    ndlaEnvironment,
    host: getEnvironmentVariable("NDLA_FRONTEND_HOST", "localhost"),
    port: getEnvironmentVariable("NDLA_FRONTEND_PORT", "3000"),
    redirectPort: getEnvironmentVariable("NDLA_REDIRECT_PORT", "3001"),
    logEnvironment: getEnvironmentVariable("NDLA_ENVIRONMENT", "local"),
    disableSSR: getEnvironmentVariable("DISABLE_SSR", false),
    isNdlaProdEnvironment: ndlaEnvironment === "prod",
    ndlaApiUrl: getEnvironmentVariable("NDLA_API_URL", apiDomain(ndlaEnvironment)),
    graphqlApiHost: getEnvironmentVariable("GRAPHQL_API_HOST"),
    apiGatewayHost: getEnvironmentVariable("API_GATEWAY_HOST"),
    ndlaFrontendDomain: getEnvironmentVariable("FRONTEND_DOMAIN", ndlaFrontendDomain(ndlaEnvironment)),
    ndlaKiUrl: ndlaKiUrl(ndlaEnvironment),
    zendeskWidgetKey: getEnvironmentVariable("NDLA_ZENDESK_WIDGET_KEY"),
    localGraphQLApi: getEnvironmentVariable("LOCAL_GRAPHQL_API", false),
    graphqlApiPort: getEnvironmentVariable("LOCAL_GRAPHQL_API_PORT", "4000"),
    feideDomain: getEnvironmentVariable("FEIDE_DOMAIN", feideDomain(ndlaEnvironment)),
    matomoUrl: getEnvironmentVariable("MATOMO_URL", "https://tall.ndla.no"),
    matomoTagmanagerId: getEnvironmentVariable("MATOMO_TAGMANAGER_ID", ""),
    isVercel: getEnvironmentVariable("IS_VERCEL", false),
    monsidoToken: getEnvironmentVariable("MONSIDO_TOKEN", ""),
    runtimeType: getEnvironmentVariable("NODE_ENV", "development") as RuntimeType,
    isClient: false,
    enableSentry: getEnvironmentVariable("ENABLE_SENTRY", true),
    sentrydsn: getEnvironmentVariable(
      "SENTRY_DSN",
      "https://0058e1cbf3df96a365c7afefee29b665@o4508018773524480.ingest.de.sentry.io/4508018776735824",
    ),
    formbricksId: getEnvironmentVariable("FORMBRICKS_ID", ""),
    arenaDomain: getEnvironmentVariable("ARENA_DOMAIN", arenaDomain(ndlaEnvironment)),
    autologinCookieEnabled: getEnvironmentVariable("AUTOLOGIN_COOKIE_ENABLED", false),
    loginHint: loginHint(ndlaEnvironment, getEnvironmentVariable("AUTOLOGIN_COOKIE_ENABLED", false)),
    featureFlags: {
      enableDialogApi: getTimedFeatureFlag("ENABLE_DIALOG_API", false),
    },
    enableQuiz: getEnvironmentVariable("ENABLE_QUIZ", true),
  });
};

export function getUniversalConfig() {
  if (import.meta.env.SSR || import.meta.env.MODE === "test") {
    return getServerSideConfig();
  }

  return withTimedFeatureFlags(window.DATA.config);
}

export default getUniversalConfig();
