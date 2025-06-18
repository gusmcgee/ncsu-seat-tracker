/**
 * Schedule a recurring task using node-cron to run a Python script every 5 minutes.
 */
const cron = require('node-cron');
const { exec } = require('child_process');

const command = '/Users/gusmcgee/Desktop/courseSeatListener/venv/bin/python /Users/gusmcgee/Desktop/courseSeatListener/src/main.py';

// '*/5 * * * *'
cron.schedule('* * * * *', () => {
  exec(command);
});