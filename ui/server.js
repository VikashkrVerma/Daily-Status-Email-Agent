const express = require('express');
const { exec } = require('child_process');
const bodyParser = require('body-parser');
const cors = require('cors');
const path = require('path');

const app = express();
const port = 5000;

app.use(cors());
app.use(bodyParser.json());

// POST /send-report: trigger Python script to send daily report
app.post('/send-report', (req, res) => {
    const { project, slack_channel, gdoc_id, recipients, cc } = req.body;
    console.log('Received POST data:', req.body);
    if (!project || !slack_channel || !gdoc_id || !recipients) {
        return res.status(400).send({ error: 'Missing required fields' });
    }

    // Path to Python script relative to this file
    const pythonScriptPath = path.join(__dirname, '../src/send_report.py');

    // Ensure cc and recipients are arrays
    const recipientsStr = Array.isArray(recipients) ? recipients.join(',') : recipients;
    const ccStr = Array.isArray(cc) ? cc.join(',') : (cc || '');

    const cmd = `python "${pythonScriptPath}" --project "${project}" --slack_channel "${slack_channel}" --gdoc_id "${gdoc_id}" --recipients "${recipients.join(',')}" --cc "${cc.join(',')}"`;


    console.log('Running command:', cmd);

    exec(cmd, (error, stdout, stderr) => {
        if (error) {
            console.error(`Error: ${error.message}`);
            return res.status(500).send({ error: error.message });
        }
        if (stderr) console.error(`Stderr: ${stderr}`);
        console.log(`Stdout: ${stdout}`);
        res.send({ message: 'Report sent successfully', output: stdout });
    });
});

app.listen(port, () => console.log(`Node server running on http://localhost:${port}`));
