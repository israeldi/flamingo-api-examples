const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { once } = require('node:events');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { Collection } = require('postman-collection');
const { Runner } = require('postman-runtime');

const repo = path.resolve(__dirname, '../..');
const read = name => fs.readFileSync(path.join(repo, name));
const readJSON = name => JSON.parse(read(name));
const sha256 = data => createHash('sha256').update(data).digest('hex');

function verifyArtifact(artifact) {
  const decoded = Buffer.from(artifact.base64, 'base64');
  assert.equal(decoded.toString('base64'), artifact.base64, 'Malformed base64');
  const result = { file: artifact.file, bytes: decoded.length, sha256: sha256(decoded) };
  assert.equal(result.bytes, artifact.expectedBytes, 'Byte count mismatch');
  assert.equal(result.sha256, artifact.expectedSha, 'SHA-256 mismatch');
  assert.deepEqual(decoded, read(artifact.file), 'Decoded bytes differ from the published artifact');
  return result;
}

function replay(definition, url, inputFile) {
  const copy = structuredClone(definition);
  assert.equal(copy.auth.type, 'apikey');
  assert.equal(copy.variable.find(variable => variable.key === 'rapidapi_key').value, '');
  assert.equal(copy.event, undefined);
  const [item] = copy.item;
  assert.equal(copy.item.length, 1);
  assert.equal(item.request.auth, undefined);
  assert.deepEqual(item.event.map(event => event.listen), ['test']);
  copy.auth = { type: 'noauth' };
  copy.variable = [];
  item.request.url = url;
  item.request.header = item.request.header.filter(header => header.key.toLowerCase() !== 'x-rapidapi-host');
  if (inputFile) {
    assert.equal(item.request.body.file.src, null);
    item.request.body.file.src = path.join(repo, inputFile);
  }
  return new Promise((resolve, reject) => {
    const tests = [];
    new Runner().run(new Collection(copy), {
      fileResolver: fs,
      ignoreProxyEnvironmentVariables: true,
      requester: { followRedirects: false, disableCookies: true },
      timeout: { request: 5000, global: 15000 },
    }, (error, execution) => {
      if (error) {
        reject(error);
        return;
      }
      execution.start({
        assertion(_cursor, results) {
          for (const result of results) {
            tests.push({ name: result.name, passed: result.passed === true });
          }
        },
        request(error) { if (error) reject(error); },
        script(error) { if (error) reject(error); },
        done(error) { if (error) reject(error); else resolve(tests); },
      });
    });
  });
}

