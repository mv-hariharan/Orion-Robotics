const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 3000;
const DATA_FILE = path.join(__dirname, 'submissions.json');

function ensureDataFile() {
  if (!fs.existsSync(DATA_FILE)) {
    fs.writeFileSync(DATA_FILE, '[]\n', 'utf8');
  }
}

function readSubmissions() {
  ensureDataFile();
  const raw = fs.readFileSync(DATA_FILE, 'utf8');
  try {
    return JSON.parse(raw);
  } catch (error) {
    return [];
  }
}

function writeSubmissions(entries) {
  ensureDataFile();
  fs.writeFileSync(DATA_FILE, JSON.stringify(entries, null, 2) + '\n', 'utf8');
}

function sendJson(res, statusCode, payload) {
  res.writeHead(statusCode, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(payload));
}

const server = http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/api/subscribe') {
    let body = '';
    req.on('data', (chunk) => {
      body += chunk;
    });
    req.on('end', () => {
      try {
        const payload = JSON.parse(body || '{}');
        if (!payload.name || !payload.email) {
          return sendJson(res, 400, { ok: false, error: 'Name and email are required.' });
        }

        const submissions = readSubmissions();
        submissions.push({
          ...payload,
          createdAt: new Date().toISOString()
        });
        writeSubmissions(submissions);
        return sendJson(res, 200, { ok: true, saved: true });
      } catch (error) {
        return sendJson(res, 400, { ok: false, error: 'Invalid JSON payload.' });
      }
    });
    return;
  }

  if (req.method === 'GET' && req.url === '/api/submissions') {
    return sendJson(res, 200, { ok: true, submissions: readSubmissions() });
  }

  res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify({ ok: false, error: 'Not found' }));
});

server.listen(PORT, () => {
  console.log(`ORION ROBOTICS signup server listening on http://127.0.0.1:${PORT}`);
  console.log(`Retrieve submissions at http://127.0.0.1:${PORT}/api/submissions`);
});
