/* global process */
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { checkRepo, hardWords, newOnes, readWords } from './check.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const words = readWords();
const ts = createRequire(join(process.cwd(), 'package.json'))('typescript');

/** A throwaway repo with these files. */
function repo(files, config = { read: ['src'] }) {
  const root = mkdtempSync(join(tmpdir(), 'words-test-'));
  const all = { 'words.config.json': JSON.stringify(config), ...files };
  for (const [path, text] of Object.entries(all)) {
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), text);
  }
  return root;
}
const check = (files, config = { read: ['src'] }) =>
  checkRepo(repo(files, config), config, words, ts).map(
    (one) => `${one.line} ${one.said}`
  );

test('every word has all it needs, and its own examples agree', () => {
  for (const entry of words) {
    for (const field of ['word', 'level', 'say', 'why', 'before', 'after'])
      assert.ok(entry[field], `${entry.word} has no ${field}`);
    assert.ok(['fail', 'note'].includes(entry.level), entry.word);
    const inBefore = hardWords(entry.before, words).map(
      (one) => one.entry.word
    );
    assert.ok(inBefore.includes(entry.word), `“${entry.before}” isn’t caught`);
    const stops = hardWords(entry.after, words).filter(
      (one) => one.entry.level === 'fail'
    );
    assert.deepEqual(
      stops.map((one) => one.said),
      [],
      `“${entry.after}”`
    );
  }
});

test('the skill lists every word', () => {
  const skill = readFileSync(join(HERE, 'SKILL.md'), 'utf8').replace(
    / +/g,
    ' '
  );
  for (const { word, say, before, after } of words)
    assert.ok(
      skill.includes(`| ${word} | ${say} | ${before} | ${after} |`),
      word
    );
});

test('it reads the words on a screen', () => {
  const found = check({
    'src/a.tsx': [
      'export const A = () => (',
      '  <section className="api csv-x">',
      '    <button aria-label="Get the CSV">Download CSV</button>',
      '    <p>',
      '      Send answers to a webhook.',
      '    </p>',
      '  </section>',
      ');',
      'export const words = { title: `Add ${1} CNAME record` };',
    ].join('\n'),
  });
  assert.deepEqual(found, ['3 CSV', '3 CSV', '5 webhook', '9 CNAME']);
});

test('it leaves alone what people don’t read', () => {
  const found = check({
    'src/a.ts': [
      '// Download CSV',
      "import x from './Some CSV';",
      "console.log('The API answered');",
      "throw new Error('The webhook failed');",
      "const sql = 'SELECT webhook FROM forms';",
      "if (x === 'The CSV') x.get('An API');",
      "const link = 'See https://example.com/api/CSV and me@api.com';",
      "export type T = 'The CSV';",
    ].join('\n'),
    'src/a.test.ts': "const t = 'Download CSV';",
  });
  assert.deepEqual(found, []);
});

test('it reads guides and emails, not their code or links', () => {
  const found = check({
    'src/guide.md': [
      '---',
      'subject: Your quota is full',
      'appVersion: API',
      '---',
      'See [the guide](https://x.com/API) and `utm_source`.',
      '```',
      'CSV',
      '```',
      'Download a CSV.',
    ].join('\n'),
  });
  assert.deepEqual(found, ['2 quota', '9 CSV']);
});

test('a name is only caught when it stands alone', () => {
  const said = (text) => hardWords(text, words).map((one) => one.entry.word);
  assert.equal(said('Selling').length, 1);
  assert.deepEqual(said('Start selling'), []);
  assert.deepEqual(said('Your page handles payments'), []);
  assert.deepEqual(said('A medium pizza'), []);
  assert.deepEqual(said('She takes commissions for portraits'), []);
});

test('a word can stay with a reason', () => {
  const code = (note) => ({
    'src/a.tsx': `export const A = [\n  ${note}\n  'Add the CNAME record',\n];\n`,
  });
  assert.deepEqual(
    check(code('// words-ok: CNAME. They match it on another screen.')),
    []
  );
  assert.deepEqual(check(code('// words-ok: CSV. The wrong word.')), [
    '3 CNAME',
  ]);
  const file = { 'src/a.ts': "export const a = 'Add the CNAME';" };
  const allow = [{ path: 'src/a.ts', words: ['CNAME'], why: 'x' }];
  assert.deepEqual(check(file, { read: ['src'], allow }), []);
  assert.deepEqual(
    check(file, { read: ['src'], skip: [{ path: 'src/a.ts' }] }),
    []
  );
  assert.deepEqual(check(file, { read: ['src'], skip: [{ path: 'src/a' }] }), [
    '1 CNAME',
  ]);
});

test('only new text counts, wherever old text moved', () => {
  const at = (path, text) => ({ path, text, entry: { word: 'CSV' } });
  const old = [at('a', 'Download CSV'), at('a', 'A CSV')];
  assert.deepEqual(newOnes([at('b', 'Download CSV')], old), []);
  assert.equal(
    newOnes([at('b', 'Download CSV'), at('c', 'Download CSV')], old).length,
    1
  );
  assert.equal(newOnes([at('a', 'Download a CSV')], old).length, 1);
});

test('a pull request fails until the word is changed', () => {
  const root = repo({ 'src/a.ts': "export const a = 'Download CSV';\n" });
  const git = (...args) =>
    execFileSync('git', args, { cwd: root, stdio: 'pipe' }).toString().trim();
  const commit = () => {
    git('add', '-A');
    git(
      '-c',
      'user.name=t',
      '-c',
      'user.email=t@example.com',
      'commit',
      '-qm',
      'x'
    );
  };
  mkdirSync(join(root, 'node_modules'));
  writeFileSync(
    join(root, 'node_modules', 'typescript.js'),
    `module.exports = require(${JSON.stringify(createRequire(join(process.cwd(), 'package.json')).resolve('typescript'))});`
  );
  writeFileSync(join(root, '.gitignore'), 'node_modules\n');
  git('init', '-q');
  commit();
  const base = git('rev-parse', 'HEAD');
  const run = (...args) => {
    const done = spawnSync(
      process.execPath,
      [join(HERE, 'check.mjs'), ...args],
      {
        cwd: root,
        encoding: 'utf8',
        env: {
          ...process.env,
          GITHUB_ACTIONS: 'true',
          GITHUB_STEP_SUMMARY: '',
        },
      }
    );
    return { code: done.status, out: done.stdout + done.stderr };
  };
  assert.equal(run('--base', base).code, 0, 'old text doesn’t stop it');
  assert.equal(run('--all').code, 1);
  assert.equal(run().code, 0, 'a plain list never fails');

  writeFileSync(
    join(root, 'src/b.ts'),
    "\nexport const b = 'Add the DNS record';\n"
  );
  const bad = run('--base', base);
  assert.equal(bad.code, 1);
  assert.match(bad.out, /::error file=src\/b\.ts,line=2,title=Hard word::/);
  assert.match(bad.out, /Say: your domain’s settings/);

  writeFileSync(
    join(root, 'src/b.ts'),
    "\nexport const b = 'Add it in your domain’s settings';\n"
  );
  assert.equal(run('--base', base).code, 0);
  assert.equal(
    run('--base', 'nothing').code,
    2,
    'a check that can’t run isn’t a pass'
  );
});
