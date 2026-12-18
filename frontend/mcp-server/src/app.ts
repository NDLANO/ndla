/**
 * Copyright (c) 2026-present, NDLA.
 *
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 *
 */

import { hostHeaderValidation, toNodeHandler } from "@modelcontextprotocol/node";
import { createMcpHandler } from "@modelcontextprotocol/server";
import {
  activeRequestsMiddleware,
  createFixedSpanNamingMiddleware,
  createLoggerContextMiddleware,
  createMetricsMiddleware,
  healthRouter,
} from "@ndla/shared/server";
import cors from "cors";
import express, { type ErrorRequestHandler, type RequestHandler } from "express";
import { rateLimit } from "express-rate-limit";
import { allowedHosts, rateLimitPerMinute, trustProxy } from "./config";
import { buildServer } from "./mcpServer";
import { logger } from "./utils/logger";
import { metricsRegistry } from "./utils/metrics";

const MCP_PATH = "/mcp";
const MAX_BODY_SIZE = "100kb";

const infoText = `This is NDLA's MCP server (Model Context Protocol). Add this URL as a remote MCP server / custom connector in your AI assistant (e.g. Claude, ChatGPT, Cursor or VS Code) to search and read NDLA's learning resources. No login is needed.`;

const jsonRpcError = (code: number, message: string) => ({ jsonrpc: "2.0", id: null, error: { code, message } });

const hostValidation = (): RequestHandler => {
  if (!allowedHosts.length) return (_req, _res, next) => next();
  const isAllowed = hostHeaderValidation(allowedHosts);
  return (req, res, next) => {
    if (isAllowed(req, res)) next();
  };
};

const rateLimiter = (): RequestHandler => {
  if (rateLimitPerMinute <= 0) return (_req, _res, next) => next();
  return rateLimit({
    windowMs: 60_000,
    limit: rateLimitPerMinute,
    standardHeaders: "draft-8",
    legacyHeaders: false,
    message: jsonRpcError(-32000, "Too many requests, slow down."),
  });
};

/** CloudFront caches responses that say nothing about caching, and its cache key leaves out `Accept`. */
const noStore: RequestHandler = (_req, res, next) => {
  res.set("Cache-Control", "no-store");
  next();
};

/** Browsers opening the URL get a short explanation instead of a protocol error. */
const browserInfo: RequestHandler = (req, res, next) => {
  if (req.method === "GET" && !req.headers.accept?.includes("text/event-stream")) {
    res.type("text/plain").send(infoText);
    return;
  }
  next();
};

/** The JSON-RPC errors the SDK answers the same rejections with. */
const rejections: Record<string, [code: number, message: string]> = {
  "entity.parse.failed": [-32700, "Parse error: the request body is not valid JSON"],
  "entity.too.large": [-32000, `Payload Too Large: the request body must not exceed ${MAX_BODY_SIZE}`],
};

/** Body-parser errors carry the status to answer with and a `type`, e.g. `entity.parse.failed`. */
const clientErrorOf = (error: unknown): { status: number; type: string | undefined } | undefined => {
  if (typeof error !== "object" || error === null) return undefined;
  const { status, type } = error as { status?: unknown; type?: unknown };
  if (typeof status !== "number" || status < 400 || status >= 500) return undefined;
  return { status, type: typeof type === "string" ? type : undefined };
};

/** Answers what fails before the MCP handler as JSON-RPC, and logs it without the body or the parser's message, since both may contain user-written text. */
const requestErrorHandler: ErrorRequestHandler = (error, _req, res, next) => {
  if (res.headersSent) return next(error);
  const clientError = clientErrorOf(error);
  if (!clientError) {
    logger.error("Request failed before reaching the MCP handler", {
      error: error instanceof Error ? { message: error.message, stack: error.stack } : String(error),
    });
    res.status(500).json(jsonRpcError(-32603, "Internal error"));
    return;
  }
  const { status, type } = clientError;
  logger.info(`Rejected request: ${type ?? status}`, { status });
  const [code, message] = (type && rejections[type]) || [-32600, "Invalid Request"];
  res.status(status).json(jsonRpcError(code, message));
};

export const createApp = () => {
  const mcpHandler = createMcpHandler(buildServer, {
    onerror: (error) => logger.warn(`MCP request error: ${error.message}`),
  });
  const handleMcpRequest = toNodeHandler(mcpHandler, {
    onerror: (error) => logger.error("MCP handler failed", { error: { message: error.message, stack: error.stack } }),
  });

  const app = express();
  if (trustProxy !== undefined) app.set("trust proxy", trustProxy);
  app.disable("x-powered-by");
  app.use(createMetricsMiddleware({ includeMethod: true, includePath: false, registry: metricsRegistry }));
  app.use(healthRouter);
  app.use(activeRequestsMiddleware);

  app.all(
    MCP_PATH,
    noStore,
    createFixedSpanNamingMiddleware(MCP_PATH),
    createLoggerContextMiddleware(),
    cors({ origin: "*", exposedHeaders: ["Mcp-Protocol-Version", "Mcp-Session-Id", "WWW-Authenticate"] }),
    hostValidation(),
    browserInfo,
    rateLimiter(),
    express.json({ limit: MAX_BODY_SIZE }),
    (req, res) => void handleMcpRequest(req, res, req.body),
  );
  app.use(requestErrorHandler);

  return { app, mcpHandler };
};
