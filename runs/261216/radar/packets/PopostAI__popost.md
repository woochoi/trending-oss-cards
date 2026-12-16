# PopostAI/popost
https://github.com/PopostAI/popost
설명: Remake viral videos and image posts with AI agents. Turn links from 10+ platforms, including TikTok, Instagram, and YouTube, into editable projects. 200+ templates and support for 20+ agents including
유형: Skill · 언어: HTML · 별 1269 · 라이선스 noassertion · 파일 2695개
보안 스캔: 스캔 실패 None ()
사용성 부족 항목: 허용형 라이선스

## 최상위 구조
.github, .gitignore, .node-version, AGENTS.md, CLAUDE.md, CONTRIBUTING.md, LICENSE, NOTICE, README.md, README.zh-CN.md, TODO.md, docs, eslint.config.mjs, package-lock.json, package.json, packages, plugin.json, scripts, skills

## README (앞 3500자)
<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://static.popost.ai/readme/brand/logo-horizontal-dark-0f45507673d3.svg"><img src="https://static.popost.ai/readme/brand/logo-horizontal-light-1d5f84bd6682.svg" alt="Popost" width="210"></picture></p>

<h1 align="center">Remake any viral social video or image post</h1>

<p align="center">The world’s first project that remakes both videos and image posts, built to recreate viral social content.</p>

<p align="center">Works with links from 10+ major social platforms worldwide, including Instagram, TikTok, YouTube, X, Threads, LinkedIn, Reddit, Lemon8, Xiaohongshu, Douyin, WeChat, Weibo, Bilibili, and Kuaishou</p>

<p align="center">Paste a social link to <strong>remake any viral video or image post</strong>.</p>

<p align="center"><strong>Your go-to open-source alternative to Higgsfield, Canva, and CapCut</strong><br>200+ ready-to-use viral content templates</p>

<p align="center"><strong><a href="#quick-start">Install the Skill</a> &nbsp;·&nbsp; <a href="#video-examples">Video remakes</a> &nbsp;·&nbsp; <a href="#carousel-examples">Carousel remakes</a> &nbsp;·&nbsp; <a href="https://popost.ai">Try the web app</a> &nbsp;·&nbsp; <a href="./README.zh-CN.md">简体中文</a></strong></p>

<p align="center">
  <a href="https://github.com/PopostAI/popost/stargazers"><img src="https://img.shields.io/github/stars/PopostAI/popost?style=flat-square&logo=github&label=Stars&color=facc15" alt="GitHub Stars" width="88" height="24"></a>
  <a href="https://www.npmjs.com/package/popost"><img src="https://img.shields.io/npm/v/popost?style=flat-square&logo=npm&label=npm" alt="npm version" width="116" height="24"></a>
  <a href="./package.json"><img src="https://img.shields.io/badge/Node.js-%5E20.19%20%7C%7C%20%3E%3D22.12-5FA04E?style=flat-square&logo=nodedotjs&logoColor=white" alt="Node.js ^20.19 or >=22.12" width="224" height="24"></a>
  <a href="./package.json"><img src="https://img.shields.io/badge/TypeScript-5.9-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript 5.9" width="136" height="24"></a>
  <a href="./skills/popost/templates/"><img src="https://img.shields.io/badge/Templates-200%2B-ef476f?style=flat-square" alt="200+ templates" width="127" height="24"></a>
  <a href="#supported-platforms"><img src="https://img.shields.io/badge/Platforms-10%2B-6d5bd0?style=flat-square" alt="Links from 10+ social platforms" width="96" height="24"></a>
  <a href="./skills/popost/SKILL.md"><img src="https://img.shields.io/badge/Remake-video%20%2B%20carousel-f25d6d?style=flat-square" alt="Video and carousel remakes" width="190" height="24"></a>
  <a href="https://deepwiki.com/PopostAI/popost"><img src="https://devin.ai/assets/askdeepwiki.png" alt="Ask DeepWiki" height="24"></a>
</p>

<p align="center">
  <a href="https://popost.ai"><img src="https://img.shields.io/badge/Visit%20Popost-E53170?style=for-the-badge&amp;logo=googlechrome&amp;logoColor=white" alt="Visit Popost"></a>
  <a href="https://x.com/Popostai"><img src="https://img.shields.io/badge/Follow%20%40PopostAI-000000?style=for-the-badge&amp;logo=x&amp;logoColor=white" alt="Follow Popost on X"></a>
</p>

