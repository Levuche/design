#!/usr/bin/env node
/* global console, process */
/*
 * Finds hard words in the text people read, and says what to write instead.
 * The words are in words.json beside this file; SKILL.md explains both.
 *
 *   npm run words                     every hard word in this repo's text
 *   npm run words -- --base <commit>  fails on text that is new or changed
 *                                     since <commit> (GitHub runs this on
 *                                     every pull request)
 *   npm run words -- --all            fails on every hard word, old ones too
 *   npm run words -- draft.md         checks one file, such as a blog draft
 *
 * Each repo's words.config.json says which folders to read (`read`), which
 * parts people never see (`skip`) and which words one file may keep
 * (`allow`), each with a reason. It needs TypeScript from the repo to read
 * .ts and .tsx files, and nothing else.
 */
import { execFileSync } from 'node:child_process';
import {
  appendFileSync,
  existsSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  statSync,
} from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));

/* ------------------------------------------------------------------ */
/* The words                                                           */
/* ------------------------------------------------------------------ */

const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const tidy = (text) => text.replace(/\s+/g, ' ').trim();
// ’ and ' are the same letter to a reader.
const flat = (text) => tidy(text).replace(/[‘’]/g, "'");

/** One pattern for a word: whole words only, with a plural s. */
function pattern(find) {
  const word = flat(find);
  // CSV and DNS are found as written; other words in any case.
  const exact = /^[A-Z0-9]{2,}$/.test(word) || word === 'Atom';
  return new RegExp(
    `(?<![\\w@/.-])${escape(word)}(?:s|es)?(?![\\w-])`,
    exact ? 'g' : 'gi'
  );
}

export function readWords(path = join(HERE, 'words.json')) {
  return JSON.parse(readFileSync(path, 'utf8')).words.map((entry) => ({
    ...entry,
    labels: (entry.label ?? []).map((one) => flat(one).toLowerCase()),
    patterns: (entry.find ?? []).map((find) => [find, pattern(find)]),
  }));
}

