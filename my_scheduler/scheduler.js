const cron = require('node-cron');
const { exec } = require('child_process');

const command = '/Users/gusmcgee/Desktop/courseSeatListener/venv/bin/python /Users/gusmcgee/Desktop/courseSeatListener/src/main.py';

cron.schedule('*/5 * * * *', () => {
  exec(command);
});