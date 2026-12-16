# yetone/magpie
https://github.com/yetone/magpie
설명: Pool every plan you pay for — Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code and more — and use them in any agent: Claude Code, Codex, Claude Desktop… When one runs out, the next takes over.
유형: Skill · 언어: Go · 별 49196 · 라이선스 mit · 파일 14558개
보안 스캔: SAFE 13 (Excessive Agency×2, Data Exfiltration×1)
사용성 부족 항목: 이슈 과부하 아님

## 최상위 구조
.agents, .dockerignore, .gitattributes, .github, .gitignore, AGENTS.md, CLAUDE.md, Dockerfile, LESSONS.md, LICENSE, Makefile, README.md, README.zh-CN.md, THIRD_PARTY_NOTICES, build, docs, go.mod, go.sum, internal, lazyre_test.go, lean_test.go, main.go, main_test.go, native, plugins, site, third_party

## README (앞 3500자)
<div align="center">

<a href="https://usemagpie.ai"><img src="site/public/img/icon-256.png" width="112" alt="magpie"></a>

# magpie

### All your plans, one pool. Any agent.

**Claude Code on your ChatGPT Pro. Codex on your Claude Max. Claude Desktop on your GLM Coding Plan.**<br>
Add every plan you pay for once, and every agent can use all of them.<br>
No plan stays locked to the agent you bought it for, and when one runs out, the next takes over.

