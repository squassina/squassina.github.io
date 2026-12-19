---
layout: page
title: "TechJobScout: a job search that shows its arithmetic"
permalink: /en/articles/techjobscout/
lang: en
en_only: false
nav: false
description: "How a job scanner reads company job boards, ranks openings against a CV and shows every point of the score."
---

Search for "AI" on a job site and you may get a director of public affairs. The letters are there, in "aff**ai**rs". You may also get a role that closed weeks ago, or a "92% match" with no reason beside it.

TechJobScout starts from the other end. It reads openings directly from the job boards that companies publish, compares each one with your CV, and shows every point of the score. On the next run it tells you what is new, what closed and what came back.

This article explains how it was built, how the score works, and how a command-line script became a web app without a second copy of its rules.

## The short version

![Public job boards feed one scan core, which is called by a command line and by a worker that takes runs from PostgreSQL](/assets/img/articles/techjobscout/architecture.svg)

1. You choose companies. Each one is a public board on a recruiting system such as Greenhouse, Ashby or Lever.
2. One Python scan core fetches the boards, filters the postings and scores them.
3. The command line calls that core and writes a report. A worker calls the same core for the web app.
4. An AI model can review the best results. It is optional, and the ranking works without it.

The web app runs on your own machine with Docker Compose, for one user and with no login. A hosted, invite-only version is written but not deployed.

## Go to the source

Many companies publish their openings through a recruiting system, known as an ATS, and these systems offer public addresses that return the postings as data. Reading them avoids copies, reposts and expired listings.

| Source | Where it works | How it was checked |
|---|---|---|
| Greenhouse, Ashby, Lever | Command line, local app, hosted version | Called live by a weekly check |
| Workable, SmartRecruiters, Recruitee, Gupy | Command line and local app | Saved sample replies, not live boards |
| Workday | Not supported | |

These systems publish no list of their customers, so someone has to know which companies are there. The project keeps a directory for that: 172 boards that answered a live check on 28 November 2026. An earlier pass that day had dropped 55 boards that no longer existed. The check now runs every Monday and leaves a refreshed file for a person to review.

## Your CV is the query

The first version matched a list of keywords. The list described one sample person, so it ranked jobs well for that person and badly for everyone else.

Now the CV is the query. The code reads it and builds a small profile: up to 60 weighted words and word pairs, your target job titles, your years of experience and a seniority level. Terms in the skills section count double. This step needs no AI and sends nothing anywhere.

Each posting then gets up to five groups of points:

| Factor | Points |
|---|---|
| Starting score | 25 |
| Seniority: same level, one apart, two apart, three apart | +25, +12, 0, −15 |
| Title matches one of your target titles | up to +15 |
| Share of your CV vocabulary found in the posting | up to +35 |
| Remote or Latin America, or United States | +15 or +10 |

The total stops at 100. Here is one real posting, ranked for a fictional platform engineer:

![A score of 100 made of 25 base, 25 seniority, 15 title and 35 CV vocabulary points](/assets/img/articles/techjobscout/score.svg)

Words are matched whole, so "AI" does not match "affairs" or "retail". The weights are settings, so you can disagree with them and change them.

![The job screen, with the list of postings and a panel that explains why one scored 100](/assets/img/articles/techjobscout/job-detail.png)

*The real screen, with the fictional candidate. "Why it scored 100" lists the same four lines as the diagram. The advice below it quotes the posting and the CV, and adds nothing that is not in them.*

## Missing is not closed

A job search takes months, so the second run matters more than the first. The useful question is what changed, and the dangerous mistake is to report a change that did not happen.

![Decision flow: a board that failed to load changes nothing, and a posting closes only when its board loaded without it](/assets/img/articles/techjobscout/listing-state.svg)

If a board fails to load, its postings are not marked as closed. The failure says something about the connection and nothing about the jobs. A posting that closes and returns is "reopened", not "new", and keeps the date it was first seen.

Your own progress is kept apart. Whether a posting is open is a fact about the company. Whether you applied is a fact about you. They are stored separately, so a closed posting keeps your status and your note.

The decision is one function that touches no database. It receives the known postings and the new results, and returns a plan. One small class saves that plan to SQLite for the command line, and another saves it to PostgreSQL for the web app. Both follow the same rules because there is only one copy of them.

