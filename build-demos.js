#!/usr/bin/env node
import { execSync } from 'child_process';
import fs from 'fs';
import path from 'path';

const PROJECT_ROOT = path.resolve();
const DEMOS_DIR = path.join(PROJECT_ROOT, 'demos');
const DIST_DIR = path.join(PROJECT_ROOT, 'dist');

// Clean dist/demos if exists
const demosDist = path.join(DIST_DIR, 'demos');
if (fs.existsSync(demosDist)) {
  fs.rmSync(demosDist, { recursive: true });
}

// Build each demo
const demos = ['pilates-baku', 'barbershop-baku'];

for (const demo of demos) {
  const demoDir = path.join(DEMOS_DIR, demo);
  console.log(`Building ${demo}...`);

  try {
    // Run vite build in each demo directory
    execSync(`cd "${demoDir}" && npm run build`, { stdio: 'inherit' });
    console.log(`✓ ${demo} built successfully`);
  } catch (error) {
    console.error(`✗ Failed to build ${demo}:`, error.message);
    process.exit(1);
  }
}

console.log('\nAll demos built successfully!');
console.log(`Output: ${demosDist}/`);