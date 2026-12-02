/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { readFileSync } from "node:fs";
import { cp } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { sentryVitePlugin } from "@sentry/vite-plugin";
import sirv from "sirv";
import {
  type ConfigEnv,
  defaultClientConditions,
  defaultServerConditions,
  defineConfig,
  mergeConfig,
  type Plugin,
  type UserConfig,
  type UserConfigFnObject,
} from "vite";
import type { ViteUserConfig } from "vitest/config";

export const ndlaClientConditions: string[] = ["ndla-source", ...defaultClientConditions];
export const ndlaServerConditions: string[] = ["ndla-source", ...defaultServerConditions];

interface NdlaConfigOptions {
  outputLayout?: boolean;
}

const ndlaConfig = ({ command }: ConfigEnv, { outputLayout = true }: NdlaConfigOptions): UserConfig => ({
  resolve: { conditions: ndlaClientConditions },
  ssr: {
    noExternal: command === "build" ? true : undefined,
    external: ["vite"],
    resolve: { conditions: ndlaServerConditions },
  },
  environments: {
    client: {
      build: {
        target: "baseline-widely-available",
        assetsDir: "assets",
        sourcemap: true,
        ...(outputLayout && {
          outDir: "build/public",
          emptyOutDir: true,
          copyPublicDir: true,
          manifest: true,
        }),
      },
    },
    ssr: {
      build: {
        target: "node24",
        sourcemap: true,
        rolldownOptions: {
          output: {
            // Otherwise, chunks imported by the entry run before the entry's own modules, like `@ndla/shared/instrumentation`
            strictExecutionOrder: true,
            ...(outputLayout && {
              format: "es",
              entryFileNames: "[name].mjs",
              codeSplitting: false,
            }),
          },
        },
        ...(outputLayout && {
          outDir: "build",
          emptyOutDir: false,
          copyPublicDir: false,
        }),
      },
    },
  },
});

type TestOptions = NonNullable<ViteUserConfig["test"]>;

export const ndlaJsdomTest = (overrides?: TestOptions): TestOptions => ({
  include: ["src/**/__tests__/**/*-test.(js|jsx|ts|tsx)"],
  environment: "jsdom",
  pool: "vmThreads",
  globals: true,
  setupFiles: "./src/__tests__/vitest.setup.ts",
  ...overrides,
});

export const ndlaNodeTest = (overrides?: TestOptions): TestOptions => ({
  include: ["src/**/__tests__/**/*-test.(js|ts)"],
  environment: "node",
  globals: true,
  ...overrides,
});

export const defineNdlaConfig = (
  overrides?: UserConfig | ((env: ConfigEnv) => UserConfig),
  options: NdlaConfigOptions = {},
): UserConfigFnObject => {
  return defineConfig((env) => {
    const overrideConfig = typeof overrides === "function" ? overrides(env) : (overrides ?? {});
    return mergeConfig(ndlaConfig(env, options), overrideConfig);
  });
};

const MATHJAX_FONT = "mathjax-newcm";

/**
 * Serves MathJax from the `mathjax` npm package instead of a CDN. MathJax lazy-loads extensions, speech
 * rules and fonts relative to where it is served from, so the package is copied into the client build
 * (and served from node_modules in dev) instead of being bundled. The paths contain the package versions,
 * so they can be cached as immutable together with the rest of `/assets`.
 *
 * `appDir` is the directory of the app's package.json, usually `import.meta.dirname` in its vite.config.ts.
 * The URLs are exposed to the app as `import.meta.env.MATHJAX_SRC` and `import.meta.env.MATHJAX_PATHS`.
 */
export const ndlaMathJaxPlugin = (appDir: string): Plugin => {
  let mathjax: { dir: string; base: string } | undefined;
  let fonts: { dir: string; base: string } | undefined;

  const mounts = () => (mathjax && fonts ? [mathjax, fonts] : []);

  return {
    name: "ndla-mathjax",
    config() {
      // Resolved from the app, since mathjax is a dependency of the apps and not of the workspace root
      const appRequire = createRequire(path.join(appDir, "package.json"));
      const mathjaxPkg = appRequire.resolve("mathjax/package.json");
      const fontPkg = createRequire(mathjaxPkg).resolve(`@mathjax/${MATHJAX_FONT}-font/package.json`);
      const version = (pkg: string): string => JSON.parse(readFileSync(pkg, "utf8")).version;

      mathjax = { dir: path.dirname(mathjaxPkg), base: `/assets/mathjax/${version(mathjaxPkg)}` };
      // MathJax looks the font up at `[fonts]/<font>-font`
      fonts = { dir: path.dirname(fontPkg), base: `/assets/mathjax-fonts/${version(fontPkg)}/${MATHJAX_FONT}-font` };

      return {
        define: {
          "import.meta.env.MATHJAX_SRC": JSON.stringify(`${mathjax.base}/mml-chtml.js`),
          "import.meta.env.MATHJAX_PATHS": JSON.stringify({
            mathjax: mathjax.base,
            fonts: path.posix.dirname(fonts.base),
          }),
        },
      };
    },
    configureServer(server) {
      for (const { dir, base } of mounts()) {
        server.middlewares.use(base, sirv(dir, { dev: true }));
      }
    },
    async writeBundle({ dir: outDir }) {
      if (this.environment.name !== "client" || !outDir || !mathjax || !fonts) return;
      // The client build's output dir is the web root
      const target = (base: string) => path.join(outDir, base);

      // Only the browser bundle we load and what it lazy-loads, not the node entries or the other bundles
      await cp(mathjax.dir, target(mathjax.base), {
        recursive: true,
        filter: (src) => {
          const rel = path.relative(mathjax!.dir, src);
          return !rel || rel.includes(path.sep) || /^(mml-chtml\.js|LICENSE|a11y|input|output|sre|ui)$/.test(rel);
        },
      });
      await cp(fonts.dir, target(fonts.base), {
        recursive: true,
        filter: (src) => {
          const rel = path.relative(fonts!.dir, src);
          return !rel || rel === "chtml.js" || rel === "chtml" || rel.startsWith(`chtml${path.sep}`);
        },
      });
    },
  };
};

export const ndlaSentryPlugin = (componentName: string) => {
  const componentVersion = process.env.COMPONENT_VERSION ?? "SNAPSHOT";
  return sentryVitePlugin({
    authToken: process.env.SENTRY_AUTH_TOKEN,
    org: process.env.SENTRY_ORG ?? "ndlano",
    project: process.env.SENTRY_PROJECT ?? componentName,
    release: {
      name: `${componentName}@${componentVersion}`,
    },
    url: "https://sentry.io/",
    telemetry: false,
    bundleSizeOptimizations: {
      excludeDebugStatements: true,
      excludeReplayIframe: true,
      excludeReplayShadowDom: true,
      excludeReplayWorker: true,
      excludeTracing: true,
    },
  });
};
