'use strict';

const lib = require('./lib');

function main() {
  const loaded = lib.loadProjectInit();
  if (!loaded.ok) {
    console.error(loaded.error);
    process.exit(1);
  }

  lib.writeText(lib.README_PATH, lib.generateReadme(loaded.data));
  console.log('✓ README.md regenerated from project-init.yaml');
}

main();