## Where AI fits, and where it does not

A model can do three things here: read profile fields from your CV, draft interview stories from it, and review up to 20 of the best postings. In the review, its 0 to 100 opinion is averaged with the score from the rules. The rule score is kept, and the blend appears as its own line in the explanation. If a call fails, the rule score stands.

Three limits apply:

- **Consent comes first.** The web app sends nothing to an AI provider until you agree, and the agreement is for that provider only.
- **Facts come from the CV.** Interview stories are marked as drafts. When the CV does not state a result, the field stays empty for you to fill in.
- **Keys stay protected.** The web app encrypts saved keys and never sends them back to the browser.

The local app can also use a model on your own machine, through llama.cpp, Ollama or a LiteLLM proxy. With a model on your machine, the CV does not leave it.

## From script to web app

The web app needed scans that continue after you close the page. The first plan used Redis and a queue library. A review of that plan found that the table of runs was already a queue: each row had an owner, a status and a time. PostgreSQL can hand out rows safely to a worker:

```sql
select id, user_id, options, attempts from public.scout_runs
where status = 'queued'
order by requested_at limit 1
for update skip locked
```

`skip locked` means that two workers never take the same run. While it works, the worker updates a timestamp. If that stops for 15 minutes, the run goes back to the queue once, and then fails without counting against the user's monthly limit. Two hosted services were removed from the plan before they were ever paid for.

The local app uses the same API, the same screens and the same database rules as the hosted one, including the rules that stop one user from reading another's rows. The old local dashboard had its own copy of many features. It was deleted once the new app could replace it.

## How it was built

The repository has 56 commits, from 6 to 30 November 2026. Claude is the author of 29 of them, working in branches that were merged through pull requests.

Three habits did most of the work:

- **Write the plan down, then correct it.** The plan file records decisions, limits and what is still missing. When the code moved ahead of it, the plan was reviewed against the code, and that review is what removed Redis.
- **Agree on words.** A glossary defines each term and lists the words to avoid. "State" belongs to the posting and "status" belongs to your application. "Rejected" means the company said no, and "declined" means you did.
- **Test the rules where they live.** Privacy rules are in PostgreSQL, so their tests run against a real PostgreSQL. There are 477 Python tests and 13 for the web app. Replies from job boards are saved samples, so the tests never depend on a public website.

| Layer | Technology |
|---|---|
| Scan core and command line | Python, with `requests` as its only required dependency |
| API and worker | FastAPI, psycopg 3 |
| Data | PostgreSQL 16 with row-level security, SQLite for the command line |
| Web app | React, Vite, PDF reading in the browser |
| Hosted login | Supabase Auth |

## What is still open

- **The score is too generous.** For this article we ranked three real boards for the fictional engineer, with a very short CV and no location filter. Of 467 postings, 347 passed the default line of 75 and 134 reached 100. A senior sales role scored 91, because seniority, location and product vocabulary were enough without a matching title. The explanation makes the problem easy to see, but the weights still need work.
- **Location points assume a candidate in Brazil.** You can filter by any place, but the regions that earn points are fixed in the code.
- **Ranking quality is not measured.** There is no set of postings judged by people to compare the ranking with. Until there is, a change in the weights is an opinion.
- **Four sources need live checks.** Workable, SmartRecruiters, Recruitee and Gupy were tested only with saved samples.
- **The hosted version is not deployed.** Before inviting anyone, it needs a budget, an email service and a tested backup.

## What we learned

Fetching jobs was the easy part. That run read 467 postings from three companies in about two seconds. A second run moments later reported nothing new and nothing closed, which is the correct answer and the harder one to guarantee.

Showing the arithmetic also changed how we judge the tool. A bare "100" would have looked like success. With its four lines beside it, it became a question about the weights.

---

**Try it:** [TechJobScout-lite](https://ricardo.squassina.ia.br/TechJobScout-lite/) is a separate, smaller version that runs in the browser, with its [source on GitHub](https://github.com/squassina/TechJobScout-lite). The repository described here is not public at the time of writing.

**Data:** postings were read from the public boards of GitLab, Grafana Labs and 1Password on 3 December 2026. The candidate is fictional. This project is not affiliated with those companies.