/** Web and email addresses, and `code`, are not words to a reader. */
const plain = (text) =>
  flat(
    text
      .replace(/`[^`]*`/g, ' ')
      .replace(/\bhttps?:\/\/[^\s)]+/g, ' ')
      .replace(/\S+@\S+\.\w+/g, ' ')
  );

/** The hard words in one piece of text. */
export function hardWords(text, words) {
  const read = plain(text);
  const whole = read.replace(/[.:…]+$/, '').toLowerCase();
  const found = [];
  for (const entry of words) {
    if (entry.labels.includes(whole)) {
      found.push({ entry, said: tidy(text) });
      continue;
    }
    for (const [find, regex] of entry.patterns) {
      regex.lastIndex = 0;
      const hit = regex.exec(read);
      if (hit) {
        found.push({ entry, said: hit[0], find });
        break;
      }
    }
  }
  return found;
}

/* ------------------------------------------------------------------ */
/* The text people read, in each kind of file                          */
/* ------------------------------------------------------------------ */

/** Attributes that hold a setting, not words. */
const NOT_WORDS =
  /^(class(Name)?|href|id|key|type|name|role|src|srcSet|rel|target|method|action|variant|size|sizes|as|value|htmlFor|tone|kind|autoComplete|inputMode|pattern|accept|viewBox|d|fill|stroke\w*|data-.*|aria-(hidden|controls|current|labelledby|describedby|haspopup|expanded|live|modal|pressed|selected))$/;
/** Calls whose text goes to a log, a database or a comparison. */
const NOT_READ =
  /^(cn|clsx|cva|twMerge|require|fetch|console\.\w+|\w*[lL]og(ger)?(\.\w+)?|new (RegExp|URL|Error|Headers)|.*\.(prepare|exec|querySelector(All)?|closest|matches|startsWith|endsWith|includes|indexOf|split|replace|replaceAll|match|test|get|set|has|append|delete|getItem|setItem|removeItem|matchMedia|setHeader))$/;

/** Text a person could read, and not a class list, a query or a key. */
function looksRead(text) {
  const words = text.trim();
  if (!/[A-Za-z]{2}/.test(words)) return false;
  if (!/\s/.test(words) && !/^[A-Z]/.test(words)) return false;
  // CONSTANT_NAMES, SQL and HTTP headers.
  if (/^[A-Z][A-Z0-9]*_[A-Z0-9_]+$/.test(words)) return false;
  if (
    /\b(SELECT|INSERT INTO|DELETE FROM|WHERE|ORDER BY|CREATE TABLE|FORMAT JSON)\b/.test(
      words
    )
  )
    return false;
  if (/\b[a-z_]+ AS [a-z]\w*(,|$)/.test(words)) return false;
  if (/^[a-z-]+\/[a-z0-9.+-]+\s*;/.test(words)) return false;
  if (/^[A-Z][A-Za-z]*(-[A-Z][A-Za-z]*)+$/.test(words)) return false;
  // A list of CSS classes: most of its parts hold - : [ or /.
  const parts = words.split(/\s+/);
  const coded = parts.filter(
    (part) =>
      /^[a-z0-9@!*&[\]():/.,_%#>='"+-]+$/.test(part) && /[-:[_=]/.test(part)
  );
  return coded.length < Math.max(2, parts.length * 0.4);
}

/** Marks `words-ok: CSV` in a comment as fine for the next few lines. */
function okLines(source) {
  const ok = [];
  source.split('\n').forEach((line, index) => {
    const note = /words-ok:\s*([^.*]+)/.exec(line);
    if (note)
      ok.push({
        line: index + 1,
        words: note[1].split(',').map((one) => flat(one).toLowerCase()),
      });
  });
  return ok;
}

/** How many lines under a `words-ok` comment it covers. */
const OK_REACH = 4;

function fromCode(path, source, ts) {
  const file = ts.createSourceFile(
    path,
    source,
    ts.ScriptTarget.Latest,
    true,
    path.endsWith('x') ? ts.ScriptKind.TSX : ts.ScriptKind.TS
  );
  const out = [];
  const add = (node, text) => {
    const words = tidy(text);
    if (!words) return;
    const lead =
      node.getFullText().length - node.getFullText().trimStart().length;
    const at = ts.isJsxText(node)
      ? node.getFullStart() + lead
      : node.getStart();
    out.push({
      line: file.getLineAndCharacterOfPosition(at).line + 1,
      text: words,
    });
  };
  const unread = (node) => {
    const up = node.parent;
    if (
      ts.isImportDeclaration(up) ||
      ts.isExportDeclaration(up) ||
      ts.isLiteralTypeNode(up) ||
      ts.isElementAccessExpression(up) ||
      ts.isCaseClause(up) ||
      ts.isEnumMember(up)
    )
      return true;
    if (ts.isPropertyAssignment(up) && up.name === node) return true;
    if (
      ts.isBinaryExpression(up) &&
      /^[=!]==?$|^in$/.test(up.operatorToken.getText())
    )
      return true;
    for (let at = node; at && !ts.isSourceFile(at); at = at.parent) {
      if (ts.isJsxAttribute(at)) return NOT_WORDS.test(at.name.getText());
      if (ts.isThrowStatement(at) || ts.isBlock(at))
        return ts.isThrowStatement(at);
      if (ts.isCallExpression(at) && NOT_READ.test(at.expression.getText()))
        return true;
      if (
        ts.isNewExpression(at) &&
        NOT_READ.test(`new ${at.expression.getText()}`)
      )
        return true;
      if (
        ts.isPropertyAssignment(at) &&
        /^['"]?(class(Name)?|classes|style|sql|headers|selector)['"]?$/.test(
          at.name.getText()
        )
      )
        return true;
    }
    return false;
  };
  const visit = (node) => {
    if (ts.isJsxText(node)) add(node, node.text.replace(/&apos;/g, '’'));
    else if (
      ts.isStringLiteral(node) ||
      ts.isNoSubstitutionTemplateLiteral(node)
    ) {
      if (looksRead(node.text) && !unread(node)) add(node, node.text);
      return;
    } else if (ts.isTemplateExpression(node)) {
      const text =
        node.head.text +
        node.templateSpans.map((span) => `…${span.literal.text}`).join('');
      if (looksRead(text) && !unread(node)) add(node, text);
    }
    ts.forEachChild(node, visit);
  };
  visit(file);
  return out;
}

/** Markdown: one piece of text a line, without front matter and code. */
function fromMarkdown(source) {
  const out = [];
  let fence = false;
  let front = false;
  source.split('\n').forEach((line, index) => {
    if (line === '---' && (index === 0 || front)) {
      front = !front;
      return;
    }
    // An email's subject is read before anything else in it.
    const subject =
      front && /^(subject|preview|title|description): (.+)/.exec(line);
    if (front && !subject) return;
    if (/^\s*(```|~~~)/.test(line)) {
      fence = !fence;
      return;
    }
    if (fence || /^\s*<!--.*-->\s*$/.test(line)) return;
    const words = (subject ? subject[2] : line)
      .replace(/\]\([^)]*\)/g, ']')
      .replace(/\{\{[^}]*\}\}|\[(if [\w ]+|end)\]/g, ' ')
      .replace(/[*_#>|]/g, ' ');
    if (tidy(words)) out.push({ line: index + 1, text: tidy(words) });
  });
  return out;
}