async function replayResponse({ definition, target, inputFile, expectedBody, expectedType }, body) {
  let requestCount = 0;
  let received;
  const server = http.createServer(async (incoming, outgoing) => {
    requestCount += 1;
    const chunks = [];
    for await (const chunk of incoming) chunks.push(chunk);
    received = { method: incoming.method, url: incoming.url, headers: incoming.headers, body: Buffer.concat(chunks) };
    outgoing.writeHead(200, { 'Content-Type': 'application/json' });
    outgoing.end(JSON.stringify(body));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const requestPath = target.pathname + target.search;
  try {
    const tests = await replay(definition, `http://127.0.0.1:${server.address().port}${requestPath}`, inputFile);
    assert.equal(requestCount, 1);
    assert.equal(received.method, 'POST');
    assert.equal(received.url, requestPath);
    assert.equal(received.headers['content-type'], expectedType);
    assert.equal(received.headers['x-rapidapi-key'], undefined);
    assert.equal(received.headers['x-rapidapi-host'], undefined);
    assert.equal(received.headers.authorization, undefined);
    assert.deepEqual(received.body, expectedBody);
    return tests;
  } finally {
    server.closeAllConnections();
    server.close();
  }
}

async function checkAccessFixture() {
  const api = 'access-file-extractor';
  const collectionBytes = read(`postman/${api}.postman_collection.json`);
  const collectionSha256 = sha256(collectionBytes);
  assert.equal(collectionSha256, '7bbcf3504894a5e31df9d3c56ff49f55a0994c28aa1a61f9cc077fed50f21e0b');
  const definition = JSON.parse(collectionBytes);
  const [{ request }] = definition.item;
  const target = new URL(request.url);
  assert.equal(target.href, 'https://access-file-extractor.p.rapidapi.com/v1/extract?format=json');
  const inputFile = 'sample-access.accdb';
  const expectedBody = read(inputFile);
  const inputSha256 = sha256(expectedBody);
  assert.equal(inputSha256, 'c90a11f3f3a7763b44bb75a00ec9527d41e6937a3678ae7c600f4100ffa541a6');
  const expectedType = request.header.find(header => header.key === 'Content-Type').value;
  const responseFile = 'access-export-formats/synthetic-typed-export.json';
  const responseBytes = read(responseFile);
  const modeledResponseSha256 = sha256(responseBytes);
  assert.equal(modeledResponseSha256, '4cf02df0c7321ebc7269f898a2037c00aa1430aee84f767f1172c6e780d9be0a');
  const response = JSON.parse(responseBytes);
  const narrower = structuredClone(response);
  narrower.tables[0].rows[0].pop();
  const assertionNames = ['HTTP 200 with JSON', 'Complete typed-table export agrees with its manifest'];
  const cases = [];
  for (const [name, body, expected] of [
    ['modeled typed-JSON export', response, [true, true]],
    ['row shorter than its column manifest', narrower, [true, false]],
  ]) {
    const tests = await replayResponse({ definition, target, inputFile, expectedBody, expectedType }, body);
    assert.deepEqual(tests.map(test => test.name), assertionNames);
    assert.deepEqual(tests.map(test => test.passed), expected);
    cases.push({ name, tests });
  }
  return {
    api, collectionSha256, cases, inputFile, inputSha256, responseFile, modeledResponseSha256,
    scope: 'The modeled export is an independent fixture. This replay does not extract the uploaded ACCDB.',
  };
}

async function checkFixture(fixture) {
  const collectionPath = `postman/${fixture.api}.postman_collection.json`;
  const collectionBytes = read(collectionPath);
  assert.equal(sha256(collectionBytes), fixture.collectionSha, 'Collection revision changed');
  const definition = JSON.parse(collectionBytes);
  const [request] = definition.item;
  const target = new URL(request.request.url);
  assert.equal(target.origin, `https://${fixture.api}.p.rapidapi.com`);
  if (fixture.requestBody) {
    assert.equal(request.request.body.mode, 'raw');
    request.request.body.raw = JSON.stringify(fixture.requestBody);
  }
  const expectedBody = fixture.inputFile ? read(fixture.inputFile) : Buffer.from(request.request.body.raw, 'utf8');
  const expectedType = request.request.header.find(header => header.key === 'Content-Type').value;
  const boundSourceArtifacts = fixture.sources(expectedBody).map(verifyArtifact);
  const expectedAssertions = fixture.assertions ?? ['HTTP 200 with JSON', 'Expected fixture result and output byte lengths'];
  const outcomes = fixture.outcomes ?? [[true, true], [true, false], [true, true]];
  const scenarios = [
    ['recorded result', fixture.response, outcomes[0]],
    ['changed finding', fixture.changedFinding, outcomes[1]],
    ['changed bytes at the same length', fixture.changedBytes, outcomes[2]],
  ];
  const cases = [];
  for (const [name, body, expected] of scenarios) {
    const tests = await replayResponse({
      definition, target, inputFile: fixture.inputFile, expectedBody, expectedType,
    }, body);
    assert.deepEqual(tests.map(test => test.name), expectedAssertions);
    assert.deepEqual(tests.map(test => test.passed), expected);
    cases.push({ name, tests });
  }
  const decodedArtifacts = fixture.artifacts(fixture.response).map(verifyArtifact);
  const [changed, ...unchanged] = fixture.artifacts(fixture.changedBytes);
  assert.throws(() => verifyArtifact(changed), /SHA-256 mismatch/);
  unchanged.forEach(verifyArtifact);
  return { api: fixture.api, collectionSha256: fixture.collectionSha, cases, boundSourceArtifacts, decodedArtifacts,
    sameLengthChangeDetectedBySha256: true };
}

function changeByte(base64) {
  const bytes = Buffer.from(base64, 'base64');
  bytes[bytes.length - 1] ^= 1;
  return bytes.toString('base64');
}

async function main() {
  const workbookFile = 'calcreceipt/demo/calculated.xlsx';
  const calc = {
    report: readJSON('calcreceipt/demo/report.json'),
    workbook_base64: read(workbookFile).toString('base64'),
  };
  const archive = readJSON('archiveproof/demo/receipt.json');
  const archiveChanged = structuredClone(archive);
  archiveChanged.documents.before.raw_report.base64 = changeByte(archive.documents.before.raw_report.base64);
  const creativepackDirectory = 'postman/verify-receipts/fixtures/creativepack';
  const creativepackInput = `${creativepackDirectory}/sample-creative.zip`;
  const creativepackOutput = `${creativepackDirectory}/optimized-example.zip`;
  const creativepackResponsePath = `${creativepackDirectory}/optimize-response.json`;
  const creativepackResponseBytes = read(creativepackResponsePath);
  const creativepackProvenance = readJSON(`${creativepackDirectory}/provenance.json`);
  assert.equal(sha256(creativepackResponseBytes), creativepackProvenance.response_sha256);
  const creativepack = JSON.parse(creativepackResponseBytes);
  assert.equal(creativepack.report.input_sha256, creativepackProvenance.sample_sha256);
  assert.equal(creativepack.report.output_sha256, creativepackProvenance.output_sha256);

  const fixtures = [
    {
      api: 'calcreceipt', inputFile: 'calcreceipt/sample.xlsx',
      collectionSha: 'acccd0f808196d94beded263c4fb93ad893ceb4b528cf56bea24316d1822be52',
      response: calc,
      changedFinding: { ...calc, report: { ...calc.report, changed_cache_count: 9 } },
      changedBytes: { ...calc, workbook_base64: changeByte(calc.workbook_base64) },
      sources: body => [{ file: 'calcreceipt/sample.xlsx', base64: body.toString('base64'),
        expectedBytes: calc.report.input_bytes, expectedSha: calc.report.input_sha256 }],
      artifacts: body => [{ file: workbookFile, base64: body.workbook_base64,
        expectedBytes: body.report.output_bytes, expectedSha: body.report.output_sha256 }],
    },
    {
      api: 'archiveproof',
      collectionSha: 'ed502b060e98adcc3e0b6a8dc5e30a7c361d4310cdd2707fb10250ea02b541ee',
      response: archive,
      changedFinding: { ...archive, comparison: { ...archive.comparison, added_rules: 0 } },
      changedBytes: archiveChanged,
      sources: body => {
        const request = JSON.parse(body);
        return ['before', 'after'].map(name => ({
          file: `archiveproof/archive-${name}.pdf`, base64: request[`${name}_base64`],
          expectedBytes: archive.documents[name].input_bytes, expectedSha: archive.documents[name].input_sha256,
        }));
      },
      artifacts: body => ['before', 'after'].map(name => {
        const report = body.documents[name].raw_report;
        return { file: `archiveproof/demo/${name}-verapdf.xml`, base64: report.base64,
          expectedBytes: report.bytes, expectedSha: report.sha256 };
      }),
    },
    {
      api: 'creativepack',
      collectionSha: '336b1ac75324568ce0889093dada9eabc2aa0828b0f0ec241533770b5e2bab29',
      requestBody: {
        archive_base64: read(creativepackInput).toString('base64'),
        budget_bytes: creativepackProvenance.request_budget_bytes,
        mode: creativepackProvenance.request_mode,
      },
      assertions: ['HTTP 200 with JSON', 'Archive and budget report agree', 'Decoded archive SHA-256 matches the report'],
      outcomes: [[true, true, true], [true, false, true], [true, true, false]],
      response: creativepack,
      changedFinding: { ...creativepack, report: { ...creativepack.report, status: 'over_budget' } },
      changedBytes: { ...creativepack, archive_base64: changeByte(creativepack.archive_base64) },
      sources: body => [{ file: creativepackInput, base64: JSON.parse(body).archive_base64,
        expectedBytes: creativepack.report.input_bytes, expectedSha: creativepack.report.input_sha256 }],
      artifacts: body => [{ file: creativepackOutput, base64: body.archive_base64,
        expectedBytes: body.report.output_bytes, expectedSha: body.report.output_sha256 }],
    },
  ];
  const results = [await checkAccessFixture()];
  for (const fixture of fixtures) {
    results.push(await checkFixture(fixture));
  }
  console.log(JSON.stringify({
    node: process.version, postmanRuntime: require('postman-runtime/package.json').version,
    postmanCollection: require('postman-collection/package.json').version,
    requestHost: '127.0.0.1', liveApiRequests: 0, results,
  }, null, 2));
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
