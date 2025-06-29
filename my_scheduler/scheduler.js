/**
 * Schedule a recurring task using node-cron to run a Python script every 5 minutes.
 */
const cron = require('node-cron');
const { exec } = require('child_process');
const path = require('path');

// Get the project root directory (one level up from my_scheduler)
const projectRoot = path.dirname(__dirname);
const pythonPath = path.join(projectRoot, 'venv', 'bin', 'python');
const command = `${pythonPath} -m src.main`;

// '*/5 * * * *'
cron.schedule('*/5 * * * *', () => {
  exec(command, { 
    cwd: projectRoot,
    stdio: ['ignore', 'ignore', 'ignore']  // Suppress stdout/stderr to avoid PM2 duplicate logs
  });
});