/* ------------------------------------------------------------------ */
/* A repo                                                              */
/* ------------------------------------------------------------------ */

const READS = /\.(tsx?|mdx?)$/;
const NEVER =
  /(^|\/)(node_modules|\.next|\.open-next|generated)\/|\.(test|spec|stories|d)\.\w+$/;

function files(root, folder) {
  const start = join(root, folder);
  if (!existsSync(start)) return [];
  if (statSync(start).isFile()) return [folder];
  return readdirSync(start, { withFileTypes: true, recursive: true })
    .filter((one) => one.isFile())
    .map((one) =>
      relative(root, join(one.parentPath ?? one.path, one.name))
        .split(sep)
        .join('/')
    )
    .filter((path) => READS.test(path) && !NEVER.test(path))
    .sort();
}

const under = (path, folder) =>
  path === folder || path.startsWith(`${folder}/`);

/** Every hard word in a repo's text. */
export function checkRepo(root, config, words, ts) {
  const skip = config.skip ?? [];
  const allow = config.allow ?? [];
  const found = [];
  for (const path of new Set(config.read.flatMap((one) => files(root, one)))) {
    if (skip.some((one) => under(path, one.path))) continue;
    const source = readFileSync(join(root, path), 'utf8');
    const code = /\.tsx?$/.test(path);
    const pieces = code ? fromCode(path, source, ts) : fromMarkdown(source);
    const ok = okLines(source);
    const kept = allow
      .filter((one) => under(path, one.path))
      .flatMap((one) => one.words.map((word) => word.toLowerCase()));
    const listed = (config.listOnly ?? []).some((one) => under(path, one.path));
    for (const { line, text } of pieces) {
      for (const { entry, said, find } of hardWords(text, words)) {
        const names = [said, find ?? said].map((one) =>
          flat(one).toLowerCase()
        );
        const fine = (list) => list.some((one) => names.includes(one));
        if (fine(kept)) continue;
        if (
          ok.some(
            (one) =>
              line >= one.line && line <= one.line + OK_REACH && fine(one.words)
          )
        )
          continue;
        found.push({
          path,
          line,
          text,
          said,
          entry,
          level: listed ? 'note' : entry.level,
        });
      }
    }
  }
  return found;
}

/** What's in `now` and wasn't in `before`: the same words in the same text. */
export function newOnes(now, before) {
  const key = (one) => `${one.entry.word}\n${one.text}`;
  const left = new Map();
  for (const one of before) left.set(key(one), (left.get(key(one)) ?? 0) + 1);
  return now.filter((one) => {
    const count = left.get(key(one)) ?? 0;
    if (count) left.set(key(one), count - 1);
    return !count;
  });
}

/* ------------------------------------------------------------------ */
/* Running it                                                          */
/* ------------------------------------------------------------------ */

const short = (text) => (text.length > 140 ? `${text.slice(0, 137)}…` : text);

const advice = ({ said, text, entry }) =>
  `“${short(text)}” says “${said}”. Say: ${entry.say}. Like this: “${entry.after}”`;

function github(one) {
  const safe = (text) => text.replace(/%/g, '%25').replace(/\r?\n/g, '%0A');
  const kind = one.level === 'fail' ? 'error' : 'notice';
  return `::${kind} file=${one.path},line=${one.line},title=Hard word::${safe(advice(one))}`;
}