<p align="center"><em>⭐ Help more people discover Popost and grow the community. <a href="https://github.com/PopostAI/popost"><strong>Star this repo!</strong></a></em></p>

<table align="center" width="67%">
<tr><th width="50%">10M-Follower Creator Tim</th><th width="50%">Remaking Tim: Which parts of this shot a

## 코드: scripts/showcase-video/host.ts (앞 60줄)
import { compilePage } from '../../skills/popost/src/video/compile/page';
import type { StudioComment, StudioVersion } from '../../skills/popost/src/video/preview/studio-data';
import { createSession, type Sample } from './session';

const nativeFetch = window.fetch.bind(window);
const folder = new URL('./', location.href);
const project = new URL('project/', folder);
const draftKey = 'popost-showcase:' + folder.pathname;
const lang = document.documentElement.lang === 'zh-CN' ? 'zh' : 'en';
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });
const unavailable = () => json({ ok: false, problems: [{
  level: 'error', at: '(demo)', message: lang === 'zh' ? '浏览器演示暂不支持此操作。' : 'This action is unavailable in the browser demo.',
}] }, 422);

function readDraft(): unknown {
  try { return JSON.parse(sessionStorage.getItem(draftKey) ?? 'null') ?? undefined; } catch { return undefined; }
}

// The same Studio uses these virtual URLs when it runs behind the local CLI server.
function mapProjectPath(input: string, base: string) {
  return input.startsWith('/project/') ? base + input.slice('/project/'.length) : input;
}

