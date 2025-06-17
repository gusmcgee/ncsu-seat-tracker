const cron = require('node-cron');
const { exec } = require('child_process');

const command = '/Users/gusmcgee/Desktop/courseSeatListener/venv/bin/python /Users/gusmcgee/Desktop/courseSeatListener/src/main.py';

cron.schedule('* * * * *', () => {
  console.log('Running Python Selenium script:', new Date().toLocaleString());

  exec(command, (error, stdout, stderr) => {
    if (error) {
      console.error(`Execution error: ${error.message}`);
      return;
    }
    if (stderr) {
      console.error(`Script stderr: ${stderr}`);
    }
    console.log(`Script output:\n${stdout}`);
  });
});

console.log('Scheduler started. Running every 5 minutes.');