function summary(title, list) {
  const cell = (text) =>
    short(text).replace(/\|/g, '\\|').replace(/</g, '&lt;');
  return [
    `### ${title}`,
    '',
    '| Where | Now | Say | For example |',
    '| --- | --- | --- | --- |',
    ...list
      .slice(0, 100)
      .map(
        (one) =>
          `| ${one.path}:${one.line} | ${cell(one.text)} | ${cell(one.entry.say)} | ${cell(one.entry.after)} |`
      ),
    ...(list.length > 100 ? ['', `And ${list.length - 100} more.`] : []),
    '',
  ].join('\n');
}

function atCommit(root, commit, config, words, ts) {
  const folder = mkdtempSync(join(tmpdir(), 'words-'));
  const git = (args, options = {}) =>
    execFileSync('git', args, { cwd: root, maxBuffer: 1 << 30, ...options });
  try {
    const there = config.read.filter(
      (one) =>
        git(['ls-tree', '--name-only', commit, one]).toString().trim() !== ''
    );
    if (there.length) {
      const tar = git(['archive', commit, ...there]);
      execFileSync('tar', ['-x', '-C', folder], { input: tar });
    }
    return checkRepo(folder, config, words, ts);
  } finally {
    rmSync(folder, { recursive: true, force: true });
  }
}

function main(args) {
  const root = process.cwd();
  const words = readWords();
  const named = args.filter(
    (one, at) => !one.startsWith('--') && args[at - 1] !== '--base'
  );
  const base = args.includes('--base')
    ? args[args.indexOf('--base') + 1]
    : undefined;
  if (args.includes('--base') && !base)
    throw new Error('--base needs a commit.');
  const settings = join(root, 'words.config.json');
  const config = existsSync(settings)
    ? JSON.parse(readFileSync(settings, 'utf8'))
    : {};
  if (named.length) {
    config.read = named.map((one) =>
      relative(root, resolve(one)).split(sep).join('/')
    );
    config.skip = [];
    for (const one of config.read)
      if (!existsSync(join(root, one)))
        throw new Error(`There’s no file ${one}.`);
  }
  if (!config.read?.length)
    throw new Error('words.config.json names no folders to read.');
  let ts;
  try {
    ts = createRequire(join(root, 'package.json'))('typescript');
  } catch {
    if (
      config.read.some((one) =>
        files(root, one).some((path) => /\.tsx?$/.test(path))
      )
    )
      throw new Error('TypeScript isn’t installed here. Run npm ci first.');
  }

  const all = checkRepo(root, config, words, ts);
  const strict =
    args.includes('--all') || config.old === 'fail' || named.length > 0;
  const fresh =
    base && !strict
      ? newOnes(all, atCommit(root, base, config, words, ts))
      : all;
  const bad = base || strict ? fresh.filter((one) => one.level === 'fail') : [];
  const rest = fresh.filter((one) => !bad.includes(one));

  const onGitHub = process.env.GITHUB_ACTIONS === 'true';
  for (const one of [...bad, ...rest])
    console.log(
      onGitHub ? github(one) : `${one.path}:${one.line}\n  ${advice(one)}`
    );
  const old = all.length - fresh.length;
  const lines = [
    bad.length
      ? `${bad.length} hard ${bad.length === 1 ? 'word' : 'words'} to change before this can be merged.`
      : base || strict
        ? 'No hard words to change.'
        : `${all.length} hard words in all.`,
    ...(rest.length && bad.length + rest.length && (base || strict)
      ? [`${rest.length} more to look at. They don’t stop the merge.`]
      : []),
    ...(old
      ? [`${old} older ones are still in this repo: npm run words lists them.`]
      : []),
    ...(bad.length
      ? [
          'If a word has to stay, because people must match it on another company’s screen, say so in a comment above it: words-ok: CNAME. The reason.',
        ]
      : []),
  ];
  console.log(`\n${lines.join('\n')}`);
  if (process.env.GITHUB_STEP_SUMMARY) {
    appendFileSync(
      process.env.GITHUB_STEP_SUMMARY,
      [
        '## Everyday words',
        '',
        ...lines.flatMap((one) => [one, '']),
        ...(bad.length ? [summary('Change these', bad)] : []),
        ...(rest.length ? [summary('Worth a look', rest)] : []),
      ].join('\n')
    );
  }
  return bad.length ? 1 : 0;
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(resolve(process.argv[1])).href
) {
  try {
    process.exitCode = main(process.argv.slice(2));
  } catch (error) {
    console.error(`The words weren’t checked: ${error.message}`);
    process.exitCode = 2;
  }
}