function start(sample: Sample) {
  const session = createSession(sample, lang, readDraft(), (source) => {
    try { sessionStorage.setItem(draftKey, JSON.stringify(source)); } catch { /* The active draft stays in memory. */ }
  });
  if (!session.state().resolved) throw new Error('Invalid showcase project');

  const versions: (StudioVersion & { source: unknown })[] = [];
  const comments: StudioComment[] = [];
  const hash = async () => Array.from(new Uint8Array(await crypto.subtle.digest(
    'SHA-256', new TextEncoder().encode(JSON.stringify(session.state().source)),
  )), (byte) => byte.toString(16).padStart(2, '0')).join('');

  async function read(path: string) {
    switch (path) {
      case '/api/state': return json(session.state());
      case '/api/source': return json(session.state().source);
      case '/api/schema': return nativeFetch(new URL('../schema.json', folder));
      case '/api/cloud/status': return json({ mode: 'off', configured: false });
      case '/api/export-options': return json({ premium: false, verified: false });
      case '/api/studio': return json({
        hash: await hash(), slots: session.slots(), comments,
        versions: versions.map(({ source: _source, ...version }) => version), lastExport: null,
      });
      default: return unavailable();
    }
  }
  async function edit(path: string, body: Record<string, unknown>) {
    switch (path) {
      case '/api/edit': return json(session.apply(body));
      case '/api/source': return json(session.replace(body.source, body.base));
      case '/api/undo': return json(session.travel(true));
      case '/api/redo': return json(session.travel(false));
      case '/api/studio/version':
        versions.unshift({ id: crypto.randomUUID(), created: Date.now(), name: String(body.name).slice(0, 100), source: session.state().source, hash: await hash() });
        break;
      case '/api/studio/restore': {

## 코드: scripts/showcase-video/prepare.ts (앞 60줄)
import { execFileSync } from 'node:child_process';
import { copyFile, mkdir, readFile, readdir, realpath, writeFile } from 'node:fs/promises';
import { dirname, join, relative, resolve as pathResolve } from 'node:path';
import { createNodeRuntime } from '../../skills/popost/src/node-runtime';
import { loadWords } from '../../skills/popost/src/video/compile/words';
import { probeFootage } from '../../skills/popost/src/video/compile/footage';
import { checkProject, readProjectFiles } from '../../skills/popost/src/video/project/check';
import { parseProject } from '../../skills/popost/src/video/project/schema';
import { editSchemas } from '../../skills/popost/src/video/preview/edit/routes';
import { shellHtml } from '../../skills/popost/src/video/preview/html';
import { resolve } from '../../skills/popost/src/video/timeline/resolve';

interface ShowcaseCase {
  id: string;
  project: string;
  video: string;
  titles: { en: string; zh: string };
  sceneAssets?: string[];
}

const writeJson = (file: string, value: unknown) => writeFile(file, JSON.stringify(value) + '\n');
const ffmpeg = (args: string[]) => execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-nostdin', '-y', ...args]);

export const prepare = async (output: string, cases: ShowcaseCase[]) => {
  const rt = createNodeRuntime('codex');
  await mkdir(output, { recursive: true });
  const shell = shellHtml(true);
  const inline = shell.indexOf('<script>');
  const shellEnd = shell.lastIndexOf('</script>');
  if (inline < 0 || shellEnd < inline) throw new Error('Studio shell script is missing');
  const csp = "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self' data:; connect-src 'self'; frame-src 'self'; base-uri 'self'; form-action 'none'";
  const demoStyle = '#studio-export-open,#studio-compare,.studio-side-body:has(input[type=file]) > .primary,.studio-side-body > input[type=file] + .studio-note{display:none!important}';
  const html = (locale: string) => shell.slice(0, inline)
    .replace('<head>', '<head><meta http-equiv="Content-Security-Policy" content="' + csp + '"><style>' + demoStyle + '</style>')
    .replace('lang="en"', 'lang="' + locale + '"')
    + '<script type="module" src="../host.js"></script>' + shell.slice(shellEnd + '</script>'.length);
  await writeFile(join(output, 'studio.js'), shell.slice(inline + '<script>'.length, shellEnd));
  await writeJson(join(output, 'schema.json'), editSchemas());

  for (const item of cases) {
    if (!/^case-\d{2}$/.test(item.id)) throw new Error('Invalid showcase case ID');
    const root = await realpath(item.project);
    const raw = JSON.parse(await readFile(join(root, 'video.json'), 'utf8'));
    // A public playback copy needs timeline data, not production notes.
    delete raw.note;
    const { project, problems } = parseProject(raw);
    if (!project || problems.some((problem) => problem.level === 'error')) {
      throw new Error(item.id + ': ' + JSON.stringify(problems));
    }
    const [files, footage, words] = await Promise.all([
      readProjectFiles(rt, project, root),
      probeFootage(rt, project, root),
      loadWords(rt, project, root),
    ]);
    const errors = checkProject(project, { files, footage: footage.info, words })
      .filter((problem) => problem.level === 'error');
    if (errors.length) throw new Error(item.id + ': ' + JSON.stringify(errors));
    if (Object.values(footage.native ?? {}).includes(false)) throw new Error(item.id + ' requires browser-compatible footage');

    const target = join(output, item.id);

## SKILL.md: skills/popost
---
name: popost
metadata:
  version: "4.6.28"
description: Reproduce reference videos with new content; create, reproduce and edit social image posts; save supported social links to My Inspirations. Use for video remakes, single-image posts, carousels, editable canvas/Studio projects and inspiration saving from TikTok, Instagram, X, Xiaohongshu, Douyin, YouTube, Threads, LinkedIn, Reddit, Bilibili, Lemon8, Kuaishou, WeChat or Weibo links, local media and written briefs. Retrieve only the source content supported by the selected link service.
---

# popost

Make the user's requested video or image post, edit an existing project, or save an inspiration. Deliver reviewed, editable work through the matching canvas or Studio. The user describes what to change; analyze the reference to determine how to reproduce it. A save-only request stays a save-only request.

`<skill>` is the directory containing this SKILL.md; bundled `assets/`, `templates/` and `references/` live there, not in the project directory `P`.

<!-- installed-profile -->

## Required execution route

When the user names Popost (including "popsot"), use Popost for the complete requested image/video workflow. Read [execution-contract.md](references/execution-contract.md) before production. A custom model replaces only the generation service; it does not replace Popost analysis, project, render, review or editable delivery. Never substitute an Agent-written FFmpeg/Pillow/HTML production pipeline because it seems cheaper, simpler or better suited to talking heads. FFmpeg used internally by Popost and protocol adapters are supported. Missing ordinary dependencies are preparation work to complete, not permission to change the route.

For all AI-generated videos, `narration` is native offscreen speech, never an automatic TTS choice. Put the exact script in `speech.lines` (`offscreen: true` on product inserts), keep one speaker id, reuse the accepted first take's native voice reference, and fill without `--speak`. After the speaking clips are made, run `popost video speech-check P` before the fill or build (priced first; it retries dropped connections itself; if it still fails, run it again, never skip it): captions and cuts follow the measured times, and the final render waits for them. A missing standalone music service does not disable native model music.

For every AI-generated video clip, the video model produces its speech, narration, music, ambience and effects by default. Follow the reference an

## 이슈 (전체 0개, 열린 bug 라벨 0개, 최근 8개)