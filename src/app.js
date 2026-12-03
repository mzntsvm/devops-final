const express = require('express');
const client = require('prom-client');

const register = new client.Registry();
client.collectDefaultMetrics({ register });

const httpRequestsTotal = new client.Counter({
  name: 'http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'route', 'status'],
  registers: [register],
});

const app = express();

// Счётчик запросов: считаем после отправки ответа
app.use((req, res, next) => {
  res.on('finish', () => {
    const route = req.route ? req.route.path : 'unmatched';
    httpRequestsTotal.inc({ method: req.method, route, status: res.statusCode });
  });
  next();
});

app.get('/', (req, res) => {
  res.type('text/plain').send('DevOps Final Project');
});

app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});

module.exports = app;
