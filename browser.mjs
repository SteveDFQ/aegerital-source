// Chromium from the globally installed @playwright/cli package, shared by the browser checks.
import { createRequire } from 'module';
import { execSync } from 'child_process';
const root = execSync('npm root -g').toString().trim();
export const { chromium } = createRequire(root + '/@playwright/cli/package.json')('playwright-core');
