# Setup

1. Upload `sample-data/TA_Operations_Workbook_SAMPLE.xlsx` to Google Drive, open it, and choose **File > Save as Google Sheets**. The connector reads native Google Sheets only.
2. In the Config tab, set **Test recipient** to your own email. Leave Mode as `TEST`.
3. Connect Google Sheets and Gmail to Claude.
4. For each file in `prompts/`, ask Claude to create a scheduled task using the prompt and schedule given. Replace `<YOUR_NAME>` and `<YOUR_SHEET_ID>` first.
5. Run each task once and compare the emails with `evals/expected-output.txt`. In test mode Agent 1 stops at 6 emails and Agent 2 at 3; the rest are listed in the run summary.

## Going live

1. Get agreement from the course lead, and check your institution's rules on email and staff data.
2. Replace the sample tasks, roster and hours, and add the professor's email and hours form link.
3. Clear **Simulated today**.
4. Type `LIVE` in Mode.

Keep the real workbook out of any public repository: it holds names, emails and pay rates.
