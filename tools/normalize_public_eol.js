#!/usr/bin/env node
"use strict";

const childProcess = require("child_process");
const fs = require("fs");
const path = require("path");

const repositoryRoot = path.resolve(process.argv[2] || "");
if (!fs.existsSync(path.join(repositoryRoot, ".git"))) {
  throw new Error(`Not a Git repository: ${repositoryRoot}`);
}

const manifestPath = path.join(repositoryRoot, "installer", "manifest.txt");
const textExtensions = new Set([".ai", ".csv", ".eug", ".inc", ".txt"]);
const managed = fs
  .readFileSync(manifestPath, "utf8")
  .split(/\r?\n/)
  .filter(Boolean);
let changed = 0;

for (const relative of managed) {
  if (!textExtensions.has(path.extname(relative).toLowerCase())) {
    continue;
  }
  const gitPath = `mod/${relative.replaceAll("\\", "/")}`;
  let previous;
  try {
    previous = childProcess.execFileSync(
      "git",
      ["show", `HEAD:${gitPath}`],
      {
        cwd: repositoryRoot,
        encoding: null,
        maxBuffer: 64 * 1024 * 1024,
        stdio: ["ignore", "pipe", "ignore"],
      },
    );
  } catch {
    continue;
  }
  const previousText = previous.toString("latin1");
  const target = path.join(repositoryRoot, "mod", relative);
  const currentBuffer = fs.readFileSync(target);
  if (currentBuffer.equals(previous)) {
    continue;
  }
  const previousNewlines = (previousText.match(/\n/g) || []).length;
  const previousCrlf = (previousText.match(/\r\n/g) || []).length;
  const eol = previousNewlines > 0 && previousCrlf === previousNewlines
    ? "\r\n"
    : "\n";

  const current = currentBuffer.toString("latin1");
  const normalized = current.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  const converted = eol === "\r\n"
    ? normalized.replace(/\n/g, "\r\n")
    : normalized;
  if (converted !== current) {
    fs.writeFileSync(target, Buffer.from(converted, "latin1"));
    changed += 1;
  }
}

process.stdout.write(
  `Matched tracked public line endings in ${changed} overlay text files.\n`,
);
