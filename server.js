const express = require("express");
const http = require("http");
const https = require("https");
const path = require("path");
const fs = require("fs");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.static("."));

app.use((req, res, next) => {
  if (req.path.startsWith("/api/")) {
    return next();
  }
  res.setHeader("Cache-Control", "no-cache");
  next();
});

app.get("/api/fapi/v1/exchangeInfo", async (req, res) => {
  await proxyToBinance("https://fapi.binance.com/fapi/v1/exchangeInfo", req, res);
});

app.get("/api/fapi/v1/klines", async (req, res) => {
  const qs = new URLSearchParams(req.query).toString();
  await proxyToBinance(`https://fapi.binance.com/fapi/v1/klines?${qs}`, req, res);
});

async function proxyToBinance(targetUrl, req, res) {
  try {
    const u = new URL(targetUrl);
    const options = {
      hostname: u.hostname,
      path: u.pathname + u.search,
      method: "GET",
      headers: {
        Accept: "application/json",
      },
    };

    const mod = u.protocol === "https:" ? https : http;

    await new Promise((resolve, reject) => {
      const proxyReq = mod.request(options, (proxyRes) => {
        res.writeHead(proxyRes.statusCode, {
          "Content-Type": "application/json",
          "Access-Control-Allow-Origin": "*",
        });
        proxyRes.pipe(res, { end: true });
        resolve();
      });
      proxyReq.on("error", reject);
      proxyReq.end();
    });
  } catch (err) {
    console.error("Proxy error:", err.message);
    if (!res.headersSent) {
      res.status(502).json({ error: "Binance proxy failed" });
    }
  }
}

app.use((req, res) => {
  if (req.path === "/" || req.path === "/index.html") {
    return res.sendFile(path.join(__dirname, "index.html"));
  }
  res.status(404).send("Not found");
});

app.listen(PORT, () => {
  console.log(`Scanner server running on http://localhost:${PORT}`);
});