[![Release](https://img.shields.io/github/v/release/yetone/magpie-releases?label=release&color=111111)](https://github.com/yetone/magpie-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/yetone/magpie?style=flat&color=111111)](https://github.com/yetone/magpie/stargazers) [![Discord](https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white)](https://discord.gg/vGSnD3ZKQF) [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>
![macOS](https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white) ![Windows](https://img.shields.io/badge/Windows-0078D4?logo=windows&logoColor=white) ![Linux](https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black) ![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white) ![Termux](https://img.shields.io/badge/Termux-000000?logo=android&logoColor=white)

Thanks to [Kimi](https://usemagpie.ai/go/kimi/readme) for supporting magpie and the open source community.

<sub>Sponsors</sub>

<a href="https://usemagpie.ai/go/wandapi/readme"><picture><source media="(prefers-color-scheme: dark)" srcset="site/public/img/sponsor-wandapi-dark.svg"><img src="site/public/img/sponsor-wandapi.svg" width="200" height="50" alt="WandAPI"></picture></a>&emsp;&emsp;<a href="https://usemagpie.ai/go/aigocode/readme"><picture><source media="(prefers-color-scheme: dark)" srcset="site/public/img/sponsor-aigocode-readme-dark.png"><img src="site/public/img/sponsor-aigocode-readme.png" width="200" height="50" alt="AIGoCode"></picture></a><br>
<a href="https://usemagpie.ai/go/modelgo/readme"><picture><source media="(prefers-color-scheme: dark)" srcset="site/public/img/sponsor-modelgo-dark.svg"><img src="site/public/img/sponsor-modelgo.svg" width="200" height="50" alt="ModelGo"></picture></a>&emsp;&emsp;<a href="https://usemagpie.ai/go/x6ai/readme"><picture><source media="(prefers-color-scheme: dark)" srcset="site/public/img/sponsor-x6ai-dark.svg"><img src="site/public/img/sponsor-x6ai.svg" width="200" height="50" alt="x6.ai"></picture></a><br>
<a href="https://usemagpie.ai/go/ccodes/readme"><picture><source media="(prefers-color-scheme: dark)" srcset="site/public/img/sponsor-ccodes-dark.png"><img src="site/public/img/sponsor-ccodes.png" width="200" height="50" alt="Ccode-AI"></picture></a>

**[Website](https://usemagpie.ai)** &nbsp;·&nbsp; **[Download](https://usemagpie.ai/#get)** &nbsp;·&nbsp; **[Docs](https://usemagpie.ai/docs/start)** &nbsp;·&nbsp; **[Reference](docs/reference.md)** &nbsp;·&nbsp; **[Plugins](https://github.com/magpie-community/plugins)** &nbsp;·&nbsp; **[Discord](https://discord.gg/vGSnD3ZKQF)** &nbsp;·&nbsp; **English** · [简体中文](README.zh-CN.md)

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/public/img/agents-dark.png">
  <img src="site/public/img/agents-light.png" width="900" alt="magpie's Agents page: Claude Code on Kimi K3, Codex on DeepSeek V4 Pro, Gemini CLI on GLM-5.3, each picked from one list">
</picture>

</div>

<br>

## Is magpie 

## 코드: main.go (앞 60줄)
// magpie — one place to pick every agent's model. The commands live in
// internal/cli; this is only where the binary starts.
package main

import (
	_ "embed"

	"github.com/yetone/magpie/internal/cli"
	"github.com/yetone/magpie/internal/notices"
	// the built-in plugins, registered with the runtime (internal/pluginrt)
	_ "github.com/yetone/magpie/plugins/all"
)

// version is set at build time: -ldflags "-X main.version=…" (Makefile,
// Dockerfile, magpie-releases), so it stays in package main.
var version = "dev"

// the notices of what is compiled into every build (moejs's Intl data and
// code), carried by the binary itself, since most release assets are a
// bare binary
//
//go:embed THIRD_PARTY_NOTICES
var thirdParty string

func main() {
	notices.Text = thirdParty
	cli.Main(version)
}


## 코드: site/groups.js (앞 60줄)
// Shared routing groups (docs/subsystems/providers-accounts.md, "Routing
// groups"): a routing group a magpie user shared, served to anyone with its
// link, and listed in the gallery when its author chose to list it.
//
// What is shared is the text the Routing page's Copy as text gives (the
// app's provider.SharedGroup: {magpie: "routing-group", version, group}),
// with a title, a description and an author's name beside it. The group
// holds models by name, its rules and how it routes; never a key, an
// account or a provider's address, which the app leaves out before it
// sends, and which this side drops again if they come.
//
//   - POST /api/groups shares one: {title, description, author, public,
//     group}. It answers {id, url, token, version}; the token is given
//     this once, and kept here only hashed.
//   - PUT /api/groups/<id>, with Authorization: Bearer <token>, puts a new
//     version up in its place, at the same link.
//   - DELETE /api/groups/<id>, with the token (or the site's admin token,
//     SHARE_ADMIN, for a group reported), takes it down for good.
//   - GET /api/groups/<id> is one, with its users and likes; GET
//     /api/groups?sort=top|hot|liked|new&q=&page= the listed ones, a page
//     at a time: the most used this week, the most new users and likes
//     this week, the most liked, or the newest first;
//     GET /api/groups?ids=a,b the version of each of these, listed or not,
//     for the app to tell an imported group's author changed it.
//   - POST /api/groups/report {id, groups} is the app's daily report of
//     the shared groups it has imported and still has, under its random
//     install id, as Discover's (pluginstats.js): a group's users are the
//     ids that reported it in the last seven days.
//   - POST /api/groups/like {id, group, on, web} likes one, once an id, or
//     takes the like back. The app's like counts it as a user too; a like
//     from the group's page (web: true, under a random id the browser
//     keeps) is only a like.
//   - usemagpie.ai/g/<id> is a group's page, with Open in magpie
//     (magpie://group?id=<id>), and /groups the gallery.
//
// SHARES_DB (D1) holds the groups, their users and likes, and each
// address's asks (the asks table shares.js keeps too, under its own
// hashes), kept only hashed and for an hour, to hold each one to RATE
// shares or updates an hour, and ASK_RATE reports and likes.

const SITE = "https://usemagpie.ai";
export const MARK = "routing-group";
export const MAX_FORMAT = 2; // the newest SharedGroup version this side knows
export const MAX_BODY = 64 << 10;
export const MAX_MEMBERS = 64;
export const RATE = 20; // shares and updates an address makes in an hour
export const ASK_RATE = 60; // reports and likes an address makes in an hour
export const PER_PAGE = 24;
export const MOST = 50; // groups in one report or one ids= ask
const MAX_TITLE = 80;
const MAX_DESCRIPTION = 300;
const MAX_AUTHOR = 40;
const MAX_MEMBER = 200;
const MAX_QUERY = 60;
const ID = /^[a-z2-7]{12}$/;
const DEVICE = /^[0-9a-f]{32}$/;
const MEMBER = /^[^\s<>"]+$/;
const WEEK = 7 * 864e5;
const KEEP = 30 * 864e5;
const REPORT_TO = "<email>";

## SKILL.md: internal/cli/testdata/magpie-setup
---
name: magpie-setup
description: Set up and manage magpie (usemagpie.ai) for what the user wants through its `magpie` command — add a vendor's API key or a subscription, point Claude Code, Codex, OpenCode or another agent at a model, build and change routing groups with fallbacks and rules (by time of day, length, image, folder or compaction), install, sign in to and configure plugins, give other devices gateway keys with budgets, rename, price or turn off models, and give every agent the same MCP servers, instructions and web search. Use when the user asks to configure, set up, manage or change magpie (配置 magpie / 设置 magpie / 管理 magpie / 加供应商 / 调路由 / 配插件), or describes a setup in their own words ("use DeepSeek in Claude Code", "cheaper model during peak hours", "fall back to my relay when Claude runs out").
---

# Set magpie up

[magpie](https://usemagpie.ai) puts every model the user has (subscriptions,
coding plans, API keys) behind one local gateway and points their agents
at it. Everything its app does has a `magpie` command. Turn what the
user asks for into those commands, run them, and show what changed.

## Before anything

1. Find the command: `magpie --version`. If it isn't found, the app can put
   it on the PATH (Settings › About › Command line › Add to PATH), or run the
   app's own program: `/Applications/magpie.app/Contents/MacOS/magpie` on a
   Mac, `%LOCALAPPDATA%\magpie\magpie.exe` on Windows.
2. Read what is there before changing it:

   ```sh
   magpie ls            # the agents here, and the model each is on
   magpie providers     # vendors and keys
   magpie accounts      # signed-in subscriptions
   magpie groups        # routing groups
   magpie models        # every model an agent can pick, as provider/model
   ```

3. Check the exact form of a command with `magpie <command> --help` (or
   `magpie help` for all of them). `-h` or `--help` anywhere only prints
   help and changes nothing. If a command or option below is refused as
   unknown, the user's magpie is older: `magpie update` installs the newest,
   after asking them.

## How to work

- Do what the user asked and nothing more. Don't change an agent, group or
  key they didn't mention.
- Ask first, saying exactly what will change, and wait for a yes:
  - before anything that removes or replaces (`rm`, `default`, `off`,
    `group add` with a name already in use, `provider models <id> <ids…>`,
    which replaces the list, `model disable`);
  - before changing what the use

## 이슈 (전체 9806개, 열린 bug 라벨 334개, 최근 8개)
- [open] provider: support gemini-decision-2 on Google's native Decisions API (댓글 0, 2026-12-16)
- [open] gui tests: routing-group-members-rest red in Chromium on macOS at origin/main 8dce95979e (members li (댓글 0, 2026-12-16)
- [open] gui tests: purpose-filter 'Routing purpose checkboxes' red in WebKit en at origin/main 8c4e35f543 (v (댓글 0, 2026-12-16)
- [open] [Feature] Auto Group 的 Retry-After 应反映动态路由组的可用性，而非单个上游的配额重置时间 (댓글 0, 2026-12-16)
- [open] [Bug] Gemini 自定义中转自动补入顶层 `model` 导致 AIHUB 返回 400（#9764 后的兼容性回归） (댓글 0, 2026-12-16)
- [open] gui tests: label-ink red on main: .page-busy span and routing's .rt-gcaps-n clip their words' tops (댓글 0, 2026-12-16)
- [open] Expose anonymized local session statistics through the read-only gateway (댓글 0, 2026-12-16)
- [open] 功能请求：支持 Claude Code auto mode 服务端动作审查（透传或自建兼容端点，2027-02-16 前需要） (댓글 0, 2026-12-16)